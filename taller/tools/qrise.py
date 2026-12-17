import sys, parselmouth, numpy as np
from parselmouth.praat import call
def qrise(src, dst, semis=4.0, frac=0.35):
    s = parselmouth.Sound(src); dur = s.get_total_duration()
    m = call(s, "To Manipulation", 0.01, 60, 300)
    pt = call(m, "Extract pitch tier")
    t0 = dur * (1 - frac)
    n = call(pt, "Get number of points")
    pts = [(call(pt, "Get time from index", i), call(pt, "Get value at index", i)) for i in range(1, n + 1)]
    call(pt, "Remove points between", 0, dur)
    for t, v in pts:
        u = max(0.0, (t - t0) / (dur - t0)) if t > t0 else 0.0
        call(pt, "Add point", t, v * 2 ** (semis * u * u / 12))
    call([m, pt], "Replace pitch tier")
    out = call(m, "Get resynthesis (overlap-add)")
    out.save(dst, "WAV")
if __name__ == "__main__": qrise(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 4.0)
