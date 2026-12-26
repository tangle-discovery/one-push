"""Outline of an involute gear wheel, 20 degrees. The two wheels of a pair play by the mean of their `play` values, measured along the pitch circle; the flanks are drawn in short chords, which adds some hundredths."""
import math
from kit import poly
def wheel_outline(z, m, play, add=1., k=10):
    """z teeth of module m, one tooth centred on +X; tips `add` modules above the pitch circle, the foot 1.25 below it"""
    rp = z*m/2; rb = rp*math.cos(math.radians(20)); rt, rr = rp+m*add, rp-1.25*m; inv = lambda a: math.tan(a)-a; h20 = (math.pi*m-play)/4/rp+inv(math.radians(20)); r0 = max(rr+.3*m, rb*1.0001)
    f = [(r, h20-inv(math.acos(rb/r))) for r in (r0+(rt-r0)*i/k for i in range(k+1))]; f = [(rr, f[0][1]+.25*m/rr)]+f; P = []          # foot widened where the hob leaves its fillet
    for i in range(z): c = 2*math.pi*i/z; P += [(r*math.cos(c-h), r*math.sin(c-h)) for r, h in f]+[(r*math.cos(c+h), r*math.sin(c+h)) for r, h in f[::-1]]
    return poly(P)
