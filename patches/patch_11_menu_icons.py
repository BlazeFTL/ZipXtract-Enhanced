import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p11-menu-icons"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

VECTOR = '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
%s</vector>
'''

PATH = '''  <path
      android:fillColor="#FF000000"%s
      android:pathData="%s"/>
'''

write_new(RES + "/drawable/zx_ic_visibility.xml", VECTOR % (PATH % (
    "",
    "M12,4.5C7,4.5 2.73,7.61 1,12c1.73,4.39 6,7.5 11,7.5s9.27,-3.11 11,-7.5c-1.73,-4.39 -6,-7.5 -11,-7.5zM12,17c-2.76,0 -5,-2.24 -5,-5s2.24,-5 5,-5 5,2.24 5,5 -2.24,5 -5,5zM12,9c-1.66,0 -3,1.34 -3,3s1.34,3 3,3 3,-1.34 3,-3 -1.34,-3 -3,-3z",
)))

write_new(RES + "/drawable/zx_ic_extract_folder.xml", VECTOR % (PATH % (
    '\n      android:fillType="evenOdd"',
    "M10,4H4C2.9,4 2.01,4.9 2.01,6L2,18C2,19.1 2.9,20 4,20H20C21.1,20 22,19.1 22,18V8C22,6.9 21.1,6 20,6H12L10,4ZM7,12.5H12.5V10.8L17,13.5L12.5,16.2V14.5H7Z",
)))

write_new(RES + "/drawable/zx_ic_tune.xml", VECTOR % (PATH % (
    "",
    "M3,17v2h6v-2L3,17zM3,5v2h10L13,5L3,5zM13,21v-2h8v-2h-8v-2h-2v6h2zM7,9v2L3,11v2h4v2h2L9,9L7,9zM21,13v-2L11,11v2h10zM15,9h2L17,7h4L21,5h-4L17,3h-2v6z",
)))

write_new(RES + "/drawable/zx_ic_test.xml", VECTOR % ('''  <path
      android:fillColor="#FF000000"
      android:fillType="evenOdd"
      android:pathData="M12,2A10,10 0 1 0 12,22A10,10 0 1 0 12,2ZM12,4A8,8 0 1 1 12,20A8,8 0 1 1 12,4Z"/>
  <group
      android:pivotX="12"
      android:pivotY="12"
      android:scaleX="0.62"
      android:scaleY="0.62">
    <path
        android:fillColor="#FF000000"
        android:pathData="M9,16.17L4.83,12l-1.42,1.41L9,19 21,7l-1.41,-1.41z"/>
  </group>
'''))

write_new(JAVA + "/helper/IconMenuAdapter.kt", '''package com.wirelessalien.zipxtract.helper

import android.content.Context
import android.view.Gravity
import android.view.View
import android.view.ViewGroup
import android.widget.BaseAdapter
import android.widget.TextView
import androidx.appcompat.content.res.AppCompatResources
import com.google.android.material.color.MaterialColors
import kotlin.math.roundToInt

class IconMenuAdapter(
    private val context: Context,
    private val labels: List<String>,
    private val icons: List<Int>
) : BaseAdapter() {

    override fun getCount(): Int = labels.size

    override fun getItem(position: Int): Any = labels[position]

    override fun getItemId(position: Int): Long = position.toLong()

    override fun getView(position: Int, convertView: View?, parent: ViewGroup): View {
        val density = context.resources.displayMetrics.density
        fun dp(v: Int): Int = (v * density).roundToInt()
        val view = (convertView as? TextView) ?: TextView(context).apply {
            minHeight = dp(52)
            gravity = Gravity.CENTER_VERTICAL
            setPaddingRelative(dp(24), 0, dp(24), 0)
            compoundDrawablePadding = dp(16)
            textSize = 16f
            setTextColor(MaterialColors.getColor(this, com.google.android.material.R.attr.colorOnSurface))
        }
        view.text = labels[position]
        val icon = AppCompatResources.getDrawable(context, icons[position])?.mutate()
        icon?.setBounds(0, 0, dp(24), dp(24))
        icon?.setTint(MaterialColors.getColor(view, com.google.android.material.R.attr.colorOnSurfaceVariant))
        view.setCompoundDrawablesRelative(icon, null, null, null)
        return view
    }
}
''')

ICON_BLOCK = '''        val iconByLabel = mapOf(
            getString(R.string.view_archive) to R.drawable.zx_ic_visibility,
            getString(R.string.extract_here) to R.drawable.ic_unarchive,
            getString(R.string.extract_to_archive_folder) to R.drawable.zx_ic_extract_folder,
            getString(R.string.extract_custom) to R.drawable.zx_ic_tune,
            getString(R.string.test_archive) to R.drawable.zx_ic_test,
            getString(R.string.compress_ellipsis) to R.drawable.ic_archive
        )
        val icons = labels.map { iconByLabel[it] ?: R.drawable.ic_file_present }

'''

TITLE = "        val title = if (single) files[0].name else getString(R.string.archives_selected, files.size)\n"

count = 0
for d in each_fragment():
    d.imports(["import com.wirelessalien.zipxtract.helper.IconMenuAdapter"])
    d.sub(TITLE, ICON_BLOCK + TITLE, label="archive menu title")
    d.sub(
        "            .setItems(labels.toTypedArray()) { _, which -> actions.getOrNull(which)?.invoke() }\n",
        "            .setAdapter(IconMenuAdapter(ctx, labels, icons)) { _, which -> actions.getOrNull(which)?.invoke() }\n",
        label="archive menu items",
    )
    d.save()
    count += 1
if count == 0:
    raise SystemExit("[patch] no MainFragment found")

mark(TAG)
print("ok " + TAG)
