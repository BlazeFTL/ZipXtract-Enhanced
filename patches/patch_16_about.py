import html
import os
import re
import sys
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p16-about"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

REPO = "https://github.com/BlazeFTL/ZipXtract-Enhanced"
md = Doc("README.md").text


def clean(s):
    s = re.sub(r"<[^>]+>", "", s).replace("**", "").replace("`", "")
    return " ".join(html.unescape(s).split())


tagline = re.search(r'<p align="center">\s*(A fork of.*?)</p>', md, re.S)
features = re.findall(r'<img src="\.github/assets/(ic-[\w-]+)\.svg"[^>]*></td>\s*<td><b>(.*?)</b><br>(.*?)</td>', md, re.S)
formats = re.findall(r"^\| \*\*(\w+)\*\* \| (.+?) \|$", md, re.M)
note = re.search(r"^It installs .*$", md, re.M)
if not (tagline and features and formats and note):
    raise SystemExit("[patch] README.md: About content not found")


def split_flags(d):
    out, cmd, n, i = [], "", 0, 0
    num = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
    while i < len(d):
        c = d[i]
        if c.isalpha():
            cmd, n = c, 0
            out.append(c)
            i += 1
        elif c in " ,\t\r\n":
            i += 1
        elif cmd in "aA" and n % 7 in (3, 4):
            out.append(c)
            n += 1
            i += 1
        else:
            m = num.match(d, i)
            out.append(m.group())
            n += 1
            i = m.end()
    return " ".join(out)


def vector(size, viewport, paths):
    return ('<vector xmlns:android="http://schemas.android.com/apk/res/android"\n'
            '    android:width="%ddp"\n    android:height="%ddp"\n'
            '    android:viewportWidth="%d"\n    android:viewportHeight="%d">\n%s</vector>\n'
            % (size, size, viewport, viewport, paths))


def svg_to_vector(name):
    with open(fp(".github/assets/%s.svg" % name), encoding="utf-8") as f:
        root = ET.fromstring(f.read())
    paths = []

    def walk(el, inherited):
        a = dict(inherited, **el.attrib)
        tag = el.tag.split("}")[-1]
        data = None
        if tag == "path":
            data = split_flags(a["d"])
        elif tag == "circle":
            cx, cy, r = (float(a[k]) for k in ("cx", "cy", "r"))
            data = "M%g,%ga%g,%g 0 1 0 %g,0a%g,%g 0 1 0 %g,0Z" % (cx - r, cy, r, r, 2 * r, r, r, -2 * r)
        elif tag == "rect":
            x, y, w, h, r = (float(a.get(k, 0)) for k in ("x", "y", "width", "height", "rx"))
            data = ("M%g,%gH%gA%g,%g 0 0 1 %g,%gV%gA%g,%g 0 0 1 %g,%gH%gA%g,%g 0 0 1 %g,%gV%gA%g,%g 0 0 1 %g,%gZ"
                    % (x + r, y, x + w - r, r, r, x + w, y + r, y + h - r, r, r, x + w - r, y + h,
                       x + r, r, r, x, y + h - r, y + r, r, r, x + r, y))
        if data:
            fill = a.get("fill", "#000")
            attrs = ['android:pathData="%s"' % data,
                     'android:fillColor="%s"' % ("#00000000" if fill == "none" else fill)]
            if a.get("stroke", "none") != "none":
                attrs += ['android:strokeColor="%s"' % a["stroke"],
                          'android:strokeWidth="%s"' % a.get("stroke-width", "1"),
                          'android:strokeLineCap="%s"' % a.get("stroke-linecap", "butt"),
                          'android:strokeLineJoin="%s"' % a.get("stroke-linejoin", "miter")]
            if "opacity" in a:
                attrs.append('android:strokeAlpha="%g"' % float(a["opacity"]))
            paths.append("  <path\n      " + "\n      ".join(attrs) + "/>\n")
        if tag in ("svg", "g"):
            passed = {k: v for k, v in a.items() if k not in ("width", "height", "viewBox")}
            for child in el:
                walk(child, passed if tag == "g" else {})

    walk(root, {})
    res_name = "zx_about_" + name[3:].replace("-", "_")
    write_new(RES + "/drawable/%s.xml" % res_name, vector(40, 48, "".join(paths)))
    return res_name


def line_icon(name, data):
    write_new(RES + "/drawable/zx_about_%s.xml" % name, vector(24, 24,
        '  <path\n      android:fillColor="#00000000"\n      android:strokeColor="#FF000000"\n'
        '      android:strokeWidth="1.8"\n      android:strokeLineCap="round"\n'
        '      android:strokeLineJoin="round"\n      android:pathData="%s"/>\n' % data))
    return "zx_about_" + name


strings = []


def s(key, value):
    value = value.replace("\\", "\\\\").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    value = value.replace("'", "\\'").replace('"', '\\"')
    strings.append('    <string name="zx_about_%s" translatable="false">%s</string>\n' % (key, value))
    return "@string/zx_about_" + key


def text(value, size, color="?attr/colorOnSurface", extra=""):
    return ('<TextView android:layout_width="match_parent" android:layout_height="wrap_content" '
            'android:text="%s" android:textSize="%dsp" android:textColor="%s" %s/>\n' % (value, size, color, extra))


def row(icon, title, sub, view_id="", tint=True):
    click = ""
    if view_id:
        click = ('android:id="@+id/%s" android:clickable="true" android:focusable="true" '
                 'android:background="?attr/selectableItemBackground" ' % view_id)
    size = 24 if tint else 40
    tint_attr = 'app:tint="?attr/colorPrimary" ' if tint else ""
    return ('<LinearLayout %sandroid:layout_width="match_parent" android:layout_height="wrap_content" '
            'android:orientation="horizontal" android:gravity="center_vertical" android:paddingHorizontal="16dp" '
            'android:paddingVertical="12dp">\n'
            '<ImageView android:layout_width="%ddp" android:layout_height="%ddp" android:src="@drawable/%s" %s'
            'android:importantForAccessibility="no"/>\n'
            '<LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" '
            'android:layout_marginStart="16dp" android:orientation="vertical">\n%s%s</LinearLayout>\n</LinearLayout>\n'
            % (click, size, size, icon, tint_attr, text(title, 15, extra='android:textStyle="bold"'),
               text(sub, 13, "?attr/colorOnSurfaceVariant") if sub else ""))


def section(title, body):
    head = text(title, 13, "?attr/colorPrimary",
                'android:textStyle="bold" android:layout_marginTop="24dp" android:layout_marginBottom="8dp" '
                'android:paddingHorizontal="8dp"')
    return head + ('<com.google.android.material.card.MaterialCardView style="@style/Widget.Material3.CardView.Filled" '
                   'android:layout_width="match_parent" android:layout_height="wrap_content" app:cardCornerRadius="20dp">\n'
                   '<LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" '
                   'android:orientation="vertical" android:paddingVertical="4dp">\n%s</LinearLayout>\n'
                   '</com.google.android.material.card.MaterialCardView>\n' % body)


feature_rows = "".join(
    row(svg_to_vector(icon), s("f%d" % i, clean(title)), s("f%d_sub" % i, clean(desc)), tint=False)
    for i, (icon, title, desc) in enumerate(features)
)
format_rows = "".join(
    text(s("fmt%d" % i, clean(kind)), 15, extra='android:textStyle="bold" android:paddingHorizontal="16dp" android:paddingTop="10dp"')
    + text(s("fmt%d_sub" % i, clean(body)), 13, "?attr/colorOnSurfaceVariant",
           'android:paddingHorizontal="16dp" android:paddingBottom="10dp"')
    for i, (kind, body) in enumerate(formats)
)

links = "".join([
    row("ic_github", s("source", "Source code"), s("source_sub", "BlazeFTL/ZipXtract-Enhanced"), "zx_source"),
    row(line_icon("issue", "M12,3A9,9 0 1 0 12,21A9,9 0 1 0 12,3ZM12,7.5V13M12,16.5V16.6"),
        s("issue", "Report an issue"), "", "zx_issue"),
    row(line_icon("share", "M12,15V3.5M8,7.5L12,3.5L16,7.5M6,11H5V20.5H19V11H18"),
        s("share", "Share app"), "", "zx_share"),
    row(line_icon("fork", "M7,7.5V9A3,3 0 0 0 10,12H14A3,3 0 0 0 17,9V7.5M12,12V16.5M7,3.5A2,2 0 1 0 7,7.5A2,2 0 1 0 7,3.5ZM17,3.5A2,2 0 1 0 17,7.5A2,2 0 1 0 17,3.5ZM12,16.5A2,2 0 1 0 12,20.5A2,2 0 1 0 12,16.5Z"),
        s("upstream", "Original project"), s("upstream_sub", "ZipXtract by WirelessAlien"), "zx_upstream"),
    row(line_icon("heart", "M12,20C5,15.5 3,12 3,8.8A4.6,4.6 0 0 1 12,7A4.6,4.6 0 0 1 21,8.8C21,12 19,15.5 12,20Z"),
        s("donate", "Support the original author"), "", "zx_donate"),
    row(line_icon("license", "M6,3H14L19,8V21H6ZM14,3V8H19M9,13H16M9,17H14"),
        s("license", "License"), s("license_sub", "GPL-3.0"), "zx_license"),
    row(line_icon("privacy", "M12,3L20,6V11.5C20,16.5 16.5,19.8 12,21C7.5,19.8 4,16.5 4,11.5V6ZM9,12L11,14L15,10"),
        s("privacy", "Privacy policy"), "", "zx_privacy"),
])

line_icon("download", "M12,4V15M7,10.5L12,15.5L17,10.5M5,20H19")

center = 'android:gravity="center"'
hero = (
    '<ImageView android:layout_width="96dp" android:layout_height="96dp" android:layout_gravity="center_horizontal" '
    'android:src="@mipmap/ic_launcher" android:importantForAccessibility="no"/>\n'
    + text("@string/app_label", 24, extra='android:textStyle="bold" android:layout_marginTop="12dp" ' + center)
    + '<TextView android:id="@+id/zx_version" android:layout_width="wrap_content" android:layout_height="wrap_content" '
      'android:layout_gravity="center_horizontal" android:layout_marginTop="8dp" android:paddingHorizontal="14dp" '
      'android:paddingVertical="4dp" android:background="@drawable/zx_about_pill" '
      'android:textColor="?attr/colorOnSecondaryContainer" android:textSize="12sp"/>\n'
    + text(s("tagline", clean(tagline.group(1))), 14, "?attr/colorOnSurfaceVariant",
           'android:layout_marginTop="14dp" ' + center)
    + '<com.google.android.material.button.MaterialButton android:id="@+id/zx_download" '
      'android:layout_width="match_parent" android:layout_height="56dp" android:layout_marginTop="18dp" '
      'android:text="%s" app:icon="@drawable/zx_about_download" app:iconGravity="textStart"/>\n'
      % s("download", "Download latest release")
)
install = text(s("note", clean(note.group(0))), 12, "?attr/colorOnSurfaceVariant",
               'android:layout_marginTop="20dp" ' + center)

write_new(RES + "/drawable/zx_about_pill.xml", '''<shape xmlns:android="http://schemas.android.com/apk/res/android">
  <corners android:radius="50dp"/>
  <solid android:color="?attr/colorSecondaryContainer"/>
</shape>
''')

layout = '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="vertical"
    android:clickable="true"
    android:background="?attr/colorSurface">
<com.google.android.material.appbar.MaterialToolbar
    android:id="@+id/zx_toolbar"
    android:layout_width="match_parent"
    android:layout_height="?attr/actionBarSize"
    app:title="%s"
    app:navigationIcon="@drawable/ic_arrow_back"
    app:navigationIconTint="?attr/colorOnSurface"/>
<androidx.core.widget.NestedScrollView
    android:layout_width="match_parent"
    android:layout_height="0dp"
    android:layout_weight="1">
<LinearLayout
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:padding="16dp">
%s</LinearLayout>
</androidx.core.widget.NestedScrollView>
</LinearLayout>
''' % (s("title", "About"), hero + section(s("enhanced", "What’s enhanced"), feature_rows)
       + section(s("formats", "Formats"), format_rows) + section(s("links", "Links"), links) + install)

write_new(RES + "/layout/fragment_about.xml", layout)
write_new(RES + "/values/zx_about_strings.xml",
          '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n' + "".join(strings) + "</resources>\n")

write_new(JAVA + "/fragment/AboutFragment.kt", '''/*
 *  Copyright (C) 2023  WirelessAlien <https://github.com/WirelessAlien>
 *
 *     This program is free software: you can redistribute it and/or modify
 *     it under the terms of the GNU General Public License as published by
 *     the Free Software Foundation, either version 3 of the License, or
 *     any later version.
 *
 *     This program is distributed in the hope that it will be useful,
 *     but WITHOUT ANY WARRANTY; without even the implied warranty of
 *     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 *     GNU General Public License for more details.
 *
 *     You should have received a copy of the GNU General Public License
 *     along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */

package com.wirelessalien.zipxtract.fragment

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import androidx.core.view.ViewCompat
import androidx.core.view.WindowInsetsCompat
import androidx.fragment.app.DialogFragment
import com.wirelessalien.zipxtract.BuildConfig
import com.wirelessalien.zipxtract.R
import com.wirelessalien.zipxtract.databinding.FragmentAboutBinding


class AboutFragment : DialogFragment() {
    private lateinit var binding: FragmentAboutBinding

    override fun onCreateView(
        inflater: LayoutInflater, container: ViewGroup?,
        savedInstanceState: Bundle?
    ): View {
        binding = FragmentAboutBinding.inflate(inflater, container, false)
        return binding.root
    }

    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        super.onViewCreated(view, savedInstanceState)

        ViewCompat.setOnApplyWindowInsetsListener(view) { v, insets ->
            val bars = insets.getInsets(
                WindowInsetsCompat.Type.systemBars() or WindowInsetsCompat.Type.displayCutout()
            )
            v.setPadding(bars.left, bars.top, bars.right, bars.bottom)
            insets
        }
        ViewCompat.requestApplyInsets(view)

        binding.zxToolbar.setNavigationOnClickListener {
            if (showsDialog) dismiss() else parentFragmentManager.popBackStack()
        }
        binding.zxVersion.text = "Version " + BuildConfig.VERSION_NAME

        val repo = "''' + REPO + '''"
        link(binding.zxDownload, "$repo/releases/latest")
        link(binding.zxSource, repo)
        link(binding.zxIssue, "$repo/issues")
        link(binding.zxUpstream, "https://github.com/WirelessAlien/ZipXtract")
        link(binding.zxLicense, "https://www.gnu.org/licenses/gpl-3.0.txt")
        link(binding.zxPrivacy, "https://sites.google.com/view/privacy-policy-zipxtract/home")

        binding.zxShare.setOnClickListener {
            val shareIntent = Intent(Intent.ACTION_SEND)
            shareIntent.type = "text/plain"
            shareIntent.putExtra(Intent.EXTRA_TEXT, "$repo/releases/latest")
            startActivity(Intent.createChooser(shareIntent, getString(R.string.share)))
        }

        if (getString(R.string.show_donation) == "true") {
            binding.zxDonate.setOnClickListener {
                DonationFragment().show(requireActivity().supportFragmentManager, "donationFragment")
            }
        } else {
            binding.zxDonate.visibility = View.GONE
        }
    }

    private fun link(view: View, url: String) {
        view.setOnClickListener {
            try {
                startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
            } catch (_: android.content.ActivityNotFoundException) {
            }
        }
    }
}
''')

mark(TAG)
print("ok " + TAG)
