# exercise every scene's art function at every frame time (fast: no compositing) to catch crashes
import sys, runpy
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2], "timing"]
import builtins
ns = {}
src = open(sys.argv[1] + "/frc/src/render_ep.py").read().replace('if __name__ == "__main__":', 'if False:')
exec(compile(src, "render_ep.py", "exec"), ns)
bad = 0
for i in range(ns["NFR"]):
    t = i / ns["FPS"]; sc = ns["SC"][0]
    for s in ns["SC"]:
        if t >= s["vstart"]: sc = s
    try: ns["ARTS"][sc["art"]](sc, t - sc["vstart"])
    except Exception as e: bad += 1; print("FAIL", i, sc["art"], repr(e)) if bad < 10 else None
print("frames", ns["NFR"], "failures", bad)
