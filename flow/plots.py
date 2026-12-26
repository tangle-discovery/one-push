"""Flat pictures for checking by eye, from flow/result and flow/validation:  python3 flow/plots.py -> flow/view/plots/*.png"""
import os, json, glob, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from case import HERE
INK, INK2, GRID = '#191919', '#666666', '#e6e6e6'; S = ['#257de0', '#f47230', '#00b894', '#666666']; OUT = HERE+'/view/plots'; ORDER = ('rough', 'coarse', 'medium', 'fine')
plt.rcParams.update({'font.size': 9, 'text.color': INK, 'axes.labelcolor': INK2, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.edgecolor': '#b5b5b5', 'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'grid.color': GRID, 'grid.linewidth': .6, 'axes.axisbelow': True, 'lines.linewidth': 2, 'lines.solid_capstyle': 'round', 'figure.facecolor': 'white', 'axes.titlesize': 10, 'axes.titlelocation': 'left', 'legend.frameon': False})
def validation(R, X):
    fig, ax = plt.subplots(3, 1, figsize=(8.2, 10), sharex=True, constrained_layout=True)
    q = np.array(X['p_cyl_start_bar']+X['p_cyl_bar']); ax[0].axvspan(128, 147, color=GRID, lw=0, label='used to fit the valve opening time: no test'); ax[0].plot(q[:, 0], q[:, 1], 'o', ms=3.4, color=INK, mec='white', mew=.4, label='measured')
    for c, (n, r) in zip(S, R.items()): ax[0].plot(r['p_theta'], r['p_cyl_bar'], color=c, label=f'computed, {n} ({r["cells"]/1e3:.0f} thousand cells)')
    ax[0].set(title='Pressure in the cylinder', ylabel='bar', ylim=(1, 4.6))
    for a, k, m, t in ((ax[1], 'axial', 'axial_m_s', 'Velocity along the cylinder, mean over the 50 mm sheet at radius 195 mm'), (ax[2], 'tangential', 'tangential_m_s', 'Velocity round the cylinder, same sheet')):
        q = X[m]; x = [v[0] for v in q]; y = [v[1] for v in q]; e = [[(v[1]-v[2]) if v[2] is not None else 0 for v in q], [(v[3]-v[1]) if v[3] is not None else 0 for v in q]]
        for i, (c, (n, r)) in enumerate(zip(S, R.items())):
            w = np.array(r[k]); a.plot(r['theta'], w[:, 0], color=c)
            if i == len(R)-1: a.fill_between(r['theta'], w[:, 1], w[:, 2], color=c, alpha=.15, lw=0, label=f'range round the bore, {n} mesh')
        a.errorbar(x, y, e, fmt='o', ms=5, color=INK, mec='white', mew=.6, elinewidth=1, label='measured, bars as printed'); a.set(title=t, ylabel='m/s'); a.legend(loc='upper right' if k == 'axial' else 'upper left')
    ax[0].legend(loc='upper right'); ax[2].set_xlabel('degrees after top dead centre'); fig.suptitle('Same solver on the research engine 4T50ME-X\n(measured: Nemati et al. 2020, figures 2 to 4; first pressures 2022, figure A.2)', x=.01, ha='left', fontsize=11); fig.savefig(OUT+'/validation.png', dpi=130); plt.close(fig)
def cycle(R):
    K = (('p_bar', 'Pressure in the cylinder, bar'), ('mass_kg', 'Gas in the cylinder, kg'), ('new_air_kg', 'New air in the cylinder, kg'), ('seat_flow_kg_s', 'Flow out past the valve seat, kg/s'), ('port_flow_kg_s', 'Flow in through the ports, kg/s'), ('swirl', 'Swirl over engine speed'), ('T_max_K', 'Hottest cell, K'), ('wall_heat_kW', 'Heat into the gas from the walls, kW'))
    fig, ax = plt.subplots(4, 2, figsize=(10.5, 11), sharex=True, constrained_layout=True)
    for a, (k, t) in zip(ax.ravel(), K):
        for c, (n, r) in zip(S, R.items()): a.plot(r['swirl_theta'] if k == 'swirl' else r['theta'], r[k], color=c, label=f'{n}, {r["cells"]/1e3:.0f} thousand cells')
        a.set_title(t)
    if len(R) > 1: ax[0, 0].legend(loc='upper left')
    [a.set_xlabel('degrees after top dead centre (the turn runs on past 360)') for a in ax[-1]]; jn = [(n, r['balance'].get('joints')) for n, r in R.items()]; fig.supxlabel('About 1 % of the air is lost at two joints of the mesh, not corrected: '+'; '.join(f'{n} {abs(j["ports"]["lost_g"]):.0f} g at the ports, {abs(j["cage"]["lost_g"]):.0f} g in the cage' for n, j in jn if j), fontsize=8, x=.01, ha='left'); fig.savefig(OUT+'/cycle.png', dpi=120); plt.close(fig)
def slices():
    """six moments of cycle.bin in the plane x-z through the axis: speed, temperature, new air"""
    H = json.load(open(HERE+'/view/cycle.json')); n, _, nz = H['grid']; N = H['points']; B = np.fromfile(HERE+'/view/cycle.bin', np.uint8).reshape(len(H['crank_deg']), 5, N); col = np.array(H['columns']); j = n//2; q = np.where(col[:, 1] == j)[0]; x = ((col[q, 0]+.5)/n*2-1)*H['bore_m']/2
    W = [130, 150, 180, 220, 255, 300, 5, 40]; fig, ax = plt.subplots(3, len(W), figsize=(13, 9), constrained_layout=True, sharex=True, sharey=True); tl, th = H['temperature_range']; cr = np.array(H['curves']['piston_down_mm']); lf = np.array(H['curves']['lift_mm']); r = abs(x)*1000; zc = np.interp(r, H['radius_mm'], H['crown_z_mm_at_top_dead_centre']); zt = np.interp(r, H['radius_mm'], H['cover_z_mm'])
    for c, w in enumerate(W):
        k = int(np.argmin(abs(np.array(H['crank_deg'])-w))); b = B[k].reshape(5, -1, nz)[:, q]; u = b[:3].astype(np.int8)/127*H['velocity_scale'][k]; T = tl*(th/tl)**(b[3]/255); lo = zc-cr[k]; hi = zt-lf[k]*(r < 254); e = np.linspace(0, 1, nz+1); X = np.r_[x-(x[1]-x[0])/2, x[-1]+(x[1]-x[0])/2]*1000
        for a, v, vm, cm in ((ax[0, c], np.linalg.norm(u, axis=0), (0, 60), 'Blues'), (ax[1, c], T, (300, 1800), 'Oranges'), (ax[2, c], b[4]/255, (0, 1), 'Greens')):
            for i in range(len(x)): im = a.pcolormesh(X[i:i+2], (lo[i]+(hi[i]-lo[i])*e)/1000, v[i][:, None], cmap=cm, vmin=vm[0], vmax=vm[1])
            a.grid(False); a.set_title(f'{H["crank_deg"][k]:.0f} deg' if a is ax[0, c] else ''); 
            if c == len(W)-1: fig.colorbar(im, ax=a)
    for a, t in zip(ax[:, 0], ('speed, m/s', 'temperature, K', 'share of new air')): a.set_ylabel(t+'\nheight, m')
    fig.savefig(OUT+'/slices.png', dpi=110); plt.close(fig)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); L = lambda p: {m: json.load(open(f'{HERE}/{p.format(m)}')) for m in ORDER if os.path.exists(f'{HERE}/{p.format(m)}')}
    v = {}; [v.update({m: q}) for m, d in L('result/v-{}.t50.json').items() for q in d.values()]
    if v: validation(v, json.load(open(HERE+'/validation/measured.json')))
    r = L('result/e-{}.json')
    if r: cycle(r)
    if os.path.exists(HERE+'/view/cycle.json'): slices()
