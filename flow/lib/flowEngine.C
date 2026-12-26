/* Three small plug-ins for OpenFOAM v2412. The flow itself is solved by OpenFOAM's own sprayDyMFoam (its spray switched off).

   engineMotion     mesh motion of a cylinder with its piston and exhaust valve. Every moving point has known places P_k for a row of valve lifts L_k, piston at top dead
                    centre, and a share a of the piston stroke:  x = P(L) - a s(theta) z.  No equation is solved, no cell is added or removed, so no mass is lost by the motion.
   wallRecord       writes the heat through every wall [W, positive into the gas], as the energy equation used it, once a step to walls_<start>.dat in the case folder; changes nothing.
   prescribedBurn   burning at a prescribed rate: fuel mass m'(theta) [kg/deg] is added over a zone, joins `air` in the ratio AFR to `prod`, and frees LHV. */
#include "motionSolver.H"
#include "addToRunTimeSelectionTable.H"
#include "labelIOList.H"
#include "IFstream.H"
#include "OSspecific.H"
#include "fvOption.H"
#include "fvMatrices.H"
#include "fvmSup.H"
#include "volFields.H"
#include "interpolateXY.H"
#include "Tuple2.H"
#include "unitConversion.H"
#include "mathematicalConstants.H"
#include "cyclicACMIPolyPatch.H"
#include "basicThermo.H"
#include "wallFvPatch.H"
#include "OFstream.H"
namespace Foam
{
// The solver evaluates coupled fields after the clock has moved on and before the mesh has. OpenFOAM's cyclicACMI then takes its `scale` (here: the seat closing) as done for the step,
// and the mesh motion that follows sets the full area back, so the seat never shuts. engineMotion clears that mark just before the points move. The member is private, hence this.
label& scaledAt(const cyclicACMIPolyPatch&);
template<label cyclicACMIPolyPatch::*M> struct Open { friend label& scaledAt(const cyclicACMIPolyPatch& p) { return const_cast<cyclicACMIPolyPatch&>(p).*M; } };
template struct Open<&cyclicACMIPolyPatch::prevTimeIndex_>;
static scalar table(const List<Tuple2<scalar, scalar>>& T, const scalar x)
{
    if (x <= T.first().first()) return T.first().second();
    for (label i = 1; i < T.size(); ++i) if (x <= T[i].first()) return T[i-1].second()+(T[i].second()-T[i-1].second())*(x-T[i-1].first())/(T[i].first()-T[i-1].first());
    return T.last().second();
}
// ------------------------------------------------------------------ motion
class engineMotion : public motionSolver
{
    scalar rpm_, r_, l_, theta0_, sBase_; List<Tuple2<scalar, scalar>> lift_; scalarList L_; List<vectorField> P_; scalarField a_; labelList id_;
public:
    TypeName("engineMotion");
    engineMotion(const polyMesh& mesh, const IOdictionary& dict)
    :
        motionSolver(mesh, dict, typeName), rpm_(coeffDict().get<scalar>("rpm")), r_(coeffDict().get<scalar>("crankRadius")), l_(coeffDict().get<scalar>("rodLength")), theta0_(coeffDict().get<scalar>("thetaAtZero")), sBase_(0),
        lift_(coeffDict().lookup("lift")), L_(coeffDict().lookup("stations"))
    {
        const fileName dir(mesh.time().globalPath()/"constant"/"motion"); IFstream fa(dir/"a"); scalarField A(fa); const label n = A.size();
        labelList all;                                                          // local point -> point of the whole mesh
        if (Pstream::parRun())
        {
            labelIOList map(IOobject("pointProcAddressing", mesh.facesInstance(), polyMesh::meshSubDir, mesh, IOobject::MUST_READ, IOobject::NO_WRITE, false)); all = map;
        }
        else all = identity(mesh.nPoints());
        DynamicList<label> ids; forAll(all, i) if (all[i] < n) ids.append(i);
        id_ = ids; a_.setSize(id_.size()); forAll(id_, i) a_[i] = A[all[id_[i]]];
        P_.setSize(L_.size());
        forAll(P_, k) { IFstream f(dir/("P"+Foam::name(k))); vectorField Q(f); P_[k].setSize(id_.size()); forAll(id_, i) P_[k][i] = Q[all[id_[i]]]; }
        Info<< "engineMotion: " << returnReduce(id_.size(), sumOp<label>()) << " moving points (shared ones counted twice), " << L_.size() << " lift stations" << endl;
    }
    scalar theta() const { return theta0_+6*rpm_*mesh().time().value(); }
    scalar down(const scalar th) const { const scalar q = degToRad(th), s = r_*Foam::sin(q); return r_*(1-Foam::cos(q))+l_-Foam::sqrt(l_*l_-s*s); }
    virtual tmp<pointField> curPoints() const
    {
        forAll(mesh().boundaryMesh(), i) if (isA<cyclicACMIPolyPatch>(mesh().boundaryMesh()[i])) scaledAt(refCast<const cyclicACMIPolyPatch>(mesh().boundaryMesh()[i])) = -1;
        tmp<pointField> t(new pointField(mesh().points())); pointField& x = t.ref(); scalar th = theta(); const scalar s = down(th);
        th -= 360*std::floor(th/360); const scalar L = min(max(table(lift_, th), L_.first()), L_.last());
        label k = 0; while (k < L_.size()-2 && L > L_[k+1]) ++k; const scalar f = (L-L_[k])/(L_[k+1]-L_[k]);
        forAll(id_, i) { x[id_[i]] = (1-f)*P_[k][i]+f*P_[k+1][i]; x[id_[i]].z() -= a_[i]*s; }
        Info<< "crank " << theta() << " deg, piston " << 1000*s << " mm down, valve " << 1000*L << " mm" << endl; return t;
    }
    virtual void solve() {}
    virtual void movePoints(const pointField&) {}
    virtual void updateMesh(const mapPolyMesh&) {}
};
defineTypeNameAndDebug(engineMotion, 0);
addToRunTimeSelectionTable(motionSolver, engineMotion, dictionary);
// ------------------------------------------------------------------ burning
namespace fv
{
class prescribedBurn : public option
{
    scalar rpm_, theta0_, LHV_, AFR_; List<Tuple2<scalar, scalar>> rate_; wordList air_; word prod_; word he_; vectorField inj_; scalar swirl_, sr_, sz_, st_, thStart_; label nCyl_;
    mutable label at_; mutable scalarField w_; mutable scalar sum_, last_;
    void weight() const
    {
        const label now = mesh_.time().timeIndex(); if (now == at_) return; at_ = now;
        const vectorField& C = mesh_.C().primitiveField(); const scalarField& V = mesh_.V(); w_.setSize(C.size()); w_ = 0; const scalar th = theta0_+6*rpm_*mesh_.time().value();
        const scalar mdot = table(rate_, th)*6*rpm_; if (mdot <= 0) { sum_ = 0; return; }
        const volScalarField& rho = mesh_.lookupObject<volScalarField>("rho"); scalarField Y(C.size(), 0.0); forAll(air_, i) Y += mesh_.lookupObject<volScalarField>(air_[i]).primitiveField();
        labelList glob; if (Pstream::parRun()) { labelIOList m(IOobject("cellProcAddressing", mesh_.facesInstance(), polyMesh::meshSubDir, mesh_, IOobject::MUST_READ, IOobject::NO_WRITE, false)); glob = m; }
        const scalar turn = degToRad(swirl_*(th-thStart_));                          // the burning clouds drift with the swirl from the injector tips
        forAll(C, c)
        {
            if ((glob.size() ? glob[c] : c) >= nCyl_) continue;                        // only cells of the cylinder
            const scalar R = Foam::hypot(C[c].x(), C[c].y()), A = Foam::atan2(C[c].y(), C[c].x());
            forAll(inj_, i)                                                             // injector: radius, angle [rad], height
            {
                scalar d = A-inj_[i].y()-0.5*turn; const scalar pi = constant::mathematical::pi; d -= 2*pi*std::floor((d+pi)/(2*pi)); const scalar h = 0.5*mag(turn); d = max(mag(d)-h, 0.0)*inj_[i].x();
                w_[c] += Foam::exp(-sqr((R-inj_[i].x())/sr_)-sqr((C[c].z()-inj_[i].z())/sz_)-sqr(d/st_));
            }
            w_[c] *= rho[c]*max(Y[c]-0.02, 0.0);                                       // rich spots starve
        }
        sum_ = gSum(w_*V); if (sum_ > SMALL) w_ *= mdot/sum_; else { w_ = 0; WarningInFunction << "no air left in the burning zone at " << th << endl; }
        last_ = mdot;
    }
public:
    TypeName("prescribedBurn");
    prescribedBurn(const word& name, const word& type, const dictionary& dict, const fvMesh& mesh) : option(name, type, dict, mesh), at_(-1), sum_(0), last_(0) { read(dict); }
    virtual bool read(const dictionary& dict)
    {
        if (!option::read(dict)) return false; const dictionary& d = coeffs_;
        d.readEntry("rpm", rpm_); d.readEntry("thetaAtZero", theta0_); d.readEntry("LHV", LHV_); d.readEntry("AFR", AFR_); d.readEntry("fuelRate", rate_); d.readEntry("air", air_); d.readEntry("products", prod_); d.readEntry("energy", he_);
        d.readEntry("injectors", inj_); d.readEntry("swirlDegPerDeg", swirl_); d.readEntry("sigmaR", sr_); d.readEntry("sigmaZ", sz_); d.readEntry("sigmaT", st_); d.readEntry("thetaStart", thStart_); d.readEntry("nCylinderCells", nCyl_);
        fieldNames_.clear(); fieldNames_.append("rho"); fieldNames_.append(he_); fieldNames_.append(prod_); for (const word& a : air_) fieldNames_.append(a); fv::option::resetApplied(); return true;
    }
    void add(fvMatrix<scalar>& eqn, const word& f)
    {
        weight(); scalarField& S = eqn.source(); const scalarField& V = mesh_.V();
        if (f == he_) S -= LHV_*w_*V;
        else if (f == prod_) S -= (1+AFR_)*w_*V;
        else if (f == "rho") S -= w_*V;
        else
        {
            scalarField Y(w_.size(), 0.0); forAll(air_, i) Y += mesh_.lookupObject<volScalarField>(air_[i]).primitiveField();
            eqn.diag() -= AFR_*w_*V/max(Y, 1e-6);                                   // each kind of air is used in proportion
        }
    }
    // equations are written  lhs == fvOptions(rho, Y), and fvOptions returns the added terms
    virtual void addSup(fvMatrix<scalar>& eqn, const label i) { add(eqn, fieldNames_[i]); }
    virtual void addSup(const volScalarField& rho, fvMatrix<scalar>& eqn, const label i) { add(eqn, fieldNames_[i]); }
};
defineTypeNameAndDebug(prescribedBurn, 0);
addToRunTimeSelectionTable(option, prescribedBurn, dictionary);
// ------------------------------------------------------------------ heat through the walls
// Taken right after the energy equation is solved, with the wall conductivity and the mesh of that very equation: the heat the gas was given. (Taken at the start of the next step, as it was
// before, the mesh has moved on and the wall function has been evaluated again, and the record jumped by megawatts for single steps while the gas felt nothing.) The last outer loop of a step counts.
class wallRecord : public option
{
    label at_; scalar t_; DynamicList<scalar> q_; DynamicList<word> n_; autoPtr<OFstream> out_; word he_;
    void write()
    {
        if (at_ < 0) return; at_ = -1; if (!Pstream::master()) return;
        if (!out_) { out_.reset(new OFstream(mesh_.time().globalPath()/("walls_"+Foam::name(t_)+".dat"))); out_().precision(9); out_() << "# time"; for (const word& w : n_) out_() << ' ' << w; out_() << nl; }
        out_() << t_; for (const scalar x : q_) out_() << ' ' << x; out_() << endl;
    }
public:
    TypeName("wallRecord");
    wallRecord(const word& name, const word& type, const dictionary& dict, const fvMesh& mesh) : option(name, type, dict, mesh), at_(-1), t_(0), he_(coeffs_.getOrDefault<word>("energy", "h")) { fieldNames_.resize(1); fieldNames_[0] = he_; fv::option::resetApplied(); }
    virtual bool read(const dictionary& dict) { return option::read(dict); }
    virtual void correct(volScalarField& he)
    {
        const label now = mesh_.time().timeIndex(); if (now != at_) write();
        at_ = now; t_ = mesh_.time().value(); q_.clear(); n_.clear();
        const basicThermo& th = mesh_.lookupObject<basicThermo>("thermophysicalProperties"); const volScalarField& at = mesh_.lookupObject<volScalarField>("alphat");
        forAll(mesh_.boundary(), i)
        {
            const fvPatch& p = mesh_.boundary()[i]; if (!isA<wallFvPatch>(p)) continue;
            const scalarField a(th.alphaEff(at.boundaryField()[i], i)); q_.append(gSum(a*he.boundaryField()[i].snGrad()*p.magSf())); n_.append(p.name());
        }
    }
    virtual void addSup(fvMatrix<scalar>&, const label) {}
    virtual void addSup(const volScalarField&, fvMatrix<scalar>&, const label) {}
    virtual ~wallRecord() { if (Pstream::parRun() || Pstream::master()) write(); }
};
defineTypeNameAndDebug(wallRecord, 0);
addToRunTimeSelectionTable(option, wallRecord, dictionary);
}
}
