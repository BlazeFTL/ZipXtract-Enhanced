import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p03-sort-filter"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

add_strings([
    ("sort_this_folder_only", "Only for this folder"),
    ("filter_extractable_only", "Hide files that can&#8217;t be extracted"),
    ("filter_title", "Filter files"),
    ("filter_description", "Show only archives and folders. Files that can&#8217;t be extracted, such as photos, videos, documents and APKs, are hidden from the list. Nothing is deleted. Turn this off to see every file again."),
    ("filter_switch_label", "Show only archives and folders"),
    ("sort_order", "Order"),
    ("sort_ascending", "Ascending"),
    ("sort_descending", "Descending"),
])

write_new(RES + "/menu/menu_main.xml", '''<?xml version="1.0" encoding="utf-8"?>
<menu xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto">

    <item
        android:id="@+id/menu_filter_archives"
        android:icon="@drawable/ic_filter_list"
        android:title="@string/filter_extractable_only"
        android:orderInCategory="0"
        app:showAsAction="always" />

    <item
        android:id="@+id/menu_search"
        android:icon="@drawable/ic_search"
        android:title="@string/search"
        android:orderInCategory="1"
        app:showAsAction="always" />

    <item
        android:id="@+id/menu_sort"
        android:title="@string/sort_by"
        app:showAsAction="never" />

    <item
        android:id="@+id/menu_settings"
        android:icon="@drawable/ic_settings"
        android:title="@string/action_settings"
        app:showAsAction="never" />
</menu>
''')

write_new(RES + "/drawable/ic_filter_list.xml", '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24"
    android:tint="?attr/colorControlNormal">
  <path
      android:fillColor="#FF000000"
      android:pathData="M10,18h4v-2h-4v2zM3,6v2h18L21,6L3,6zM6,13h12v-2L6,11v2z"/>
</vector>
''')
write_new(RES + "/drawable/ic_filter_alt.xml", '''<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24"
    android:tint="?attr/colorPrimary">
  <path
      android:fillColor="#FF000000"
      android:pathData="M4.25,5.61C6.27,8.2 10,13 10,13v6c0,0.55 0.45,1 1,1h2c0.55,0 1,-0.45 1,-1v-6c0,0 3.72,-4.8 5.74,-7.39C20.25,4.95 19.78,4 18.95,4H5.04C4.21,4 3.74,4.95 4.25,5.61z"/>
</vector>
''')

write_new(RES + "/layout/dialog_sort.xml", '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:paddingStart="24dp"
    android:paddingTop="8dp"
    android:paddingEnd="24dp"
    android:paddingBottom="4dp">

    <RadioGroup
        android:id="@+id/sortGroup"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical">

        <com.google.android.material.radiobutton.MaterialRadioButton
            android:id="@+id/sortName"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:minHeight="48dp"
            android:text="@string/name" />

        <com.google.android.material.radiobutton.MaterialRadioButton
            android:id="@+id/sortSize"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:minHeight="48dp"
            android:text="@string/size" />

        <com.google.android.material.radiobutton.MaterialRadioButton
            android:id="@+id/sortModified"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:minHeight="48dp"
            android:text="@string/time_of_creation" />

        <com.google.android.material.radiobutton.MaterialRadioButton
            android:id="@+id/sortExtension"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:minHeight="48dp"
            android:text="@string/extension" />
    </RadioGroup>

    <com.google.android.material.button.MaterialButtonToggleGroup
        android:id="@+id/orderGroup"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="12dp"
        app:selectionRequired="true"
        app:singleSelection="true">

        <com.google.android.material.button.MaterialButton
            android:id="@+id/orderAscending"
            style="@style/Widget.Material3.Button.OutlinedButton"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:maxLines="1"
            android:text="@string/sort_ascending" />

        <com.google.android.material.button.MaterialButton
            android:id="@+id/orderDescending"
            style="@style/Widget.Material3.Button.OutlinedButton"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:maxLines="1"
            android:text="@string/sort_descending" />
    </com.google.android.material.button.MaterialButtonToggleGroup>

    <com.google.android.material.checkbox.MaterialCheckBox
        android:id="@+id/sortFolderOnly"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="8dp"
        android:text="@string/sort_this_folder_only" />
</LinearLayout>
''')

write_new(RES + "/layout/dialog_filter.xml", '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:paddingStart="24dp"
    android:paddingTop="8dp"
    android:paddingEnd="24dp"
    android:paddingBottom="4dp">

    <TextView
        android:id="@+id/filterDescription"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:text="@string/filter_description"
        android:textAppearance="?attr/textAppearanceBodyMedium"
        android:textColor="?attr/colorOnSurfaceVariant" />

    <com.google.android.material.materialswitch.MaterialSwitch
        android:id="@+id/filterSwitch"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="16dp"
        android:minHeight="48dp"
        android:text="@string/filter_switch_label" />
</LinearLayout>
''')

# ---------------- MainActivity: menu provider ----------------
d = Doc(JAVA + "/activity/MainActivity.kt")
NEW_PROVIDER = '''            override fun onPrepareMenu(menu: Menu) {
                val sp = PreferenceManager.getDefaultSharedPreferences(this@MainActivity)
                val hideNonExtractable = sp.getBoolean("hide_non_extractable", false)
                menu.findItem(R.id.menu_filter_archives)?.setIcon(
                    if (hideNonExtractable) R.drawable.ic_filter_alt else R.drawable.ic_filter_list
                )
            }

            override fun onMenuItemSelected(menuItem: MenuItem): Boolean {
                when (menuItem.itemId) {
                    R.id.menu_search -> {
                        binding.searchView.show()
                        return true
                    }
                    R.id.menu_settings -> {
                        startActivity(Intent(this@MainActivity, SettingsActivity::class.java))
                        return true
                    }
                    R.id.menu_filter_archives -> {
                        showFilterDialog()
                        return true
                    }
                    R.id.menu_sort -> {
                        showSortDialog()
                        return true
                    }
                }
                return false
            }
        }, this, Lifecycle.State.RESUMED)
'''

ACTIVITY_FUNS = '''    private fun refreshFileList() {
        val fragment = supportFragmentManager.findFragmentById(R.id.container)
        if (fragment is MainFragment) {
            fragment.updateAdapterWithFullList()
        } else if (fragment is ArchiveFragment) {
            fragment.updateAdapterWithFullList()
        }
        invalidateMenu()
    }

    private fun showSortDialog() {
        val sp = PreferenceManager.getDefaultSharedPreferences(this)
        val folder = (supportFragmentManager.findFragmentById(R.id.container) as? MainFragment)?.getCurrentDirPath()
        val folderOnlySaved = folder != null && sp.getBoolean("sortFolderOnly:$folder", false)
        val currentBy = (if (folderOnlySaved) sp.getString("sortFolderBy:$folder", null) else null)
            ?: sp.getString("sortBy", "SORT_BY_NAME") ?: "SORT_BY_NAME"
        val currentAsc = if (folderOnlySaved) {
            sp.getBoolean("sortFolderAsc:$folder", true)
        } else {
            sp.getBoolean("sortAscending", true)
        }

        val dialogBinding = DialogSortBinding.inflate(layoutInflater)
        dialogBinding.sortGroup.check(
            when (currentBy) {
                "SORT_BY_SIZE" -> R.id.sortSize
                "SORT_BY_MODIFIED" -> R.id.sortModified
                "SORT_BY_EXTENSION" -> R.id.sortExtension
                else -> R.id.sortName
            }
        )
        dialogBinding.orderGroup.check(if (currentAsc) R.id.orderAscending else R.id.orderDescending)
        dialogBinding.sortFolderOnly.isChecked = folderOnlySaved
        dialogBinding.sortFolderOnly.isEnabled = folder != null

        MaterialAlertDialogBuilder(this, R.style.MaterialDialog)
            .setTitle(R.string.sort_by)
            .setView(dialogBinding.root)
            .setNegativeButton(R.string.cancel, null)
            .setPositiveButton(R.string.ok) { _, _ ->
                val newBy = when (dialogBinding.sortGroup.checkedRadioButtonId) {
                    R.id.sortSize -> "SORT_BY_SIZE"
                    R.id.sortModified -> "SORT_BY_MODIFIED"
                    R.id.sortExtension -> "SORT_BY_EXTENSION"
                    else -> "SORT_BY_NAME"
                }
                val newAsc = dialogBinding.orderGroup.checkedButtonId != R.id.orderDescending
                val folderOnly = folder != null && dialogBinding.sortFolderOnly.isChecked
                sp.edit {
                    if (folderOnly) {
                        putBoolean("sortFolderOnly:$folder", true)
                        putString("sortFolderBy:$folder", newBy)
                        putBoolean("sortFolderAsc:$folder", newAsc)
                    } else {
                        if (folder != null) {
                            remove("sortFolderOnly:$folder")
                            remove("sortFolderBy:$folder")
                            remove("sortFolderAsc:$folder")
                        }
                        putString("sortBy", newBy)
                        putBoolean("sortAscending", newAsc)
                    }
                }
                refreshFileList()
            }
            .show()
    }

    private fun showFilterDialog() {
        val sp = PreferenceManager.getDefaultSharedPreferences(this)
        val dialogBinding = DialogFilterBinding.inflate(layoutInflater)
        dialogBinding.filterSwitch.isChecked = sp.getBoolean("hide_non_extractable", false)

        MaterialAlertDialogBuilder(this, R.style.MaterialDialog)
            .setTitle(R.string.filter_title)
            .setView(dialogBinding.root)
            .setNegativeButton(R.string.cancel, null)
            .setPositiveButton(R.string.ok) { _, _ ->
                sp.edit { putBoolean("hide_non_extractable", dialogBinding.filterSwitch.isChecked) }
                refreshFileList()
            }
            .show()
    }

'''
d.sub_re(
    r"            override fun onPrepareMenu\(menu: Menu\) \{.*?        \}, this, Lifecycle\.State\.RESUMED\)\n",
    NEW_PROVIDER,
    label="menu provider",
)
d.imports([
    "import com.wirelessalien.zipxtract.databinding.DialogSortBinding",
    "import com.wirelessalien.zipxtract.databinding.DialogFilterBinding",
])
d.before("    private fun setupSearchView() {\n", ACTIVITY_FUNS, label="activity sort/filter funs")
d.save()

# ---------------- MainFragment ----------------
LOAD_FN = '''    fun getCurrentDirPath(): String {
        return currentPath ?: Environment.getExternalStorageDirectory().absolutePath
    }

    private fun loadSortPrefs() {
        val key = getCurrentDirPath()
        val folderOnly = sharedPreferences.getBoolean("sortFolderOnly:$key", false)
        val globalBy = sharedPreferences.getString("sortBy", SortBy.SORT_BY_NAME.name) ?: SortBy.SORT_BY_NAME.name
        val byName = (if (folderOnly) sharedPreferences.getString("sortFolderBy:$key", null) else null) ?: globalBy
        sortBy = try {
            SortBy.valueOf(byName)
        } catch (_: Exception) {
            SortBy.SORT_BY_NAME
        }
        sortAscending = if (folderOnly) {
            sharedPreferences.getBoolean("sortFolderAsc:$key", true)
        } else {
            sharedPreferences.getBoolean("sortAscending", true)
        }
        hideNonExtractable = sharedPreferences.getBoolean("hide_non_extractable", false)
    }

'''

for d in each_fragment():
    d.sub(
        '        sortBy = SortBy.valueOf(sharedPreferences.getString("sortBy", SortBy.SORT_BY_NAME.name) ?: SortBy.SORT_BY_NAME.name)\n        sortAscending = sharedPreferences.getBoolean("sortAscending", true)\n',
        "        loadSortPrefs()\n",
        count=2,
        label="sort prefs load",
    )
    d.sub(
        "    private var sortAscending: Boolean = true\n",
        "    private var sortAscending: Boolean = true\n    private var hideNonExtractable: Boolean = false\n",
    )
    d.before("    private fun handleOpenWithIntent() {\n", LOAD_FN)
    # hide files that can't be extracted
    d.sub(
        "        if (files.isEmpty() && directories.isEmpty()) {\n            withContext(Dispatchers.Main) {\n                binding.emptyFolderLayout.visibility = View.VISIBLE",
        "        if (hideNonExtractable) {\n            files.removeAll { MimeTypeHelper.isNonArchive(it.file) }\n        }\n\n        if (files.isEmpty() && directories.isEmpty()) {\n            withContext(Dispatchers.Main) {\n                binding.emptyFolderLayout.visibility = View.VISIBLE",
        label="getFiles filter",
    )
    d.sub(
        "            snapshotFiles.sortWith(finalComparator)\n",
        "            if (hideNonExtractable) {\n                snapshotFiles.removeAll { !it.isDirectory && MimeTypeHelper.isNonArchive(it.file) }\n            }\n            snapshotFiles.sortWith(finalComparator)\n",
        label="events filter",
    )
    d.sub(
        "adapter.updateFilesAndFilter(ArrayList(files), currentQuery)",
        "adapter.updateFilesAndFilter(ArrayList(files.filter { !hideNonExtractable || it.isDirectory || !MimeTypeHelper.isNonArchive(it.file) }), currentQuery)",
        label="search filter",
    )
    d.save()

mark(TAG)
print("ok " + TAG)
