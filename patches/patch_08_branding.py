import os
import shutil
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p08-branding"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

# Launcher label only. app_name stays "ZipXtract" because it is also the name of the default extraction folder.
add_strings([
    ("app_label", "ZipXtract Enhanced"),
])

d = Doc(MAIN + "/AndroidManifest.xml")
d.sub('        android:label="@string/app_name"\n', '        android:label="@string/app_label"\n', label="application label")
d.save()

d = Doc(JAVA + "/fragment/SevenZipFragment.kt")
d.sub(
    "activity?.supportActionBar?.title = getString(R.string.app_name)",
    "activity?.supportActionBar?.title = getString(R.string.app_label)",
    label="archive screen title",
)
d.save()

# one character shorter than the original id, so both apps install side by side. The namespace stays, so no code moves.
d = Doc("app/build.gradle")
d.sub(
    'applicationId "com.wirelessalien.zipxtract"\n',
    'applicationId "com.wirelessalien.zipxtrac"\n',
    count=2,
    label="applicationId",
)
d.save()

# new launcher icon (adaptive layers, monochrome layer and legacy icon for every density)
assets = os.path.join(ROOT, "patches", "assets", "icon")
copied = 0
for density in sorted(os.listdir(assets)):
    src_dir = os.path.join(assets, density)
    if not os.path.isdir(src_dir):
        continue
    for name in sorted(os.listdir(src_dir)):
        target = fp(RES + "/" + density + "/" + name)
        if not os.path.isdir(os.path.dirname(target)):
            raise SystemExit("[patch] missing res dir for " + density)
        shutil.copyfile(os.path.join(src_dir, name), target)
        copied += 1
if copied != 20:
    raise SystemExit("[patch] expected 20 icon files, copied %d" % copied)

mark(TAG)
print("ok " + TAG)
