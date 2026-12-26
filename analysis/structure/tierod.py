"""Tie rod: hand calculation, and a check of what the frame does. Two rods share one cylinder (one each side, shared by neighbours).
Preload is ASSUMED through the rod stress; rod length and mass are the maker's, so the shank area is computed from them."""
from fe import *
T = P['tie_rod']; L = T['length']/1e3; A = T['mass_kg']/7850/L; d = math.sqrt(4*A/pi) if (pi := math.pi) else 0; E = 206e9
Lc = P['z_jacket_top']-P['z_bedplate_bottom'] if 'z_jacket_top' in P else 8.9; Lc = min(Lc, L-.25)
k = peaks(0); Ab = pi*P['bore']**2/4; Fg = (k['pmax']-101325)*Ab/P['tie_rods_per_cylinder']                        # firing force per rod
s0 = P['tie_rod_stress']; Fp = s0*A; kr = E*A/Lc
def frame(Acol, Ajack): return 1/((4.35)/(E*Acol)+(Lc-4.35-1.1)/(110e9*Ajack)+1.1/(E*.30))   # welded A-column, cast-iron jacket, bedplate girder, areas per rod
kf = frame(P['column_area_per_rod'], P['jacket_area_per_rod']); phi = kr/(kr+kf)
out = dict(shank_mm=d*1e3, area_m2=A, clamped_m=Lc, stress_MPa=s0/1e6, preload_MN=Fp/1e6, elongation_mm=Fp/kr*1e3, frame_shortening_mm=Fp/kf*1e3, k_rod=kr, k_frame=kf, load_factor=phi, firing_per_rod_MN=Fg/1e6,
  margin=Fp/((1-phi)*Fg), rod_swing_MPa=phi*Fg/A/1e6)
out['swing_if_frame_half_as_stiff_MPa'] = kr/(kr+kf/2)*Fg/A/1e6
slip = P['fretting_loss_per_joint']; out['loss_fretting_MN'] = 3*slip/(1/kr+1/kf)/1e6; out['margin_after_fretting'] = (Fp-out['loss_fretting_MN']*1e6)/((1-phi)*Fg)
fr = lambda q: q*Fp/((1-phi)*Fg); out['preload_fraction_at_separation'] = (1-phi)*Fg/Fp
gap = lambda q: max(0, Fg-q*Fp)/kr if q*Fp < (1-phi)*Fg else 0                         # joint open: rod alone carries the firing force
out['one_rod_slack'] = dict(neighbour_load='the firing force moves to the other rods of the girder; joint opens each turn', gap_mm_at_30pct=gap(.3)*1e3, gap_mm_at_0=Fg/kr*1e3, rod_stress_range_MPa_at_30pct=max(0, Fg-.3*Fp)/A/1e6)
if __name__ == '__main__': print(json.dumps(out, indent=1, default=lambda v: round(float(v), 4))); save('tierod_hand', out)
