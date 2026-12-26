"""1914: about half a ton of half-inch steel baffle vanished from a wet exhaust silencer in 35 days on oil with about 3 % sulphur.
Is there enough sulphur in the fuel, and is the trioxide alone enough? Run: python analysis/frontier/silencer_1914.py"""
import json
bhp, lb_per_bhph, hours, S = 450, 0.43, 35 * 24, 0.03            # rating, consumption, duration and sulphur as printed
fuel = bhp * lb_per_bhph * hours * 0.4536                          # kg; full rated power all the time is an assumption
iron = 0.5 * 1016                                                  # kg, half a long ton
per_S = 55.85 / 32.06                                              # kg iron per kg sulphur, one atom for one atom (FeSO3 / FeSO4)
r = dict(fuel_t=fuel / 1e3, sulphur_t=fuel * S / 1e3, iron_lost_t=iron / 1e3, share_of_all_sulphur_needed=iron / (fuel * S * per_S),
         iron_from_SO3_at_3_percent_conversion_t=fuel * S * 0.03 * per_S / 1e3)
print(json.dumps({k: round(v, 3) for k, v in r.items()}, indent=1))
