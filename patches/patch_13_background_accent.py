import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p13-background-accent"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)


def grey(tone):
    y = ((tone + 16) / 116.0) ** 3 if tone > 8 else tone / 903.3
    c = 12.92 * y if y <= 0.0031308 else 1.055 * (y ** (1 / 2.4)) - 0.055
    v = max(0, min(255, round(c * 255)))
    return "#%02X%02X%02X" % (v, v, v)


ATTRS = [
    "android:colorBackground", "colorOnBackground", "colorSurface", "colorOnSurface",
    "colorSurfaceVariant", "colorOnSurfaceVariant", "colorOutline", "colorOutlineVariant",
    "colorSurfaceInverse", "colorOnSurfaceInverse", "colorSurfaceDim", "colorSurfaceBright",
    "colorSurfaceContainerLowest", "colorSurfaceContainerLow", "colorSurfaceContainer",
    "colorSurfaceContainerHigh", "colorSurfaceContainerHighest",
]
LIGHT = [98, 10, 98, 10, 90, 30, 50, 80, 20, 95, 87, 98, 100, 96, 94, 92, 90]
DARK = [6, 90, 6, 90, 30, 80, 60, 30, 90, 20, 6, 24, 4, 10, 12, 17, 22]


def build(tones):
    out = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>", '    <style name="ThemeOverlay_ZXNeutral" parent="">']
    for attr, tone in zip(ATTRS, tones):
        out.append('        <item name="%s">%s</item>' % (attr, grey(tone)))
    out.append("    </style>")
    out.append("</resources>")
    return "\n".join(out) + "\n"


write_new(RES + "/values/zx_neutral.xml", build(LIGHT))
write_new(RES + "/values-night/zx_neutral.xml", build(DARK))

add_strings([
    ("bg_accent", "Accent background"),
    ("bg_accent_summary", "Tint app background and surfaces with the accent color"),
])

write_new(RES + "/drawable/zx_ic_bg_accent.xml", '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24"
    android:tint="?attr/colorControlNormal">
  <path
      android:fillColor="#FF000000"
      android:pathData="M17.66,7.93L12,2.27 6.34,7.93c-3.12,3.12 -3.12,8.19 0,11.31C7.9,20.8 9.95,21.58 12,21.58s4.1,-0.78 5.66,-2.34c3.12,-3.12 3.12,-8.19 0,-11.31zM12,19.59c-1.6,0 -3.11,-0.62 -4.24,-1.76C6.62,16.69 6,15.19 6,13.59s0.62,-3.11 1.76,-4.24L12,5.1v14.49z"/>
</vector>
''')

d = Doc(RES + "/xml/preference.xml")
d.before(
    '    </PreferenceCategory>\n\n    <com.wirelessalien.zipxtract.preference.LongClickablePreference\n        android:key="key_extract_path"',
    '''
        <SwitchPreferenceCompat
            android:key="ui_bg_accent"
            android:title="@string/bg_accent"
            android:summary="@string/bg_accent_summary"
            android:defaultValue="true"
            android:icon="@drawable/zx_ic_bg_accent"/>
''',
    label="preference anchor",
)
d.save()

d = Doc(JAVA + "/helper/UiPrefs.kt")
d.sub(
    '    const val ACCENT_CLASSIC = "classic"\n',
    '    const val ACCENT_CLASSIC = "classic"\n    const val KEY_BG_ACCENT = "ui_bg_accent"\n',
    label="constants",
)
d.sub(
    "            activity.theme.applyStyle(it.styleRes, true)\n        }\n    }\n",
    "            activity.theme.applyStyle(it.styleRes, true)\n        }\n"
    "        if (!bgAccent(activity)) {\n"
    "            activity.theme.applyStyle(R.style.ThemeOverlay_ZXNeutral, true)\n"
    "        }\n"
    "    }\n\n"
    "    fun bgAccent(context: Context): Boolean {\n"
    "        return PreferenceManager.getDefaultSharedPreferences(context).getBoolean(KEY_BG_ACCENT, true)\n"
    "    }\n",
    label="applyAccent",
)
m = re.search(r"    fun signature\(context: Context\): String = [^\n]*", d.text)
if m is None:
    raise SystemExit("[patch] UiPrefs.kt: signature not found")
d.text = d.text.replace(m.group(0), m.group(0) + ' + "|" + bgAccent(context)')
d.save()

d = Doc(JAVA + "/fragment/SettingsFragment.kt")
d.sub(
    "        } else if (key == UiPrefs.KEY_UI_SCALE) {\n",
    "        } else if (key == UiPrefs.KEY_UI_SCALE || key == UiPrefs.KEY_BG_ACCENT) {\n",
    label="settings recreate",
)
d.save()

mark(TAG)
print("ok " + TAG)
