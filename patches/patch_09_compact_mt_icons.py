import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p09-compact-mt-icons"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

write_new(RES + "/drawable/zx_ic_mt_folder.xml", '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="26dp"
    android:height="26dp"
    android:viewportWidth="26"
    android:viewportHeight="26">
  <group
      android:translateX="1"
      android:translateY="1">
    <path
        android:fillColor="#FFFFFFFF"
        android:pathData="M10,4H4C2.9,4 2.01,4.9 2.01,6L2,18C2,19.1 2.9,20 4,20H20C21.1,20 22,19.1 22,18V8C22,6.9 21.1,6 20,6H12L10,4Z"/>
  </group>
</vector>
''')

write_new(RES + "/drawable/zx_ic_mt_zip.xml", '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="26dp"
    android:height="26dp"
    android:viewportWidth="26"
    android:viewportHeight="26">
  <group
      android:translateX="1"
      android:translateY="1">
    <path
        android:fillColor="#FFFFFFFF"
        android:fillType="evenOdd"
        android:pathData="M6,4H18A2,2 0 0 1 20,6V7H4V6A2,2 0 0 1 6,4ZM4,8.5H20V18A2,2 0 0 1 18,20H6A2,2 0 0 1 4,18ZM10.8,10.6H13.2V13.2H15.1L12,16.4L8.9,13.2H10.8Z"/>
  </group>
</vector>
''')

d = Doc(JAVA + "/helper/FileIconHelper.kt")
d.sub(
    "        val defaultPaddingPx = (8 * density).toInt()\n",
    "        val cardPx = cardView.layoutParams?.width ?: 0\n        val defaultPaddingPx = if (cardPx > 0) cardPx / 6 else (8 * density).toInt()\n",
    label="defaultPaddingPx",
)
d.sub(
    "                val containerColor = ContextCompat.getColor(context, R.color.file_folder_container)\n"
    "                val onContainerColor = ContextCompat.getColor(context, R.color.file_on_folder_container)\n"
    "                cardView.setCardBackgroundColor(containerColor)\n"
    "                fileIcon.setImageResource(R.drawable.ic_folder)\n",
    "                val containerColor = resolveThemeColor(context, com.google.android.material.R.attr.colorPrimary)\n"
    "                val onContainerColor = resolveThemeColor(context, com.google.android.material.R.attr.colorOnPrimary)\n"
    "                cardView.setCardBackgroundColor(containerColor)\n"
    "                fileIcon.setImageResource(R.drawable.zx_ic_mt_folder)\n",
    label="folder branch",
)
d.sub(
    "                val containerColor = resolveThemeColor(context, com.google.android.material.R.attr.colorPrimaryContainer)\n"
    "                val onContainerColor = resolveThemeColor(context, com.google.android.material.R.attr.colorOnPrimaryContainer)\n"
    "                cardView.setCardBackgroundColor(containerColor)\n"
    "                fileIcon.setImageResource(R.drawable.ic_zip)\n",
    "                val containerColor = resolveThemeColor(context, com.google.android.material.R.attr.colorTertiary)\n"
    "                val onContainerColor = resolveThemeColor(context, com.google.android.material.R.attr.colorOnTertiary)\n"
    "                cardView.setCardBackgroundColor(containerColor)\n"
    "                fileIcon.setImageResource(R.drawable.zx_ic_mt_zip)\n",
    label="archive branch",
)
d.sub(
    "        when {\n"
    "            extension.length <= 3 -> textView.textSize = 12f\n"
    "            extension.length == 4 -> textView.textSize = 11f\n"
    "            extension.length == 5 -> textView.textSize = 9.5f\n"
    "            extension.length == 6 -> textView.textSize = 8.5f\n"
    "            else -> textView.textSize = 7.5f\n"
    "        }\n",
    "        val parentPx = (textView.parent as? View)?.layoutParams?.width ?: 0\n"
    "        val k = if (parentPx in 1..(40 * textView.resources.displayMetrics.density).toInt()) 0.82f else 1f\n"
    "        textView.textSize = k * when {\n"
    "            extension.length <= 3 -> 12f\n"
    "            extension.length == 4 -> 11f\n"
    "            extension.length == 5 -> 9.5f\n"
    "            extension.length == 6 -> 8.5f\n"
    "            else -> 7.5f\n"
    "        }\n",
    label="ext text size",
)
d.save()

d = Doc(RES + "/layout/item_file.xml")
d.sub(
    '    android:layout_marginBottom="4dp"\n    android:background="@drawable/item_background"',
    '    android:layout_marginBottom="2dp"\n    android:background="@drawable/item_background"',
    label="row margin",
)
d.sub(
    '        android:layout_height="wrap_content"\n        android:padding="6dp">',
    '        android:layout_height="wrap_content"\n        android:paddingHorizontal="8dp"\n        android:paddingVertical="5dp">',
    label="row padding",
)
d.sub(
    '            android:layout_width="48dp"\n            android:layout_height="48dp"',
    '            android:layout_width="32dp"\n            android:layout_height="32dp"',
    label="card size",
)
d.sub('app:cardCornerRadius="12dp"', 'app:cardCornerRadius="8dp"', label="card radius")
d.sub('            android:layout_margin="2dp"\n', '', label="card margin")
d.sub('android:padding="8dp"', 'android:padding="5dp"', label="icon padding")
d.sub('android:layout_marginStart="16dp"', 'android:layout_marginStart="12dp"', count=2, label="text start margin")
d.sub(
    '            android:textAppearance="?attr/textAppearanceBodyMedium"\n            android:textColor="?attr/colorOnSurface"',
    '            android:textSize="14sp"\n            android:textColor="?attr/colorOnSurface"',
    label="name text",
)
d.sub('            android:layout_marginTop="2dp"\n', '', label="size margin")
d.sub(
    '            android:textAppearance="?attr/textAppearanceBodySmall"\n            android:textColor="?attr/colorOnSurfaceVariant"',
    '            android:textSize="11sp"\n            android:textColor="?attr/colorOnSurfaceVariant"',
    label="size text",
)
d.save()

mark(TAG)
print("ok " + TAG)
