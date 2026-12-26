"""Strength of the connecting rod's shank, 360 round with the oil bore of 56: compression, bending by its own swing, buckling. python3 dense/proofs/rod/shank.py
Loads: engine physics (validation/engine/crank_train.md): crosshead pin at most 8.31 MN (75 % load), mass force at top centre 4.03 MN, 102 rpm. Full pressure with no relief by mass forces (a start, or a blocked fuel cam) is the 146 bar on the bore of 960.
Steel: forged, yield 400 MPa and fatigue limit 180 MPa are assumed (the maker's grade is not published in the sheets we opened)."""
import math
D, d, L, R, n, E, Y, F = 360., 56., 2900., 1250., 102., 206e3, 400., 180.; A = math.pi/4*(D*D-d*d); I = math.pi/64*(D**4-d**4); W = I/(D/2); w = 2*math.pi*n/60
gas = 14.6*math.pi/4*960**2; run = 8.31e6; pull = 4.03e6
m = A*1e-6*7850; M = m*w*w*R/1000*(L/1000)**2/(9*math.sqrt(3))*1000          # load grows evenly from the crosshead to the crankpin: most moment q L^2/(9 sqrt 3), in N mm
mu = .005*run*450; r = math.sqrt(I/A); s = L/r; euler = math.pi**2*E*I/L**2; crit = Y*(1-Y*s*s/(4*math.pi**2*E))*A if s < math.sqrt(2*math.pi**2*E/Y) else euler
ecc = 5.; bow = run*ecc/(1-run/euler)
c1, c2, b1, b2, b3, t = run/A, gas/A, M/W, mu/W, bow/W, pull/A
print(f'section {A:.0f} mm2, {m:.0f} kg a metre, slenderness {s:.0f}')
print(f'compression: {c1:.0f} MPa running (8.31 MN), {c2:.0f} MPa under full pressure at rest ({gas/1e6:.2f} MN)')
print(f'bending: {b1:.0f} MPa by its own swing ({M/1e6:.0f} kNm), {b2:.0f} by friction at the pin (0.005 assumed), {b3:.0f} by 5 mm of eccentric load (assumed)')
print(f'worst together while running: {c1+b1+b2+b3:.0f} MPa, {Y/(c1+b1+b2+b3):.1f} times below yield')
print(f'pull at top centre without gas (a cylinder cut out): {t:.0f} MPa; swing between push and pull {(c1+b1+b2+b3+t)/2:.0f} MPa each way, {F/((c1+b1+b2+b3+t)/2):.1f} times below the fatigue limit, before any notch')
print(f'buckling: Euler {euler/1e6:.0f} MN, with yielding (Johnson) {crit/1e6:.1f} MN, {crit/gas:.1f} times the full pressure')
