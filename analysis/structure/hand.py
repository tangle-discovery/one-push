"""Hand calculations: opening the exhaust valve, and what four faults do in numbers. Assumptions are named in the lines that use them."""
from fe import *
S = json.loads(subprocess.run(['node', '--input-type=module', '-e', "import {cycle} from './analysis/torsion/load.mjs';const s=cycle({load:1}).summary;console.log(JSON.stringify(s))"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
pi = math.pi; o = {}
# exhaust valve
A = pi*P['exhaust_valve_d']**2/4; net = (S['pExpansionEVO']-S['pexh'])*A; servo = 200e5; spring_p, spring_d, m, lift, t = 7e5, .30, 450., P['exhaust_valve_lift'], .045   # air spring published 6.5-8 bar; its bore, spindle mass and lift time assumed
acc = m*4*lift/t**2; F = net+spring_p*pi*spring_d**2/4+acc
o['valve'] = dict(p_at_opening_bar=S['pExpansionEVO']/1e5, gas_kN=net/1e3, air_spring_kN=spring_p*pi*spring_d**2/4e3, inertia_kN=acc/1e3, total_kN=F/1e3, actuator_bore_mm_at_200bar=math.sqrt(4*F/pi/servo)*1e3, gas_kN_if_opened_at_full_pmax=(S['pmax']-S['pexh'])*A/1e3)
# scavenge fire heats the tie rods where they pass the scavenge space
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()): import tierod
T = tierod.out; Lh = P['z_jacket_top']-P['z_column_top']; al = 12e-6; spare = (T['preload_MN']-T['preload_fraction_at_separation']*T['preload_MN'])*1e6; kk = 1/(1/T['k_rod']+1/T['k_frame'])
o['scavenge_fire'] = dict(heated_length_m=Lh, preload_loss_pct_per_100K=al*100*Lh*kk/(T['preload_MN']*1e6)*100, rod_warmer_than_frame_when_joint_opens_K=spare/(al*Lh*kk))
# slack rod
o['slack_rod'] = dict(joint_opens_below_pct_of_preload=T['preload_fraction_at_separation']*100, extension_lost_mm_at_that_point=(1-T['preload_fraction_at_separation'])*(T['elongation_mm']+T['frame_shortening_mm']))
# hot main bearing: wiped white metal, then oil mist
k = peaks(0); v = P['rpm']*2*pi/60*P['main_journal_d']/2; W = 2.5e6; mu = .02
V = P['width_bedplate']*(P['z_column_top']-P['z_bedplate_bottom'])*P['cyl_pitch']*.6; lel = .05   # 60 % free volume assumed; 50 mg of oil mist per litre is the usual lower explosive limit (from memory, no source opened)
q = mu*W*v; shell = pi*.99*.425*.045*7850*480
o['hot_bearing'] = dict(rubbing_speed_m_s=v, heat_kW_at_mu_002=q/1e3, normal_film_kW=2*pi*.495*.425*.035*v*v/.35e-3/1e3, seconds_to_melt_white_metal_from_60C=shell*(240-60)/q, crankcase_m3_per_cylinder=V, oil_for_explosive_mist_kg=lel*V, seconds_of_boiling_to_reach_it=lel*V/(q/.7e6), alarm_kg_at_5pct_LEL=.05*lel*V)
print(json.dumps(o, indent=1, default=lambda v: round(float(v), 2))); save('hand', o)
