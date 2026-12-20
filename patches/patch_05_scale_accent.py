import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p05-scale-accent"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

# ---------------------------------------------------------------- color math
M = [[0.4124564, 0.3575761, 0.1804375],
     [0.2126729, 0.7151522, 0.0721750],
     [0.0193339, 0.1191920, 0.9503041]]
MI = [[3.2404542, -1.5371385, -0.4985314],
      [-0.9692660, 1.8760108, 0.0415560],
      [0.0556434, -0.2040259, 1.0572252]]
WHITE = (0.95047, 1.0, 1.08883)
EPS = (6.0 / 29.0) ** 3


def to_lin(c):
    c /= 255.0
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def from_lin(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * (max(c, 0.0) ** (1 / 2.4)) - 0.055


def f(t):
    return t ** (1 / 3.0) if t > EPS else t / (3 * (6.0 / 29.0) ** 2) + 4.0 / 29.0


def finv(t):
    return t ** 3 if t > 6.0 / 29.0 else 3 * (6.0 / 29.0) ** 2 * (t - 4.0 / 29.0)


def hex_to_lch(h):
    r, g, b = [to_lin(int(h[i:i + 2], 16)) for i in (1, 3, 5)]
    x = M[0][0] * r + M[0][1] * g + M[0][2] * b
    y = M[1][0] * r + M[1][1] * g + M[1][2] * b
    z = M[2][0] * r + M[2][1] * g + M[2][2] * b
    fx, fy, fz = f(x / WHITE[0]), f(y / WHITE[1]), f(z / WHITE[2])
    L = 116 * fy - 16
    a = 500 * (fx - fy)
    bb = 200 * (fy - fz)
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def lch_to_lin(L, C, h):
    a = C * math.cos(math.radians(h))
    b = C * math.sin(math.radians(h))
    fy = (L + 16) / 116
    fx = fy + a / 500
    fz = fy - b / 200
    x, y, z = finv(fx) * WHITE[0], finv(fy) * WHITE[1], finv(fz) * WHITE[2]
    return [MI[i][0] * x + MI[i][1] * y + MI[i][2] * z for i in range(3)]


def in_gamut(lin):
    return all(-0.0005 <= c <= 1.0005 for c in lin)


def tone(h, C, L):
    if L >= 99.5:
        return "#FFFFFF"
    if L <= 0.5:
        return "#000000"
    lin = lch_to_lin(L, C, h)
    if not in_gamut(lin):
        lo, hi = 0.0, C
        for _ in range(28):
            mid = (lo + hi) / 2
            if in_gamut(lch_to_lin(L, mid, h)):
                lo = mid
            else:
                hi = mid
        lin = lch_to_lin(L, lo, h)
    return "#%02X%02X%02X" % tuple(max(0, min(255, round(from_lin(c) * 255))) for c in lin)


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


ACCENTS = [
    ("ocean", "Ocean", "#1E88E5"),
    ("indigo", "Indigo", "#4F5BD5"),
    ("violet", "Violet", "#8400FF"),
    ("lavender", "Lavender", "#8C8CF0"),
    ("orchid", "Orchid", "#C13FD0"),
    ("rose", "Rose", "#E91E63"),
    ("coral", "Coral", "#FF645E"),
    ("orange", "Orange", "#F2711C"),
    ("amber", "Amber", "#F5A800"),
    ("lime", "Lime", "#7CB342"),
    ("emerald", "Emerald", "#00A878"),
    ("teal", "Teal", "#00897B"),
    ("cyan", "Cyan", "#00ACC1"),
    ("slate", "Slate", "#607D8B"),
]

ATTRS = [
    ("colorPrimary", "primary"), ("colorOnPrimary", "onPrimary"),
    ("colorPrimaryContainer", "primaryContainer"), ("colorOnPrimaryContainer", "onPrimaryContainer"),
    ("colorSecondary", "secondary"), ("colorOnSecondary", "onSecondary"),
    ("colorSecondaryContainer", "secondaryContainer"), ("colorOnSecondaryContainer", "onSecondaryContainer"),
    ("colorTertiary", "tertiary"), ("colorOnTertiary", "onTertiary"),
    ("colorTertiaryContainer", "tertiaryContainer"), ("colorOnTertiaryContainer", "onTertiaryContainer"),
    ("colorError", "error"), ("colorOnError", "onError"),
    ("colorErrorContainer", "errorContainer"), ("colorOnErrorContainer", "onErrorContainer"),
    ("android:colorBackground", "background"), ("colorOnBackground", "onBackground"),
    ("colorSurface", "surface"), ("colorOnSurface", "onSurface"),
    ("colorSurfaceVariant", "surfaceVariant"), ("colorOnSurfaceVariant", "onSurfaceVariant"),
    ("colorOutline", "outline"), ("colorOutlineVariant", "outlineVariant"),
    ("colorSurfaceInverse", "inverseSurface"), ("colorOnSurfaceInverse", "inverseOnSurface"),
    ("colorPrimaryInverse", "inversePrimary"),
    ("colorPrimaryFixed", "primaryFixed"), ("colorOnPrimaryFixed", "onPrimaryFixed"),
    ("colorPrimaryFixedDim", "primaryFixedDim"), ("colorOnPrimaryFixedVariant", "onPrimaryFixedVariant"),
    ("colorSecondaryFixed", "secondaryFixed"), ("colorOnSecondaryFixed", "onSecondaryFixed"),
    ("colorSecondaryFixedDim", "secondaryFixedDim"), ("colorOnSecondaryFixedVariant", "onSecondaryFixedVariant"),
    ("colorTertiaryFixed", "tertiaryFixed"), ("colorOnTertiaryFixed", "onTertiaryFixed"),
    ("colorTertiaryFixedDim", "tertiaryFixedDim"), ("colorOnTertiaryFixedVariant", "onTertiaryFixedVariant"),
    ("colorSurfaceDim", "surfaceDim"), ("colorSurfaceBright", "surfaceBright"),
    ("colorSurfaceContainerLowest", "surfaceContainerLowest"), ("colorSurfaceContainerLow", "surfaceContainerLow"),
    ("colorSurfaceContainer", "surfaceContainer"), ("colorSurfaceContainerHigh", "surfaceContainerHigh"),
    ("colorSurfaceContainerHighest", "surfaceContainerHighest"),
]


def scheme(seed, dark):
    _, seed_c, h = hex_to_lch(seed)
    cp = clamp(seed_c, 14, 64)
    cs = clamp(cp * 0.38, 8, 22)
    ct = clamp(cp * 0.62, 10, 34)
    cn = clamp(cp * 0.07, 1.2, 4.0)
    cnv = clamp(cp * 0.14, 3.0, 8.0)
    P = lambda t: tone(h, cp, t)
    S = lambda t: tone(h + 12, cs, t)
    T = lambda t: tone(h + 60, ct, t)
    N = lambda t: tone(h, cn, t)
    NV = lambda t: tone(h, cnv, t)
    if dark:
        r = dict(
            primary=P(80), onPrimary=P(20), primaryContainer=P(30), onPrimaryContainer=P(90),
            secondary=S(80), onSecondary=S(20), secondaryContainer=S(30), onSecondaryContainer=S(90),
            tertiary=T(80), onTertiary=T(20), tertiaryContainer=T(30), onTertiaryContainer=T(90),
            error="#FFB4AB", onError="#690005", errorContainer="#93000A", onErrorContainer="#FFDAD6",
            background=N(6), onBackground=N(90), surface=N(6), onSurface=N(90),
            surfaceVariant=NV(30), onSurfaceVariant=NV(80), outline=NV(60), outlineVariant=NV(30),
            inverseSurface=N(90), inverseOnSurface=N(20), inversePrimary=P(40),
            surfaceDim=N(6), surfaceBright=N(24), surfaceContainerLowest=N(4), surfaceContainerLow=N(10),
            surfaceContainer=N(12), surfaceContainerHigh=N(17), surfaceContainerHighest=N(22),
        )
    else:
        r = dict(
            primary=P(40), onPrimary=P(100), primaryContainer=P(90), onPrimaryContainer=P(10),
            secondary=S(40), onSecondary=S(100), secondaryContainer=S(90), onSecondaryContainer=S(10),
            tertiary=T(40), onTertiary=T(100), tertiaryContainer=T(90), onTertiaryContainer=T(10),
            error="#BA1A1A", onError="#FFFFFF", errorContainer="#FFDAD6", onErrorContainer="#410002",
            background=N(98), onBackground=N(10), surface=N(98), onSurface=N(10),
            surfaceVariant=NV(90), onSurfaceVariant=NV(30), outline=NV(50), outlineVariant=NV(80),
            inverseSurface=N(20), inverseOnSurface=N(95), inversePrimary=P(80),
            surfaceDim=N(87), surfaceBright=N(98), surfaceContainerLowest=N(100), surfaceContainerLow=N(96),
            surfaceContainer=N(94), surfaceContainerHigh=N(92), surfaceContainerHighest=N(90),
        )
    r.update(
        primaryFixed=P(90), onPrimaryFixed=P(10), primaryFixedDim=P(80), onPrimaryFixedVariant=P(30),
        secondaryFixed=S(90), onSecondaryFixed=S(10), secondaryFixedDim=S(80), onSecondaryFixedVariant=S(30),
        tertiaryFixed=T(90), onTertiaryFixed=T(10), tertiaryFixedDim=T(80), onTertiaryFixedVariant=T(30),
    )
    return r


def style_name(key):
    return "ThemeOverlay_ZXAccent_" + key.capitalize()


def build_xml(dark):
    out = ['<?xml version="1.0" encoding="utf-8"?>', "<resources>"]
    for key, _label, seed in ACCENTS:
        sc = scheme(seed, dark)
        out.append('    <style name="%s" parent="">' % style_name(key))
        for attr, role in ATTRS:
            out.append('        <item name="%s">%s</item>' % (attr, sc[role]))
        out.append("    </style>")
    out.append("</resources>")
    return "\n".join(out) + "\n"


write_new(RES + "/values/zx_accents.xml", build_xml(False))
write_new(RES + "/values-night/zx_accents.xml", build_xml(True))

accent_lines = []
for key, label, seed in ACCENTS:
    swatch = tone(hex_to_lch(seed)[2], clamp(hex_to_lch(seed)[1], 14, 64), 50)
    accent_lines.append('        Accent("%s", "%s", 0xFF%s.toInt(), R.style.%s)' % (key, label, swatch[1:], style_name(key)))

write_new(JAVA + "/helper/UiPrefs.kt", '''package com.wirelessalien.zipxtract.helper

import android.app.Activity
import android.content.Context
import android.content.res.Configuration
import androidx.preference.PreferenceManager
import com.wirelessalien.zipxtract.R
import kotlin.math.roundToInt

object UiPrefs {
    const val KEY_UI_SCALE = "ui_scale"
    const val KEY_ACCENT = "ui_accent"
    const val ACCENT_DYNAMIC = "dynamic"
    const val ACCENT_CLASSIC = "classic"

    data class Accent(val key: String, val label: String, val swatch: Int, val styleRes: Int)

    val accents: List<Accent> = listOf(
''' + ",\n".join(accent_lines) + '''
    )

    fun accentKey(context: Context): String {
        return PreferenceManager.getDefaultSharedPreferences(context)
            .getString(KEY_ACCENT, ACCENT_DYNAMIC) ?: ACCENT_DYNAMIC
    }

    fun useDynamicColors(context: Context): Boolean = accentKey(context) == ACCENT_DYNAMIC

    fun scale(context: Context): Float {
        val value = PreferenceManager.getDefaultSharedPreferences(context)
            .getString(KEY_UI_SCALE, "100")?.toIntOrNull() ?: 100
        return value.coerceIn(50, 200) / 100f
    }

    // Scales the whole UI by changing the density the activity resources use.
    fun wrap(base: Context): Context {
        val scale = scale(base)
        if (scale == 1f) return base
        val config = Configuration(base.resources.configuration)
        config.densityDpi = (config.densityDpi * scale).roundToInt().coerceAtLeast(80)
        return base.createConfigurationContext(config)
    }

    fun applyAccent(activity: Activity) {
        val key = accentKey(activity)
        accents.firstOrNull { it.key == key }?.let {
            activity.theme.applyStyle(it.styleRes, true)
        }
    }

    fun signature(context: Context): String = scale(context).toString() + "|" + accentKey(context)

    fun accentLabel(context: Context): String {
        return when (val key = accentKey(context)) {
            ACCENT_DYNAMIC -> context.getString(R.string.accent_system)
            ACCENT_CLASSIC -> context.getString(R.string.accent_classic)
            else -> accents.firstOrNull { it.key == key }?.label ?: context.getString(R.string.accent_classic)
        }
    }
}
''')

add_strings([
    ("appearance", "Appearance"),
    ("ui_scale", "UI scale"),
    ("accent_color", "Accent color"),
    ("accent_system", "System (wallpaper)"),
    ("accent_classic", "Classic"),
])

# arrays
scales = [75, 80, 85, 90, 95, 100, 105, 110, 115, 120, 130, 140, 150]
d = Doc(RES + "/values/arrays.xml")
entries = "".join("        <item>%d%%%s</item>\n" % (s, " (default)" if s == 100 else "") for s in scales)
values = "".join("        <item>%d</item>\n" % s for s in scales)
d.sub(
    "</resources>",
    '    <string-array name="ui_scale_entries">\n' + entries + '    </string-array>\n    <string-array name="ui_scale_values">\n' + values + "    </string-array>\n</resources>",
)
d.save()

# icons
write_new(RES + "/drawable/ic_ui_scale.xml", '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24"
    android:tint="?attr/colorControlNormal">
  <path
      android:fillColor="#FF000000"
      android:pathData="M15.5,14h-0.79l-0.28,-0.27C15.41,12.59 16,11.11 16,9.5 16,5.91 13.09,3 9.5,3S3,5.91 3,9.5 5.91,16 9.5,16c1.61,0 3.09,-0.59 4.23,-1.57l0.27,0.28v0.79l5,4.99L20.49,19l-4.99,-5zM9.5,14C7.01,14 5,11.99 5,9.5S7.01,5 9.5,5 14,7.01 14,9.5 11.99,14 9.5,14zM12,10h-2v2L9,12v-2L7,10L7,9h2L9,7h1v2h2v1z"/>
</vector>
''')
write_new(RES + "/drawable/ic_palette.xml", '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24"
    android:tint="?attr/colorControlNormal">
  <path
      android:fillColor="#FF000000"
      android:pathData="M12,3c-4.97,0 -9,4.03 -9,9s4.03,9 9,9c0.83,0 1.5,-0.67 1.5,-1.5 0,-0.39 -0.15,-0.74 -0.39,-1.01 -0.23,-0.26 -0.38,-0.61 -0.38,-0.99 0,-0.83 0.67,-1.5 1.5,-1.5L16,16c2.76,0 5,-2.24 5,-5 0,-4.42 -4.03,-8 -9,-8zM6.5,12c-0.83,0 -1.5,-0.67 -1.5,-1.5S5.67,9 6.5,9 8,9.67 8,10.5 7.33,12 6.5,12zM9.5,8C8.67,8 8,7.33 8,6.5S8.67,5 9.5,5s1.5,0.67 1.5,1.5S10.33,8 9.5,8zM14.5,8c-0.83,0 -1.5,-0.67 -1.5,-1.5S13.67,5 14.5,5s1.5,0.67 1.5,1.5S15.33,8 14.5,8zM17.5,12c-0.83,0 -1.5,-0.67 -1.5,-1.5S16.67,9 17.5,9s1.5,0.67 1.5,1.5S18.33,12 17.5,12z"/>
</vector>
''')

# preference screen
d = Doc(RES + "/xml/preference.xml")
d.before(
    '    <com.wirelessalien.zipxtract.preference.LongClickablePreference\n        android:key="key_extract_path"',
    '''    <PreferenceCategory
        android:title="@string/appearance">

        <ListPreference
            android:key="ui_scale"
            android:title="@string/ui_scale"
            android:entries="@array/ui_scale_entries"
            android:entryValues="@array/ui_scale_values"
            android:defaultValue="100"
            android:icon="@drawable/ic_ui_scale"
            app:useSimpleSummaryProvider="true"/>

        <Preference
            android:key="ui_accent"
            android:title="@string/accent_color"
            android:icon="@drawable/ic_palette"/>
    </PreferenceCategory>

''',
    label="preference anchor",
)
d.save()

# settings fragment
d = Doc(JAVA + "/fragment/SettingsFragment.kt")
d.imports([
    "import android.graphics.Color",
    "import android.graphics.drawable.GradientDrawable",
    "import android.os.Build",
    "import android.text.TextUtils",
    "import android.view.Gravity",
    "import android.view.ViewGroup",
    "import android.widget.GridLayout",
    "import android.widget.LinearLayout",
    "import android.widget.ScrollView",
    "import android.widget.TextView",
    "import androidx.core.content.ContextCompat",
    "import com.google.android.material.color.MaterialColors",
    "import com.google.android.material.dialog.MaterialAlertDialogBuilder",
    "import com.wirelessalien.zipxtract.helper.UiPrefs",
])
d.sub(
    "        setPreferencesFromResource(R.xml.preference, rootKey)\n",
    "        setPreferencesFromResource(R.xml.preference, rootKey)\n        setupAppearancePrefs()\n",
)
d.before(
    "    private fun updateSharedArchiveActionEnabled(sharedPreferences: SharedPreferences) {\n",
    '''    private fun setupAppearancePrefs() {
        val accentPref = findPreference<Preference>(UiPrefs.KEY_ACCENT) ?: return
        accentPref.summary = UiPrefs.accentLabel(requireContext())
        accentPref.setOnPreferenceClickListener {
            showAccentDialog()
            true
        }
    }

    private fun showAccentDialog() {
        val ctx = requireContext()
        val sp = PreferenceManager.getDefaultSharedPreferences(ctx)
        val stored = UiPrefs.accentKey(ctx)
        val dynamicSupported = Build.VERSION.SDK_INT >= Build.VERSION_CODES.S
        val selectedKey = if (stored == UiPrefs.ACCENT_DYNAMIC && !dynamicSupported) UiPrefs.ACCENT_CLASSIC else stored
        val density = resources.displayMetrics.density
        fun dp(v: Int): Int = (v * density).toInt()
        val ringColor = MaterialColors.getColor(ctx, com.google.android.material.R.attr.colorOnSurface, Color.BLACK)

        val cells = ArrayList<Pair<String, String>>()
        if (dynamicSupported) cells.add(Pair(UiPrefs.ACCENT_DYNAMIC, getString(R.string.accent_system)))
        cells.add(Pair(UiPrefs.ACCENT_CLASSIC, getString(R.string.accent_classic)))
        for (accent in UiPrefs.accents) cells.add(Pair(accent.key, accent.label))

        val grid = GridLayout(ctx)
        grid.columnCount = 4
        grid.setPadding(dp(12), dp(8), dp(12), dp(8))

        var dialog: androidx.appcompat.app.AlertDialog? = null

        for ((key, label) in cells) {
            val swatch = View(ctx)
            val shape = GradientDrawable()
            shape.shape = GradientDrawable.OVAL
            when (key) {
                UiPrefs.ACCENT_DYNAMIC -> {
                    shape.gradientType = GradientDrawable.SWEEP_GRADIENT
                    shape.setColors(
                        intArrayOf(
                            0xFFE91E63.toInt(), 0xFFFFB300.toInt(), 0xFF00C853.toInt(),
                            0xFF00B0FF.toInt(), 0xFF7C4DFF.toInt(), 0xFFE91E63.toInt()
                        )
                    )
                }
                UiPrefs.ACCENT_CLASSIC -> shape.setColor(ContextCompat.getColor(ctx, R.color.md_theme_primary))
                else -> shape.setColor(UiPrefs.accents.first { it.key == key }.swatch)
            }
            if (key == selectedKey) shape.setStroke(dp(3), ringColor)
            swatch.background = shape

            val text = TextView(ctx)
            text.text = label
            text.textSize = 11f
            text.gravity = Gravity.CENTER
            text.maxLines = 1
            text.ellipsize = TextUtils.TruncateAt.END

            val cell = LinearLayout(ctx)
            cell.orientation = LinearLayout.VERTICAL
            cell.gravity = Gravity.CENTER_HORIZONTAL
            cell.setPadding(0, dp(8), 0, dp(8))
            cell.addView(swatch, LinearLayout.LayoutParams(dp(44), dp(44)))
            val textParams = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            textParams.topMargin = dp(4)
            cell.addView(text, textParams)
            cell.setOnClickListener {
                sp.edit { putString(UiPrefs.KEY_ACCENT, key) }
                dialog?.dismiss()
                requireActivity().recreate()
            }

            val params = GridLayout.LayoutParams(GridLayout.spec(GridLayout.UNDEFINED), GridLayout.spec(GridLayout.UNDEFINED, 1f))
            params.width = 0
            grid.addView(cell, params)
        }

        val scroll = ScrollView(ctx)
        scroll.addView(grid)
        dialog = MaterialAlertDialogBuilder(ctx, R.style.MaterialDialog)
            .setTitle(R.string.accent_color)
            .setView(scroll)
            .setNegativeButton(R.string.cancel, null)
            .show()
    }

''',
    label="settings insert",
)
d.sub(
    "        if (key == BroadcastConstants.PREFERENCE_SEND_INTENT_ONLY_ARCHIVE) {\n            updateSharedArchiveActionEnabled(sharedPreferences)\n        }\n",
    "        if (key == BroadcastConstants.PREFERENCE_SEND_INTENT_ONLY_ARCHIVE) {\n            updateSharedArchiveActionEnabled(sharedPreferences)\n        } else if (key == UiPrefs.KEY_UI_SCALE) {\n            requireActivity().recreate()\n        }\n",
    label="settings pref change",
)
d.save()

# activities
for rel in ("/activity/MainActivity.kt", "/activity/SettingsActivity.kt", "/activity/OpenWithActivity.kt"):
    d = Doc(JAVA + rel)
    d.imports(["import com.wirelessalien.zipxtract.helper.UiPrefs"])
    extra_sig = "        uiSignature = UiPrefs.signature(this)\n" if rel.endswith("MainActivity.kt") else ""
    d.sub(
        "    override fun onCreate(savedInstanceState: Bundle?) {\n        super.onCreate(savedInstanceState)\n",
        "    override fun attachBaseContext(newBase: android.content.Context) {\n        super.attachBaseContext(UiPrefs.wrap(newBase))\n    }\n\n    override fun onCreate(savedInstanceState: Bundle?) {\n        UiPrefs.applyAccent(this)\n" + extra_sig + "        super.onCreate(savedInstanceState)\n",
        label="onCreate " + rel,
    )
    if rel.endswith("MainActivity.kt"):
        d.sub(
            "    private lateinit var callback: OnBackPressedCallback\n",
            "    private lateinit var callback: OnBackPressedCallback\n    private var uiSignature: String? = null\n",
        )
        d.before(
            "    private fun setupSearchView() {\n",
            "    override fun onResume() {\n        super.onResume()\n        val applied = uiSignature\n        if (applied != null && applied != UiPrefs.signature(this)) {\n            recreate()\n        }\n    }\n\n",
        )
    d.save()

# application: dynamic colors only when the accent is 'System'
d = Doc(JAVA + "/App.kt")
d.imports(["import com.wirelessalien.zipxtract.helper.UiPrefs"])
d.sub(
    "        DynamicColors.applyToActivitiesIfAvailable(this)\n",
    "        DynamicColors.applyToActivitiesIfAvailable(this) { _, _ -> UiPrefs.useDynamicColors(this@App) }\n",
)
d.save()

mark(TAG)
print("ok " + TAG)
