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
        android:title="@string/sort_by">
        <menu>
            <group
                android:id="@+id/group_sort_by"
                android:checkableBehavior="single">
                <item
                    android:id="@+id/menu_sort_by_name"
                    android:title="@string/name" />
                <item
                    android:id="@+id/menu_sort_by_size"
                    android:title="@string/size" />
                <item
                    android:id="@+id/menu_sort_by_time_of_creation"
                    android:title="@string/time_of_creation" />
                <item
                    android:id="@+id/menu_sort_by_extension"
                    android:title="@string/extension" />
            </group>
            <group android:id="@+id/group_sort_folder">
                <item
                    android:id="@+id/menu_sort_this_folder_only"
                    android:checkable="true"
                    android:title="@string/sort_this_folder_only" />
            </group>
        </menu>
    </item>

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

# ---------------- MainActivity: menu provider ----------------
d = Doc(JAVA + "/activity/MainActivity.kt")
NEW_PROVIDER = '''            override fun onPrepareMenu(menu: Menu) {
                val sp = PreferenceManager.getDefaultSharedPreferences(this@MainActivity)
                val folder = (supportFragmentManager.findFragmentById(R.id.container) as? MainFragment)?.getCurrentDirPath()
                val folderOnly = folder != null && sp.getBoolean("sortFolderOnly:$folder", false)
                val sortBy = (if (folderOnly) sp.getString("sortFolderBy:$folder", null) else null)
                    ?: sp.getString("sortBy", "SORT_BY_NAME")
                val ascending = if (folderOnly) sp.getBoolean("sortFolderAsc:$folder", true) else sp.getBoolean("sortAscending", true)
                val arrow = if (ascending) " \\u2191" else " \\u2193"

                val sortItems = listOf(
                    Triple(R.id.menu_sort_by_name, "SORT_BY_NAME", R.string.name),
                    Triple(R.id.menu_sort_by_size, "SORT_BY_SIZE", R.string.size),
                    Triple(R.id.menu_sort_by_time_of_creation, "SORT_BY_MODIFIED", R.string.time_of_creation),
                    Triple(R.id.menu_sort_by_extension, "SORT_BY_EXTENSION", R.string.extension)
                )
                for ((id, key, titleRes) in sortItems) {
                    val item = menu.findItem(id) ?: continue
                    val selected = key == sortBy
                    item.isChecked = selected
                    item.title = getString(titleRes) + (if (selected) arrow else "")
                }

                menu.findItem(R.id.menu_sort_this_folder_only)?.let {
                    it.isChecked = folderOnly
                    it.isEnabled = folder != null
                }

                val hideNonExtractable = sp.getBoolean("hide_non_extractable", false)
                menu.findItem(R.id.menu_filter_archives)?.setIcon(
                    if (hideNonExtractable) R.drawable.ic_filter_alt else R.drawable.ic_filter_list
                )
            }

            override fun onMenuItemSelected(menuItem: MenuItem): Boolean {
                val id = menuItem.itemId
                if (id == R.id.menu_search) {
                    binding.searchView.show()
                    return true
                }
                if (id == R.id.menu_settings) {
                    startActivity(Intent(this@MainActivity, SettingsActivity::class.java))
                    return true
                }

                val sp = PreferenceManager.getDefaultSharedPreferences(this@MainActivity)
                val fragment = supportFragmentManager.findFragmentById(R.id.container)
                val mainFragment = fragment as? MainFragment
                val folder = mainFragment?.getCurrentDirPath()

                fun refreshList() {
                    if (fragment is MainFragment) {
                        fragment.updateAdapterWithFullList()
                    } else if (fragment is ArchiveFragment) {
                        fragment.updateAdapterWithFullList()
                    }
                    invalidateMenu()
                }

                if (id == R.id.menu_filter_archives) {
                    val enable = !sp.getBoolean("hide_non_extractable", false)
                    sp.edit { putBoolean("hide_non_extractable", enable) }
                    refreshList()
                    return true
                }

                if (id == R.id.menu_sort_this_folder_only) {
                    if (folder == null) return true
                    val enable = !sp.getBoolean("sortFolderOnly:$folder", false)
                    sp.edit {
                        if (enable) {
                            putBoolean("sortFolderOnly:$folder", true)
                            putString("sortFolderBy:$folder", sp.getString("sortBy", "SORT_BY_NAME"))
                            putBoolean("sortFolderAsc:$folder", sp.getBoolean("sortAscending", true))
                        } else {
                            remove("sortFolderOnly:$folder")
                            remove("sortFolderBy:$folder")
                            remove("sortFolderAsc:$folder")
                        }
                    }
                    refreshList()
                    return true
                }

                val newBy = when (id) {
                    R.id.menu_sort_by_name -> "SORT_BY_NAME"
                    R.id.menu_sort_by_size -> "SORT_BY_SIZE"
                    R.id.menu_sort_by_time_of_creation -> "SORT_BY_MODIFIED"
                    R.id.menu_sort_by_extension -> "SORT_BY_EXTENSION"
                    else -> return false
                }
                val folderOnly = folder != null && sp.getBoolean("sortFolderOnly:$folder", false)
                val currentBy = (if (folderOnly) sp.getString("sortFolderBy:$folder", null) else null)
                    ?: sp.getString("sortBy", "SORT_BY_NAME")
                val currentAsc = if (folderOnly) sp.getBoolean("sortFolderAsc:$folder", true) else sp.getBoolean("sortAscending", true)
                // tapping the active sort flips its direction
                val newAsc = if (newBy == currentBy) !currentAsc else currentAsc
                sp.edit {
                    if (folderOnly) {
                        putString("sortFolderBy:$folder", newBy)
                        putBoolean("sortFolderAsc:$folder", newAsc)
                    } else {
                        putString("sortBy", newBy)
                        putBoolean("sortAscending", newAsc)
                    }
                }
                refreshList()
                return true
            }
        }, this, Lifecycle.State.RESUMED)
'''
d.sub_re(
    r"            override fun onPrepareMenu\(menu: Menu\) \{.*?        \}, this, Lifecycle\.State\.RESUMED\)\n",
    NEW_PROVIDER,
    label="menu provider",
)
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
