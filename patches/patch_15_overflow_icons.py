import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p15-overflow-icons"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

ICONS = [
    ("m_archive_zip", "zip", "M5,3.5H19A1.5,1.5 0 0 1 20.5,5V19A1.5,1.5 0 0 1 19,20.5H5A1.5,1.5 0 0 1 3.5,19V5A1.5,1.5 0 0 1 5,3.5ZM12,3.5V5M12,7.5V9M12,11.5V12.5M10.5,14.5H13.5V17.5H10.5Z"),
    ("m_archive_7z", "sevenz", "M12,2.8L20,7.2V16.8L12,21.2L4,16.8V7.2ZM4,7.2L12,11.6L20,7.2M12,11.6V21.2M8,5L16,9.4"),
    ("m_archive_tar", "tar", "M12,3L21,7.5L12,12L3,7.5ZM3,12L12,16.5L21,12M3,16.5L12,21L21,16.5"),
    ("menu_action_copy_to", "copy", "M10,8H18A2,2 0 0 1 20,10V18A2,2 0 0 1 18,20H10A2,2 0 0 1 8,18V10A2,2 0 0 1 10,8ZM16,4H6A2,2 0 0 0 4,6V16"),
    ("menu_action_move_to", "move", "M3.5,6.5A1.5,1.5 0 0 1 5,5H9.5L11.5,7H19A1.5,1.5 0 0 1 20.5,8.5V17.5A1.5,1.5 0 0 1 19,19H5A1.5,1.5 0 0 1 3.5,17.5ZM8.5,13H15M12.5,10.5L15,13L12.5,15.5"),
    ("menu_action_rename", "rename", "M4,20L5,16L15.5,5.5A2.1,2.1 0 0 1 18.5,8.5L8,19ZM13.5,7.5L16.5,10.5M13,20H20"),
    ("menu_action_delete", "delete", "M4,7H20M9.5,7V5A1,1 0 0 1 10.5,4H13.5A1,1 0 0 1 14.5,5V7M6,7L7,19A1.5,1.5 0 0 0 8.5,20.5H15.5A1.5,1.5 0 0 0 17,19L18,7M10,11V16.5M14,11V16.5"),
    ("menu_sort", "sort", "M7.5,20V4M3.5,8L7.5,4L11.5,8M16.5,4V20M12.5,16L16.5,20L20.5,16"),
    ("menu_settings", "settings", "M4,7H14M18,7H20M4,17H6M10,17H20M16,5A2,2 0 1 0 16,9A2,2 0 1 0 16,5ZM8,15A2,2 0 1 0 8,19A2,2 0 1 0 8,15Z"),
]

for _, name, path in ICONS:
    write_new(RES + "/drawable/zx_ic_m_%s.xml" % name, '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
  <path
      android:fillColor="#00000000"
      android:strokeColor="#FF000000"
      android:strokeWidth="1.8"
      android:strokeLineCap="round"
      android:strokeLineJoin="round"
      android:pathData="%s"/>
</vector>
''' % path)

entries = ",\n".join("        R.id.%s to R.drawable.zx_ic_m_%s" % (i, n) for i, n, _ in ICONS)

write_new(JAVA + "/helper/MenuIcons.kt", '''package com.wirelessalien.zipxtract.helper

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Color
import android.graphics.drawable.InsetDrawable
import android.view.Menu
import androidx.appcompat.content.res.AppCompatResources
import androidx.appcompat.view.menu.MenuBuilder
import com.google.android.material.color.MaterialColors
import com.wirelessalien.zipxtract.R

object MenuIcons {

    private val icons = mapOf(
''' + entries + '''
    )

    @SuppressLint("RestrictedApi")
    fun apply(context: Context, menu: Menu) {
        (menu as? MenuBuilder)?.setOptionalIconsVisible(true)
        val density = context.resources.displayMetrics.density
        for ((id, res) in icons) {
            val item = menu.findItem(id) ?: continue
            val icon = AppCompatResources.getDrawable(context, res)?.mutate() ?: continue
            val attr = if (id == R.id.menu_action_delete) {
                androidx.appcompat.R.attr.colorError
            } else {
                androidx.appcompat.R.attr.colorPrimary
            }
            icon.setTint(MaterialColors.getColor(context, attr, Color.GRAY))
            item.icon = InsetDrawable(icon, (8 * density).toInt(), 0, (4 * density).toInt(), 0)
        }
    }
}
''')

IMPORT = "import com.wirelessalien.zipxtract.helper.MenuIcons"


def hook(d, anchor, line):
    d.imports([IMPORT])
    d.after(anchor, line, label="menu inflate")
    d.save()


count = 0
for d in each_fragment():
    hook(d, "                    requireActivity().menuInflater.inflate(R.menu.menu_action, menu)\n",
         "                    menu?.let { MenuIcons.apply(requireContext(), it) }\n")
    count += 1
if count == 0:
    raise SystemExit("[patch] no MainFragment found")

hook(Doc(JAVA + "/activity/MainActivity.kt"), "                menuInflater.inflate(R.menu.menu_main, menu)\n",
     "                MenuIcons.apply(this@MainActivity, menu)\n")
hook(Doc(JAVA + "/fragment/SevenZipFragment.kt"), "            mode?.menuInflater?.inflate(R.menu.menu_archive_action, menu)\n",
     "            menu?.let { MenuIcons.apply(requireContext(), it) }\n")

for rel, n in (("menu_action.xml", 4), ("menu_archive_action.xml", 1)):
    d = Doc(RES + "/menu/" + rel)
    d.sub('app:showAsAction="ifRoom"', 'app:showAsAction="never"', count=n, label="showAsAction")
    d.save()

mark(TAG)
print("ok " + TAG)
