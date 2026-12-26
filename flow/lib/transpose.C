/* Correction to the packaged OpenFOAM 2412 (conda-forge build h946d6a9_1), loaded ahead of its libraries by flow/lib/foam.
   In that build the transpose T() of a field of tensors, as compiled into the turbulence libraries, gives one entry wrong, so the friction term
   div(nuEff*dev2(T(grad(U)))) is wrong in every flow that has a z direction. Runs finish and look healthy. Found by the leg crew of this project.
   The public source is right, only the compiled package is wrong; compiling the same functions again and letting the loader find ours first is the whole correction.
   Proof for our solver: flow/validation/lid.py (the same box lying in x-y, x-z and y-z, with and without this file). */
#include "fvCFD.H"
namespace Foam
{
template void T(Field<tensor>&, const UList<tensor>&);
template void T(GeometricField<tensor, fvPatchField, volMesh>&, const GeometricField<tensor, fvPatchField, volMesh>&);
template tmp<GeometricField<tensor, fvPatchField, volMesh>> T(const GeometricField<tensor, fvPatchField, volMesh>&);
template tmp<GeometricField<tensor, fvPatchField, volMesh>> T(const tmp<GeometricField<tensor, fvPatchField, volMesh>>&);
}
