import glob
import os
import subprocess
import sys

here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
env = dict(os.environ, ZX_ROOT=root)
for script in sorted(glob.glob(os.path.join(here, "patch_*.py"))):
    print("==> " + os.path.basename(script), flush=True)
    r = subprocess.run([sys.executable, script], env=env, cwd=root)
    if r.returncode != 0:
        sys.exit(r.returncode)
print("all patches applied")
