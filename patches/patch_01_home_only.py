import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p01-home-only"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

# Hide the Home/Archive tab row. The view stays in the layout because SevenZipFragment looks it up by id.
d = Doc(RES + "/layout/activity_main.xml")
d.sub(
    '            android:id="@+id/tabLayout"\n            android:layout_width="match_parent"\n            android:layout_height="wrap_content"\n',
    '            android:id="@+id/tabLayout"\n            android:layout_width="match_parent"\n            android:layout_height="wrap_content"\n            android:visibility="gone"\n',
)
d.save()

# Archive preview used to bring the tab row back on exit.
d = Doc(JAVA + "/fragment/SevenZipFragment.kt")
d.sub(
    "activity?.findViewById<View>(R.id.tabLayout)?.visibility = View.VISIBLE",
    "activity?.findViewById<View>(R.id.tabLayout)?.visibility = View.GONE",
)
d.save()

mark(TAG)
print("ok " + TAG)
