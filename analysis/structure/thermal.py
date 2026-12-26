"""Crown, liner top and exhaust valve: metal temperature and stress at full load. Heat flows come from model/cycle.js; cooling geometry and film coefficients are
assumed (params/structure.json), chosen before the comparison and not adjusted. Targets: Sulzer brochure values seen in a search excerpt only, page not opened."""
import sys; from axi import *
k = peaks(0); q = k['heat']; A = math.pi*P['bore']**2/4; tb = P['heat_flux_spray_factor']; p = k['pmax']-1e5; ps = k['pscav']-1e5
hg, Tg = k['gasFilm']      # turn-average gas film and the gas temperature it sees, from the cycle model
steel = dict(E=195e9, nu=.3, alpha=13e-6, k=38.); iron = dict(E=115e9, nu=.26, alpha=11.5e-6, k=45.); nim = dict(E=185e9, nu=.3, alpha=14e-6, k=20.)
def cases():
    # crown: one cooling bore and the steel around it, as a round cell; gas side on top, oil shaken in the bore, outer wall stays straight because its neighbours push back
    R, rb, d, H = P['crown_cell_radius'], P['crown_bore_radius'], P['crown_bore_cover'], .16
    arc = [(rb*math.cos(a), H-d-rb+rb*math.sin(a), 'oil') for a in np.linspace(0, math.pi/2, 13)]
    sec = [[(rb, 0, 'bottom'), (R, 0, 'wall'), (R, H, 'gas')]+[(0, H, 'axis')]+arc[::-1]]
    for nm, f in (('crown mean', 1), ('crown under spray', tb)):
        yield nm, sec, steel, {'gas': ('film', hg*f, Tg), 'oil': ('film', P['crown_oil_h'], 65.)}, {'gas': p}, {'bottom': 'z', 'wall': 'plane'}, .006, dict(surface=(R*.5, H-1e-6), bore_end=(rb*.3, H-d-rb+rb*.954+3e-4))
    # liner: collar 1445 mm, cooling bores smeared as a slot, thinner wall below; heat by height from the cycle model
    r, ro, rl = P['bore']/2, .7225, P['liner_wall_outer_r']; dz = P['stroke']/len(q['liner']); zt = 0.
    zs = [-i*dz for i in range(7)]; inner = [(r, zs[i+1], f'g{i}') for i in range(5, -1, -1)]          # upwards along the bore
    a, b, w = r+P['liner_bore_depth'], -.05, .018
    sec = [[(r, zs[6], 'cut'), (rl, zs[6], 'w2'), (rl, -.42, 'w2'), (ro, -.42, 'dry'), (ro, 0, 'top')]+[(r, 0, 'g0')]+[(r, zs[i], f'g{i}') for i in range(1, 6)], [(a, -.36, 'w1'), (a+w, -.36, 'w1'), (a+w, b, 'w1'), (a, b, 'w1')]]
    heat = {f'g{i}': ('film', *k['linerFilm'][i]) for i in range(6)} | {'w1': ('film', P['liner_bore_h'], 85.), 'w2': ('film', P['liner_jacket_h'], 85.)}
    yield 'liner top', sec, iron, heat, {f'g{i}': p*(1 if i == 0 else .5 if i == 1 else .25) for i in range(6)}, {'cut': 'z'}, .025, dict(top_ring=(r+1e-6, -.09), collar_edge=(r+1e-6, -.002), slot_wall=(a-1e-6, -.09), lower=(r+1e-6, -.7))
    # exhaust valve: head, seat at the rim, stem in the guide
    rv, t, rs = .275, .085, .065; hs = P['valve_seat_h']
    sec = [[(0, 0, 'face'), (rv, 0, 'rim'), (rv, .035, 'seat'), (rv-.045, .075, 'back'), (.12, .13, 'back'), (rs, .22, 'back'), (rs, .45, 'guide'), (rs, .9, 'cut'), (0, .9, 'axis')]]
    yield 'exhaust valve', sec, nim, {'face': ('film', hg, Tg), 'seat': ('film', hs, 200.), 'back': ('film', P['valve_exhaust_h'], P['valve_exhaust_T']), 'guide': ('film', 400., 120.)}, {'face': p}, {'seat': 'z'}, .012, dict(centre=(1e-6, 1e-6), rim=(rv-.012, 1e-6), neck=(rs-1e-6, .23))
if __name__ == '__main__':
    out = {}; quick = '--quick' in sys.argv
    for nm, sec, mat, heat, pr, fix, h, pts in cases():
        fs = [('ngs', ngs, h, {}), ('ngs_fine', ngs, h/2, {})]+([] if quick else [('ccx', calculix, h/2.5, dict(name=nm.replace(' ', '_')))])
        g = {n: f(sec, mat, heat, pr, fix, hh, **kw) for n, f, hh, kw in fs}; out[nm] = {pn: {n: g[n](pt) for n in g} for pn, pt in pts.items()}
        for pn in pts: print(nm.ljust(18), pn.ljust(12), ' | '.join(f"{n} {v['T']:.0f} C {v['vm']:.0f} MPa" for n, v in out[nm][pn].items()))
    save('thermal', out)
