import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p02-storage"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

# ---------- StorageHelper: list every detected volume ----------
d = Doc(JAVA + "/helper/StorageHelper.kt")
d.imports(["import com.wirelessalien.zipxtract.R"])
d.sub(
    "object StorageHelper {\n",
    '''object StorageHelper {

    data class StorageEntry(val path: String, val isPrimary: Boolean, val description: String?)

    fun getStorageEntries(context: Context): List<StorageEntry> {
        val result = ArrayList<StorageEntry>()
        val primaryPath = Environment.getExternalStorageDirectory().absolutePath
        result.add(StorageEntry(primaryPath, true, null))
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.R) {
                val sm = context.getSystemService(Context.STORAGE_SERVICE) as StorageManager
                for (v in sm.storageVolumes) {
                    if (v.isPrimary || !v.isRemovable) continue
                    val dir = v.directory ?: continue
                    val state = v.state
                    if (state != Environment.MEDIA_MOUNTED && state != Environment.MEDIA_MOUNTED_READ_ONLY) continue
                    if (result.none { it.path == dir.absolutePath }) {
                        result.add(StorageEntry(dir.absolutePath, false, v.getDescription(context)))
                    }
                }
            }
        } catch (_: Exception) {
        }
        if (result.size == 1) {
            try {
                for (dir in context.getExternalFilesDirs(null)) {
                    if (dir == null) continue
                    val path = dir.absolutePath
                    if (path.startsWith(primaryPath)) continue
                    val match = Regex("^/storage/[^/]+").find(path) ?: continue
                    if (result.none { it.path == match.value }) {
                        result.add(StorageEntry(match.value, false, null))
                    }
                }
            } catch (_: Exception) {
            }
        }
        return result
    }

    fun rootFor(entries: List<StorageEntry>, path: String): StorageEntry? {
        return entries
            .filter { path == it.path || path.startsWith(it.path + "/") }
            .maxByOrNull { it.path.length }
    }

    fun labelFor(context: Context, entry: StorageEntry, removableIndex: Int): String {
        if (entry.isPrimary) return context.getString(R.string.internal_storage)
        if (removableIndex <= 0) return context.getString(R.string.sd_card)
        return entry.description ?: context.getString(R.string.sd_card)
    }
''',
)
d.save()

# ---------- layout: extra storage buttons sit to the right of the path, in the same scroller ----------
d = Doc(RES + "/layout/fragment_main.xml")
d.sub(
    '                    app:singleLine="true"/>\n            </LinearLayout>\n        </HorizontalScrollView>',
    '''                    app:singleLine="true"/>

                <com.google.android.material.chip.ChipGroup
                    android:id="@+id/otherStorageGroup"
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginStart="16dp"
                    android:layout_marginEnd="8dp"
                    android:orientation="horizontal"
                    android:visibility="gone"
                    app:chipSpacingHorizontal="4dp"
                    app:singleLine="true" />
            </LinearLayout>
        </HorizontalScrollView>''',
    label="storage group layout",
)
d.save()

NEW_PATH_CHIP = '''    private fun updateCurrentPathChip() {
        val ctx = requireContext()
        val basePath = Environment.getExternalStorageDirectory().absolutePath
        val curPath = currentPath ?: basePath
        val entries = StorageHelper.getStorageEntries(ctx)
        val removable = entries.filter { !it.isPrimary }
        val root = StorageHelper.rootFor(entries, curPath)
        val rootPath = root?.path ?: ""

        binding.internalStorageChip.text = if (root != null) {
            StorageHelper.labelFor(ctx, root, removable.indexOf(root))
        } else {
            getString(R.string.internal_storage)
        }
        binding.internalStorageChip.isChipIconVisible = true

        binding.chipGroupPath.removeAllViews()

        val relParts = if (curPath.length > rootPath.length) {
            curPath.substring(rootPath.length).split("/").filter { it.isNotEmpty() }
        } else {
            emptyList()
        }

        var pathAccumulator = rootPath
        for (part in relParts) {
            pathAccumulator = "$pathAccumulator/$part"

            binding.chipGroupPath.addView(PathUtils.createBreadcrumbSeparator(requireContext()))

            val chip = LayoutInflater.from(requireContext()).inflate(R.layout.custom_chip, binding.chipGroupPath, false) as Chip
            chip.text = part

            val finalPathForChip = pathAccumulator

            chip.setOnClickListener {
                navigateToPath(finalPathForChip)
            }
            binding.chipGroupPath.addView(chip)
        }

        updateStorageChips(entries, root)

        // keep the end of the path in view; the storage buttons sit just past it and stay reachable by scrolling
        binding.horizontalScrollView.post {
            val scroller = binding.horizontalScrollView
            val target = binding.chipGroupPath.right - scroller.width + scroller.paddingRight
            scroller.scrollTo(if (target > 0) target else 0, 0)
        }
    }

    private fun updateStorageChips(entries: List<StorageHelper.StorageEntry>, root: StorageHelper.StorageEntry?) {
        val group = binding.otherStorageGroup
        group.removeAllViews()
        val ctx = requireContext()
        val removable = entries.filter { !it.isPrimary }
        var count = 0
        for (entry in entries) {
            if (entry.path == root?.path) continue
            val chip = LayoutInflater.from(ctx).inflate(R.layout.custom_chip, group, false) as Chip
            chip.text = StorageHelper.labelFor(ctx, entry, removable.indexOf(entry))
            chip.chipIcon = ContextCompat.getDrawable(ctx, if (entry.isPrimary) R.drawable.ic_mobile else R.drawable.ic_sd_card)
            chip.isChipIconVisible = true
            chip.chipBackgroundColor = android.content.res.ColorStateList.valueOf(
                MaterialColors.getColor(ctx, com.google.android.material.R.attr.colorSecondaryContainer, 0)
            )
            chip.chipStrokeWidth = 0f
            chip.setTextColor(MaterialColors.getColor(ctx, com.google.android.material.R.attr.colorOnSecondaryContainer, 0))
            chip.setOnClickListener {
                parentFragmentManager.popBackStackImmediate(null, FragmentManager.POP_BACK_STACK_INCLUSIVE)
                navigateToPath(entry.path)
            }
            group.addView(chip)
            count++
        }
        group.visibility = if (count > 0) View.VISIBLE else View.GONE
    }

'''

NEW_SHEET = '''    private fun showStorageSelectionBottomSheet() {
        val binding = BottomSheetStorageSelectionBinding.inflate(layoutInflater)
        val bottomSheetDialog = BottomSheetDialog(requireContext())
        bottomSheetDialog.window?.let { window ->
            WindowCompat.setDecorFitsSystemWindows(window, false)
            window.statusBarColor = android.graphics.Color.TRANSPARENT
            window.navigationBarColor = android.graphics.Color.TRANSPARENT
        }
        bottomSheetDialog.setContentView(binding.root)

        val ctx = requireContext()
        val entries = StorageHelper.getStorageEntries(ctx)
        val internalPath = entries.firstOrNull { it.isPrimary }?.path ?: Environment.getExternalStorageDirectory().absolutePath
        val removable = entries.filter { !it.isPrimary }
        val activeRoot = StorageHelper.rootFor(entries, currentPath ?: internalPath)

        fun openStorage(path: String) {
            parentFragmentManager.popBackStackImmediate(null, FragmentManager.POP_BACK_STACK_INCLUSIVE)
            navigateToPath(path)
            bottomSheetDialog.dismiss()
        }

        configureStorageItem(
            binding.internalStorageItem,
            internalPath,
            getString(R.string.internal_storage),
            R.drawable.ic_mobile,
            activeRoot == null || activeRoot.path == internalPath
        ) {
            openStorage(internalPath)
        }

        if (removable.isNotEmpty()) {
            binding.sdCardItem.root.visibility = View.VISIBLE
            val first = removable[0]
            configureStorageItem(
                binding.sdCardItem,
                first.path,
                StorageHelper.labelFor(ctx, first, 0),
                R.drawable.ic_sd_card,
                activeRoot?.path == first.path
            ) {
                openStorage(first.path)
            }
            for (i in 1 until removable.size) {
                val extra = removable[i]
                val itemBinding = ItemStorageSelectionBinding.inflate(layoutInflater, binding.root, false)
                binding.root.addView(itemBinding.root)
                configureStorageItem(
                    itemBinding,
                    extra.path,
                    StorageHelper.labelFor(ctx, extra, i),
                    R.drawable.ic_sd_card,
                    activeRoot?.path == extra.path
                ) {
                    openStorage(extra.path)
                }
            }
        } else {
            binding.sdCardItem.root.visibility = View.GONE
        }

        bottomSheetDialog.show()
    }

'''

for d in each_fragment():
    # single tap -> storage sheet, long press -> jump to current storage root
    d.sub(
        "        binding.internalStorageChip.setOnLongClickListener {\n            showStorageSelectionBottomSheet()\n            true\n        }\n",
        "        binding.internalStorageChip.setOnClickListener {\n            showStorageSelectionBottomSheet()\n        }\n",
        label="chip long click",
    )
    d.sub(
        "        binding.internalStorageChip.setOnClickListener {\n            val sdCardPath = StorageHelper.getSdCardPath(requireContext())",
        "        binding.internalStorageChip.setOnLongClickListener {\n            val sdCardPath = StorageHelper.getSdCardPath(requireContext())",
        label="chip click",
    )
    d.sub(
        "                    .replace(R.id.container, fragment)\n                    .commit()\n            }\n        }\n\n        updateStorageInfo(",
        "                    .replace(R.id.container, fragment)\n                    .commit()\n            }\n            true\n        }\n\n        updateStorageInfo(",
        label="chip click tail",
    )
    d.sub_re(
        r"    private fun updateCurrentPathChip\(\) \{.*?(?=    private fun showStorageSelectionBottomSheet\(\) \{)",
        NEW_PATH_CHIP,
        label="updateCurrentPathChip",
    )
    d.sub_re(
        r"    private fun showStorageSelectionBottomSheet\(\) \{.*?(?=    private fun configureStorageItem\()",
        NEW_SHEET,
        label="showStorageSelectionBottomSheet",
    )
    d.save()

mark(TAG)
print("ok " + TAG)
