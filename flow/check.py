"""Seconds: are the committed flow results sound?  python3 flow/check.py   (exit 1 when a check fails)
Checks what is written in flow/result, flow/validation and flow/view: mass and energy balance of every run, three meshes and the differences between them, the comparison with the published experiment, the page's data against the run it came from,
and that the shapes the runs used are those of the machine as it stands now."""
import json, os, sys, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); L = lambda p: json.load(open(f'{H}/{p}')); bad = []
def say(ok, t): print(('ok    ' if ok else 'FAILS ')+t); ok or bad.append(t)
M = ('rough', 'coarse', 'medium', 'fine'); R = {m: L(f'result/e-{m}.json') for m in M if os.path.exists(f'{H}/result/e-{m}.json')}; say(len(R) >= 3, f'engine solved on {len(R)} meshes: '+', '.join(f'{m} {r["cells"]:,} cells' for m, r in R.items()))
for m, r in R.items():
    say(r.get('friction_corrected'), f'{m}: solver ran with the friction correction (lib/transpose.C)'); b = r['balance']; say(r['theta'][-1]-r['theta'][0] >= 359.5, f'{m}: a full turn, {r["theta"][0]:.0f} to {r["theta"][-1]:.0f} degrees'); q = r['scavenging']['trapped_kg'] if 'scavenging' in r else min(r['mass_kg']); say(b['mass_cylinder_kg'] < 1e-3*q, f'{m}: mass lost or gained in the cylinder {b["mass_cylinder_kg"]:.2e} kg of {q:.2f}'); say(b['mass_all_kg'] < 5e-3, f'{m}: mass lost over cylinder, passages and scavenge space {1000*b["mass_all_kg"]:.1f} g, limit 5 g')
    j = b.get('joints'); j and print(f'      {m}: lost at the joints of the mesh: '+', '.join(f'{n} {abs(j[n]["lost_g"]):.1f} g, {j[n]["share_percent"]} % of the flow' for n in ('ports', 'cage'))); say(b['mass_ports_two_sides_kg'] < 5e-3*q, f'{m}: flow through the ports, liner side against port side, differs by {b["mass_ports_two_sides_kg"]:.2e} kg'); say(abs(b['energy_share']) < .02, f'{m}: energy not accounted for {b["energy_all_kJ"]:.1f} kJ, {100*b["energy_share"]:.2f} % of the heat of the fuel')
def curve(r, k): t = 'swirl_theta' if k == 'swirl' else 'theta'; return np.array(r[t]), np.array(r[k], float)
R = {m: r for m, r in R.items() if 'scavenging' in r}                      # from here on only finished turns
if len(R) > 1:
    n = list(R); f = R[n[-1]]; print('\ndifference from the finest mesh (largest along the turn; at the end of scavenging)')
    for m in n[:-1]:
        o = []
        for k, u in (('p_bar', 'bar'), ('mass_kg', 'kg'), ('new_air_kg', 'kg'), ('swirl', '')):
            x, y = curve(f, k); a, c = curve(R[m], k); d = np.interp(x, a, c)-y; o.append(f'{k} {d[abs(d).argmax()]:+.3g} {u} at {x[abs(d).argmax()] % 360:.0f}')
        for k in ('scavenging_efficiency', 'trapping_efficiency', 'delivery_ratio', 'trapped_kg'): o.append(f'{k} {R[m]["scavenging"][k]:.4f} against {f["scavenging"][k]:.4f}')
        print(f'  {m}: '+'; '.join(o))
    if len(n) >= 3: a, b = [abs(R[n[i]]['scavenging']['trapped_kg']-R[n[i+1]]['scavenging']['trapped_kg']) for i in (-3, -2)]; print(f'  trapped mass: {n[-3]} to {n[-2]} {a:.4f} kg, {n[-2]} to {n[-1]} {b:.4f} kg: '+('the meshes approach each other' if b < a else 'NOT mesh-independent, the meshes do not approach each other')); say(b < a or 'not mesh-independent' in open(H+'/README.md').read(), 'where the meshes do not approach each other, the README says so')
T2 = f'{H}/result/e-rough-turn2.json'; say(os.path.exists(T2), 'rough engine mesh ran a second turn')
if os.path.exists(T2) and 'rough' in R: b, a = L('result/e-rough-turn2.json')['scavenging'], R['rough']['scavenging']; print('  what the guessed start matters (rough, second turn less first): '+'; '.join(f'{k} {b[k]-a[k]:+.4f}' for k in ('trapped_kg', 'scavenging_efficiency', 'trapping_efficiency', 'delivery_ratio')))
X = {m: L(f'result/v-{m}.t50.json')[f'v-{m}'] for m in M if os.path.exists(f'{H}/result/v-{m}.t50.json')}; print(); say(len(X) >= 3, f'experiment (4T50ME-X, Nemati et al. 2020) solved on {len(X)} meshes')
for m, r in X.items(): say(r.get('friction_corrected'), f'{m}, {r["cells"]:,} cells, misses: '+'; '.join(f'{k} root mean square {v["rms"]:.2f}, worst {v["worst"]:+.2f} at {v["at"]:.0f} deg' for k, v in r['miss'].items() if v))
if os.path.exists(H+'/validation/lid.json'): say(L('validation/lid.json')['corrected runs agree'], 'friction is the same in x-y, x-z and y-z with the corrected solver')
if os.path.exists(H+'/view/cycle.json'):
    for n in ('cycle', 'cycle_small'):
        V = L(f'view/{n}.json'); B = np.fromfile(f'{H}/view/{n}.bin', np.uint8); k = len(V['crank_deg']); say(B.size == 5*V['points']*k and k >= 60, f'{n}.bin: {k} moments of {V["points"]} points, {B.size/1e6:.2f} MB')
    B = B.reshape(k, 5, -1); y = B[:, 4].mean(1)/255; c = np.array(V['curves']['new_air_kg'])/np.array(V['curves']['mass_kg']); say(abs(y-c).max() < .15, f'share of new air on the page grid (by volume) against the run (by mass): largest difference {abs(y-c).max():.3f}')
import subprocess, re                                                       # nothing that names a home folder, a computer or a mail address may go out
fl = [f for f in subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '.'], cwd=H, capture_output=True, text=True).stdout.split() if os.path.exists(f'{H}/{f}')]+[os.path.relpath(f, H) for f in __import__('glob').glob(H+'/view/**', recursive=True) if os.path.isfile(f)]
pat = re.compile(rb'/(?:home|root|Users)/\w|(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])|[\w.]+@[\w-]+\.(?:com|org|net|dk|dev)'); hit = sorted({f for f in fl if any(m for m in pat.findall(open(f'{H}/{f}', 'rb').read()) if f.endswith(('.py', '.sh', '.md', '.json', '.js', '.mjs', '.C', '.txt')) or m.startswith(b'/'))})
say(not hit, f'no home folder, computer or mail address in {len(set(fl))} files'+(': '+', '.join(hit) if hit else ''))
G = L('geometry_engine.json'); import geometry; now = geometry.fingerprint(); ch = [k for k, v in now.items() if G.get('solids', {}).get(k) != v]; say(not ch, 'the solids round the gas are those the shapes were cut from' if not ch else 'solids round the gas changed since the shapes were cut: '+', '.join(ch)+' (run geometry.py, compare, and run again if the shapes moved)'); sp = G['spread_mm_between_half_planes']; say(all(g < (1.5 if n == 'seat_and_cage' else .5) for n, g in sp.items()), 'what the moving mesh takes as round is round: '+', '.join(f'{n} {g} mm' for n, g in sp.items())+' (limit 0.5; seat and cage 1.5, because the cage begins to lean just below the joint: 0.5 % of its width)'); print(f'\n{len(bad)} checks failed' if bad else '\nall checks passed'); sys.exit(bool(bad))
