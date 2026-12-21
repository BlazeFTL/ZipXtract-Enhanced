<p align="center">
  <img src=".github/assets/banner.png" alt="ZipXtract Enhanced" width="100%">
</p>

<p align="center">
  <a href="https://github.com/BlazeFTL/ZipXtract-Enhanced/releases/latest"><img src="https://img.shields.io/github/v/release/BlazeFTL/ZipXtract-Enhanced?style=for-the-badge&label=Release&color=1E76D2" alt="Release"></a>
  <a href="https://github.com/BlazeFTL/ZipXtract-Enhanced/releases"><img src="https://img.shields.io/github/downloads/BlazeFTL/ZipXtract-Enhanced/total?style=for-the-badge&label=Downloads&color=00897B" alt="Downloads"></a>
  <img src="https://img.shields.io/badge/Android-7.0%2B-3DDC84?style=for-the-badge&logo=android&logoColor=white" alt="Android 7.0+">
  <a href="License"><img src="https://img.shields.io/badge/License-GPL--3.0-607D8B?style=for-the-badge" alt="GPL-3.0"></a>
</p>

<p align="center">
  A fork of <a href="https://github.com/WirelessAlien/ZipXtract">ZipXtract</a> with a cleaner file manager, faster archive actions and deeper theming.
</p>

<p align="center">
  <a href="https://github.com/BlazeFTL/ZipXtract-Enhanced/releases/latest"><img src="https://img.shields.io/badge/Download-Latest_APK-1E76D2?style=for-the-badge&logo=github&logoColor=white" alt="Download" height="44"></a>
</p>

## Screenshots

<table align="center">
<tr>
<td align="center"><img src=".github/assets/multi-select.webp" width="200" alt="Multi-select"></td>
<td align="center"><img src=".github/assets/archive-menu.webp" width="200" alt="Archive actions"></td>
<td align="center"><img src=".github/assets/batch-menu.webp" width="200" alt="Batch actions"></td>
<td align="center"><img src=".github/assets/home.webp" width="200" alt="SD card switching"></td>
</tr>
<tr>
<td align="center"><sub><b>Multi-select</b></sub></td>
<td align="center"><sub><b>Archive actions</b></sub></td>
<td align="center"><sub><b>Batch actions</b></sub></td>
<td align="center"><sub><b>SD card switching</b></sub></td>
</tr>
<tr>
<td align="center"><img src=".github/assets/settings.webp" width="200" alt="Settings"></td>
<td align="center"><img src=".github/assets/accent.webp" width="200" alt="Accent colors"></td>
<td align="center"><img src=".github/assets/sort.webp" width="200" alt="Sorting"></td>
<td align="center"><img src=".github/assets/filter.webp" width="200" alt="Archive filter"></td>
</tr>
<tr>
<td align="center"><sub><b>Settings</b></sub></td>
<td align="center"><sub><b>Accent colors</b></sub></td>
<td align="center"><sub><b>Sorting</b></sub></td>
<td align="center"><sub><b>Archive filter</b></sub></td>
</tr>
</table>

## What’s enhanced

<table>
<tr>
<td width="64" align="center"><img src=".github/assets/ic-extract.svg" width="40" alt=""></td>
<td><b>One-tap archive actions</b><br>View, Extract here, Extract to <code>./&lt;Archive name&gt;/</code>, custom Extract, Test and Compress.</td>
</tr>
<tr>
<td width="64" align="center"><img src=".github/assets/ic-progress.svg" width="40" alt=""></td>
<td><b>Batch extraction</b><br>One dialog for the whole queue, with progress per archive, current file, failures and Keep screen on.</td>
</tr>
<tr>
<td width="64" align="center"><img src=".github/assets/ic-select.svg" width="40" alt=""></td>
<td><b>Archive testing and clear selection</b><br>Check archives for errors without extracting. Selected rows are easy to spot.</td>
</tr>
<tr>
<td width="64" align="center"><img src=".github/assets/ic-storage.svg" width="40" alt=""></td>
<td><b>Storage chips</b><br>Switch between internal storage, SD card and other removable volumes.</td>
</tr>
<tr>
<td width="64" align="center"><img src=".github/assets/ic-sort.svg" width="40" alt=""></td>
<td><b>Sort and filter</b><br>By name, size, date or extension, globally or per folder. Optionally show only archives and folders.</td>
</tr>
<tr>
<td width="64" align="center"><img src=".github/assets/ic-thumbs.svg" width="40" alt=""></td>
<td><b>Real previews</b><br>APK icons, PDF first page, video frames and audio cover art, plus compact folder and archive icons.</td>
</tr>
<tr>
<td width="64" align="center"><img src=".github/assets/ic-palette.svg" width="40" alt=""></td>
<td><b>Theming</b><br>System wallpaper colors or 15 accents, with optional accent-tinted background.</td>
</tr>
<tr>
<td width="64" align="center"><img src=".github/assets/ic-size.svg" width="40" alt=""></td>
<td><b>Your size</b><br>UI scale from 75% to 150% and six row sizes.</td>
</tr>
</table>

## Formats

| | |
|---|---|
| **Extract** | ZIP (incl. split), RAR/RAR5 (incl. multi-volume), 7z, TAR, GZ, BZ2, XZ, ZST, ISO, CAB, DEB, RPM, DMG, WIM, CHM, LZ4, Brotli, Lzip, JAR and more |
| **Create** | ZIP, 7z, TAR (several compression types), password protection for ZIP and 7z, split ZIP |

## Install

1. Download the APK from [Releases](https://github.com/BlazeFTL/ZipXtract-Enhanced/releases/latest). If there are several, use `arm64-v8a` for most phones, `armeabi-v7a` for 32-bit devices, or `universal` if unsure.
2. Install it and allow file access.

It installs **alongside** the original ZipXtract and has no internet permission.

> [!IMPORTANT]
> The signing key is stored in this public repository, so a matching signature does not prove who built an APK. Install only APKs from this repository’s Releases.

## Build it yourself

Fork, open **Actions → Build Patched APK → Run workflow**, then pick:

| Option | Effect |
|---|---|
| Publish GitHub release | Creates a release with an auto-generated changelog |
| Bump version | `1.0.0 → … → 1.0.9 → 1.1.0` |
| Optimize size | R8, resource shrinking, PNG optimization, native symbol stripping |
| Separate APKs | `arm64-v8a`, `armeabi-v7a` and `universal` |

The APK is uploaded directly, not zipped. No secrets are needed, and every build uses the same signing key.

## How this fork stays up to date

All app changes live in [`patches/`](patches) as Python scripts and are applied at build time, so upstream code stays untouched.

**Sync Upstream** runs every Monday (or manually). It takes the latest upstream code, keeps this fork’s README, patches and workflows, and stops if a patch no longer applies.

> [!TIP]
> On a new fork, enable workflows once in the **Actions** tab. Edit app code only through `patches/`.

## Credits

Built on [ZipXtract](https://github.com/WirelessAlien/ZipXtract) by [WirelessAlien](https://github.com/WirelessAlien). Please consider [supporting the original author](https://ko-fi.com/I2I01JN1GG).

Licensed under [GPL-3.0](License).
