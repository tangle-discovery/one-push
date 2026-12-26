"""Keeps a worker process to a few cores.   from calm import calm;  Pool(n, initializer=calm)
The volume library (manifold3d) starts one thread for every core it may use, whatever OMP_NUM_THREADS says (measured on 24 December: 8 threads of 8 with OMP_NUM_THREADS=1, one thread with one core allowed, same processor time).
On a machine with 64 cores twelve workers would start 768 threads and fight each other and everybody else. Call it before the first volume is cut; the cores are drawn by lot, so that jobs side by side spread out."""
import os, random
def calm(cores=2):
    try: free = sorted(os.sched_getaffinity(0)); os.sched_setaffinity(0, random.SystemRandom().sample(free, min(cores, len(free))))
    except (AttributeError, OSError): pass
if __name__ == '__main__':
    calm(2); import manifold3d as m; a = m.Manifold.sphere(500, 300)-m.Manifold.sphere(400, 200).translate((50, 50, 0)); a.volume(); n = len(os.listdir('/proc/self/task')); print(n, 'threads'); raise SystemExit(n > 2)
