"""What a run was asked to do, checked before anything heavy starts: a switch that names a step, a cylinder or a kind and matches nothing stops the run with an error, and every run says first which steps it does and on which solids. Tested by prove_test.py"""
import re, sys, glob, os, time, difflib
base = lambda q: re.sub(r'_\d+$', '', q)
def chosen(switch, asked, known):
    """asked = 'a,b' or None; a name stands for itself or, without the number of its cylinder, for that step at every cylinder. Gives the matching names in the order of the file"""
    if asked is None: return list(known)
    names = [q.strip() for q in str(asked).split(',')]; out = set()
    for q in names:
        hit = [k for k in known if q and (k == q or base(k) == q)]
        if not hit: near = difflib.get_close_matches(q, sorted({*known, *map(base, known)}), 4, .5); raise SystemExit(f'ERROR: {switch} {q!r} matches nothing: nothing was done.'+(f' Near: {", ".join(near)}' if near else f' {len(known)} names are known.'))
        out |= set(hit)
    return [k for k in known if k in out]
def cylinder(switch, c):
    if c is not None and not 1 <= c <= 14: raise SystemExit(f'ERROR: {switch} {c}: there are positions 1 to 14, counted from the free end. Nothing was done.')
    return c
def share(switch, asked, steps, cost):
    """asked = 'k/n': the k-th of n shares of the steps, in their order, about equal in cost. Every step falls in exactly one share"""
    m = re.fullmatch(r'(\d+)/(\d+)', asked or '')
    if not m or not 1 <= int(m[1]) <= int(m[2]): raise SystemExit(f'ERROR: {switch} {asked!r}: write k/n with k from 1 to n. Nothing was done.')
    k, n = int(m[1]), int(m[2]); total = sum(cost) or 1; run = 0; out = []
    for s, c in zip(steps, cost):
        if min(n-1, int((run+c/2)*n/total)) == k-1: out.append(s)
        run += c
    if not out: raise SystemExit(f'ERROR: {switch} {asked}: this share is empty, {len(steps)} steps are too few for it. Nothing was done.')
    return out
def files(folder, stamp):
    if not stamp: raise SystemExit(f'ERROR: no solids (*.npz) in {folder}: nothing was done.')
    print('SOLIDS (first signs of the check sum, time of the file):', ', '.join(f'{k} {v} {time.strftime("%d %b %H:%M", time.localtime(os.path.getmtime(os.path.join(folder, k+".npz"))))}' for k, v in stamp.items()), flush=True)
def show(what, steps): print(f'{what}: {len(steps)} steps:', ', '.join(steps), flush=True)
