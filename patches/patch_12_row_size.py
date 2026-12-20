import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p12-row-size"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

write_new(JAVA + "/helper/RowPrefs.kt", '''package com.wirelessalien.zipxtract.helper

import android.content.Context
import android.util.TypedValue
import androidx.preference.PreferenceManager
import com.wirelessalien.zipxtract.databinding.ItemFileBinding
import kotlin.math.roundToInt

object RowPrefs {
    const val KEY_ROW_SIZE = "row_size"

    fun percent(context: Context): Int {
        val value = PreferenceManager.getDefaultSharedPreferences(context)
            .getString(KEY_ROW_SIZE, "100")?.toIntOrNull() ?: 100
        return value.coerceIn(60, 200)
    }

    fun apply(binding: ItemFileBinding) {
        val context = binding.root.context
        val scale = percent(context) / 100f
        if (scale == 1f) return
        val density = context.resources.displayMetrics.density
        fun px(dp: Float): Int = (dp * scale * density).roundToInt()
        binding.cardView.layoutParams = binding.cardView.layoutParams.apply {
            width = px(32f)
            height = px(32f)
        }
        binding.cardView.radius = px(8f).toFloat()
        val row = binding.linearLayout.getChildAt(0)
        row.setPaddingRelative(row.paddingStart, px(5f), row.paddingEnd, px(5f))
        binding.fileName.setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f * scale)
        binding.fileSize.setTextSize(TypedValue.COMPLEX_UNIT_SP, 11f * scale)
    }
}
''')

add_strings([("row_size", "Row size")])

sizes = [
    (80, "Extra compact"),
    (90, "Compact"),
    (100, "Default"),
    (115, "Comfortable"),
    (130, "Large"),
    (150, "Extra large"),
]
d = Doc(RES + "/values/arrays.xml")
entries = "".join("        <item>%s (%d%%)</item>\n" % (label, pct) for pct, label in sizes)
values = "".join("        <item>%d</item>\n" % pct for pct, _ in sizes)
d.sub(
    "</resources>",
    '    <string-array name="row_size_entries">\n' + entries + '    </string-array>\n    <string-array name="row_size_values">\n' + values + "    </string-array>\n</resources>",
)
d.save()

write_new(RES + "/drawable/zx_ic_density.xml", '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24"
    android:tint="?attr/colorControlNormal">
  <path
      android:fillColor="#FF000000"
      android:pathData="M3,15h18v-2L3,13v2zM3,19h18v-2L3,17v2zM3,11h18L21,9L3,9v2zM3,5v2h18L21,5L3,5z"/>
</vector>
''')

d = Doc(RES + "/xml/preference.xml")
d.before(
    '    </PreferenceCategory>\n\n    <com.wirelessalien.zipxtract.preference.LongClickablePreference\n        android:key="key_extract_path"',
    '''
        <ListPreference
            android:key="row_size"
            android:title="@string/row_size"
            android:entries="@array/row_size_entries"
            android:entryValues="@array/row_size_values"
            android:defaultValue="100"
            android:icon="@drawable/zx_ic_density"
            app:useSimpleSummaryProvider="true"/>
''',
    label="preference anchor",
)
d.save()

for rel in ("/adapter/FileAdapter.kt", "/adapter/ArchiveItemAdapter.kt", "/adapter/FilePickerAdapter.kt"):
    d = Doc(JAVA + rel)
    d.imports(["import com.wirelessalien.zipxtract.helper.RowPrefs"])
    d.after(
        "        val binding = ItemFileBinding.inflate(LayoutInflater.from(parent.context), parent, false)",
        "\n        RowPrefs.apply(binding)",
        label="inflate " + rel,
    )
    d.save()

d = Doc(JAVA + "/helper/FileIconHelper.kt")
d.sub(
    "        val k = if (parentPx in 1..(40 * textView.resources.displayMetrics.density).toInt()) 0.82f else 1f\n",
    "        val k = if (parentPx > 0) (0.5f + 0.5f * parentPx / (48 * textView.resources.displayMetrics.density)).coerceIn(0.6f, 1.6f) else 1f\n",
    label="ext text scale",
)
d.save()

d = Doc(JAVA + "/helper/UiPrefs.kt")
m = re.search(r"    fun signature\(context: Context\): String = [^\n]*", d.text)
if m is None:
    raise SystemExit("[patch] UiPrefs.kt: signature not found")
d.text = d.text.replace(m.group(0), m.group(0) + ' + "|" + RowPrefs.percent(context)')
d.save()

mark(TAG)
print("ok " + TAG)
