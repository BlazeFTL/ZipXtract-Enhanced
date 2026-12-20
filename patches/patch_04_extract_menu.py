import os
import re
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p04-extract-menu"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

add_strings([
    ("extract_here", "Extract here"),
    ("extract_to_archive_folder", "Extract to ./&lt;Archive name&gt;/"),
    ("extract_custom", "Extract&#8230;"),
    ("test_archive", "Test"),
    ("compress_ellipsis", "Compress&#8230;"),
    ("view_archive", "View"),
    ("test_all_ok", "No errors found"),
    ("test_failed_short", "Errors found"),
    ("test_needs_password", "Password required"),
    ("test_unsupported", "Not supported for multi-volume archives"),
    ("testing_archive", "Testing %1$s&#8230;"),
    ("extract_here_done", "Extracted %1$d archive(s)"),
])

# ---------------- archive tester ----------------
write_new(JAVA + "/helper/ArchiveTestHelper.kt", '''package com.wirelessalien.zipxtract.helper

import net.sf.sevenzipjbinding.ExtractAskMode
import net.sf.sevenzipjbinding.ExtractOperationResult
import net.sf.sevenzipjbinding.IArchiveExtractCallback
import net.sf.sevenzipjbinding.IArchiveOpenCallback
import net.sf.sevenzipjbinding.ICryptoGetTextPassword
import net.sf.sevenzipjbinding.IInArchive
import net.sf.sevenzipjbinding.ISequentialOutStream
import net.sf.sevenzipjbinding.PropID
import net.sf.sevenzipjbinding.SevenZip
import net.sf.sevenzipjbinding.impl.RandomAccessFileInStream
import java.io.File
import java.io.RandomAccessFile

object ArchiveTestHelper {

    enum class Status { OK, FAILED, NEEDS_PASSWORD, UNSUPPORTED }

    data class Result(val status: Status, val items: Int = 0, val detail: String? = null)

    private val multipartPatterns = listOf(
        Regex(".*\\\\.z\\\\d{2}$"),
        Regex(".*\\\\.zip\\\\.\\\\d{3}$"),
        Regex(".*\\\\.7z\\\\.\\\\d{3}$"),
        Regex(".*\\\\.part\\\\d+\\\\.rar$"),
        Regex(".*\\\\.r\\\\d{2}$")
    )

    fun test(file: File, password: String?): Result {
        val name = file.name.lowercase()
        if (multipartPatterns.any { it.matches(name) }) return Result(Status.UNSUPPORTED)

        var raf: RandomAccessFile? = null
        var archive: IInArchive? = null
        try {
            raf = RandomAccessFile(file, "r")
            val opened: IInArchive = try {
                SevenZip.openInArchive(null, RandomAccessFileInStream(raf), OpenCallback(password))
            } catch (e: Exception) {
                return if (password == null && EncryptionCheckHelper.isEncrypted(file)) {
                    Result(Status.NEEDS_PASSWORD)
                } else {
                    Result(Status.FAILED, detail = e.message)
                }
            }
            archive = opened

            val count = opened.numberOfItems
            var encrypted = false
            for (i in 0 until count) {
                if ((opened.getProperty(i, PropID.ENCRYPTED) as? Boolean) == true) {
                    encrypted = true
                    break
                }
            }
            if (encrypted && password == null) return Result(Status.NEEDS_PASSWORD)

            val callback = TestCallback(password)
            opened.extract(null, true, callback)

            return when {
                callback.wrongPassword -> Result(Status.NEEDS_PASSWORD, count, callback.firstError)
                callback.failedCount > 0 -> Result(Status.FAILED, count, callback.firstError)
                else -> Result(Status.OK, count)
            }
        } catch (e: Exception) {
            return Result(Status.FAILED, detail = e.message)
        } finally {
            try {
                archive?.close()
            } catch (_: Exception) {
            }
            try {
                raf?.close()
            } catch (_: Exception) {
            }
        }
    }

    private class OpenCallback(private val password: String?) : IArchiveOpenCallback, ICryptoGetTextPassword {
        override fun setCompleted(p0: Long?, p1: Long?) {}
        override fun setTotal(p0: Long?, p1: Long?) {}
        override fun cryptoGetTextPassword(): String {
            return password ?: ""
        }
    }

    private class TestCallback(private val password: String?) : IArchiveExtractCallback, ICryptoGetTextPassword {
        var failedCount = 0
        var wrongPassword = false
        var firstError: String? = null

        override fun getStream(p0: Int, p1: ExtractAskMode?): ISequentialOutStream? {
            return if (p1 == ExtractAskMode.TEST || p1 == ExtractAskMode.EXTRACT) {
                ISequentialOutStream { data -> data.size }
            } else {
                null
            }
        }

        override fun prepareOperation(p0: ExtractAskMode?) {}

        override fun setOperationResult(p0: ExtractOperationResult?) {
            if (p0 != ExtractOperationResult.OK) {
                failedCount++
                if (p0 == ExtractOperationResult.WRONG_PASSWORD) wrongPassword = true
                if (firstError == null) firstError = p0?.toString()
            }
        }

        override fun setTotal(p0: Long) {}

        override fun setCompleted(p0: Long) {}

        override fun cryptoGetTextPassword(): String {
            return password ?: ""
        }
    }
}
''')

# ---------------- action mode menu ----------------
d = Doc(RES + "/menu/menu_action.xml")
d.before(
    '    <item\n        android:id="@+id/m_archive_zip"',
    '''    <item
        android:id="@+id/menu_action_extract_here"
        android:title="@string/extract_here"
        android:visible="false"
        app:showAsAction="never" />

    <item
        android:id="@+id/menu_action_extract_named"
        android:title="@string/extract_to_archive_folder"
        android:visible="false"
        app:showAsAction="never" />

    <item
        android:id="@+id/menu_action_extract_custom"
        android:title="@string/extract_custom"
        android:visible="false"
        app:showAsAction="never" />

    <item
        android:id="@+id/menu_action_test"
        android:title="@string/test_archive"
        android:visible="false"
        app:showAsAction="never" />

    <item
        android:id="@+id/menu_action_compress"
        android:title="@string/compress_ellipsis"
        android:visible="false"
        app:showAsAction="never" />

''',
    label="menu_action",
)
d.save()

# ---------------- FileAdapter: selection survives list refreshes ----------------
d = Doc(JAVA + "/adapter/FileAdapter.kt")
d.sub(
    "    private val selectedItems = SparseBooleanArray()\n",
    "    private val selectedItems = SparseBooleanArray()\n    private val selectedPaths = HashSet<String>()\n",
)
d.sub(
    "        } else {\n            if (selectedItems.get(position, false)) {\n                selectedItems.delete(position)\n            } else {\n                selectedItems.put(position, true)\n            }\n        }\n        notifyItemChanged(position)",
    "        } else {\n            if (selectedItems.get(position, false)) {\n                selectedItems.delete(position)\n                selectedPaths.remove(fileItem.file.absolutePath)\n            } else {\n                selectedItems.put(position, true)\n                selectedPaths.add(fileItem.file.absolutePath)\n            }\n        }\n        notifyItemChanged(position)",
    label="toggleSelection",
)
d.sub(
    "        val directory = filteredFiles[position].file\n\n        if (selectedItems.get(position, false)) {\n            selectedItems.delete(position)\n        } else {\n            selectedItems.put(position, true)\n        }\n",
    "        val directory = filteredFiles[position].file\n\n        if (selectedItems.get(position, false)) {\n            selectedItems.delete(position)\n            selectedPaths.remove(directory.absolutePath)\n        } else {\n            selectedItems.put(position, true)\n            selectedPaths.add(directory.absolutePath)\n        }\n",
    label="toggleDirectorySelection",
)
d.sub(
    "    fun clearSelection() {\n        selectedItems.clear()\n",
    "    fun clearSelection() {\n        selectedItems.clear()\n        selectedPaths.clear()\n",
    label="clearSelection",
)
d.sub(
    "    fun updateFilesAndFilter(",
    "    @SuppressLint(\"NotifyDataSetChanged\")\n    fun updateFilesAndFilter(",
)
d.sub(
    "        filteredFiles = newFilteredFiles\n\n        diffResult.dispatchUpdatesTo(this)\n",
    "        filteredFiles = newFilteredFiles\n\n        if (selectedPaths.isNotEmpty()) {\n            selectedItems.clear()\n            newFilteredFiles.forEachIndexed { index, item ->\n                if (selectedPaths.contains(item.file.absolutePath)) selectedItems.put(index, true)\n            }\n            notifyDataSetChanged()\n        } else {\n            diffResult.dispatchUpdatesTo(this)\n        }\n",
    label="updateFilesAndFilter",
)
d.save()

# ---------------- MainFragment ----------------
ZX_BLOCK = r'''    // ---------------- ZX: archive popup, batch extract, test ----------------

    private enum class ZxExtractMode { HERE, NAMED, CUSTOM }
    private enum class ZxOutcome { SUCCESS, FAILED, CANCELLED }
    private data class ZxResult(val outcome: ZxOutcome, val dir: String? = null)

    private var zxBatchActive = false
    private var zxSuppressSnackbar = false

    private fun zxIsArchiveFile(file: File): Boolean {
        return file.isFile && !MimeTypeHelper.isNonArchive(file)
    }

    private fun showArchivePopup(file: File) {
        val ctx = context ?: return
        var anchor: View = binding.recyclerView
        for (i in 0 until adapter.itemCount) {
            if (adapter.getItem(i)?.file == file) {
                binding.recyclerView.findViewHolderForAdapterPosition(i)?.itemView?.let { anchor = it }
                break
            }
        }
        val popup = PopupMenu(ctx, anchor)
        val previewable = file.extension.lowercase() in listOf("7z", "zip")
        if (previewable) popup.menu.add(0, 1, 0, R.string.view_archive)
        popup.menu.add(0, 2, 1, R.string.extract_here)
        popup.menu.add(0, 3, 2, R.string.extract_to_archive_folder)
        popup.menu.add(0, 4, 3, R.string.extract_custom)
        popup.menu.add(0, 5, 4, R.string.test_archive)
        popup.menu.add(0, 6, 5, R.string.compress_ellipsis)
        popup.setOnMenuItemClickListener { item ->
            when (item.itemId) {
                1 -> {
                    val fragment = SevenZipFragment.newInstance(file.absolutePath)
                    parentFragmentManager.beginTransaction()
                        .replace(R.id.container, fragment)
                        .addToBackStack(null)
                        .commit()
                }
                2 -> zxExtractArchives(listOf(file), ZxExtractMode.HERE, null)
                3 -> zxExtractArchives(listOf(file), ZxExtractMode.NAMED, null)
                4 -> {
                    if (file.extension.equals("tar", ignoreCase = true)) {
                        showCompressorArchiveDialog(file.absolutePath, file)
                    } else {
                        showBottomSheetOptions(file.absolutePath, file)
                    }
                }
                5 -> zxTestArchives(listOf(file))
                6 -> zxShowCompressChooser(listOf(file))
            }
            true
        }
        popup.show()
    }

    private fun zxPickPathAndExtract(files: List<File>) {
        if (files.isEmpty()) return
        val picker = PathPickerFragment.newInstance()
        picker.setPathPickerListener(object : PathPickerFragment.PathPickerListener {
            override fun onPathSelected(path: String) {
                zxExtractArchives(files, ZxExtractMode.CUSTOM, path)
            }
        })
        picker.show(parentFragmentManager, "pathPicker")
    }

    private fun zxShowCompressChooser(files: List<File>) {
        val labels = arrayOf(
            getString(R.string.create_zip),
            getString(R.string.compress_sevenz),
            getString(R.string.compress_tar)
        )
        val zipFactory: (String) -> Fragment = { id -> ZipOptionDialogFragment.newInstance(id) }
        val sevenFactory: (String) -> Fragment = { id -> SevenZOptionDialogFragment.newInstance(id) }
        val tarFactory: (String) -> Fragment = { id -> TarOptionsDialogFragment.newInstance(id) }
        MaterialAlertDialogBuilder(requireContext(), R.style.MaterialDialog)
            .setTitle(R.string.compress_ellipsis)
            .setItems(labels) { _, which ->
                val factory = when (which) {
                    0 -> zipFactory
                    1 -> sevenFactory
                    else -> tarFactory
                }
                if (getSelectedItemCount() > 0) {
                    launchArchiveWithSelectedFiles(factory)
                } else {
                    launchArchiveWithJob(files.map { it.absolutePath }, factory)
                }
            }
            .show()
    }

    private fun zxExtractArchives(files: List<File>, mode: ZxExtractMode, customDest: String?) {
        if (files.isEmpty() || zxBatchActive) return
        zxBatchActive = true
        zxSuppressSnackbar = mode == ZxExtractMode.HERE
        viewLifecycleOwner.lifecycleScope.launch {
            var done = 0
            try {
                for (file in files) {
                    if (!isAdded) break
                    if (!file.exists() || file.isDirectory) continue
                    val parent = file.parentFile ?: continue
                    val dest = if (mode == ZxExtractMode.CUSTOM && !customDest.isNullOrBlank()) customDest else parent.absolutePath
                    val result = zxExtractOne(file, dest)
                    if (result.outcome == ZxOutcome.CANCELLED) break
                    if (result.outcome == ZxOutcome.SUCCESS) {
                        val extractedDir = result.dir
                        if (mode == ZxExtractMode.HERE && extractedDir != null) {
                            withContext(Dispatchers.IO) { zxMergeIntoParent(File(extractedDir), parent) }
                        }
                        done++
                    }
                }
            } finally {
                zxBatchActive = false
                zxSuppressSnackbar = false
            }
            if (isAdded && mode == ZxExtractMode.HERE && done > 0) {
                Toast.makeText(requireContext(), getString(R.string.extract_here_done, done), Toast.LENGTH_SHORT).show()
            }
        }
    }

    private suspend fun zxExtractOne(file: File, destinationPath: String): ZxResult {
        OngoingTaskManager.currentTask.first { it == null || it.status != TaskStatus.RUNNING }

        val filePath = file.absolutePath
        val twoExt = file.name.split('.').takeLast(2).joinToString(".").lowercase()
        val csExts = listOf("tar.bz2", "tar.gz", "tar.lz4", "tar.lzma", "tar.sz", "tar.xz", "tar.zstd", "tar.zst")
        var route = 5
        var encrypted = false
        if (csExts.any { twoExt.endsWith(it) }) {
            route = 0
        } else if (file.extension.equals("tar", ignoreCase = true)) {
            route = 1
        } else {
            val info = withContext(Dispatchers.IO) {
                try {
                    val isMultiZip = MultipartArchiveHelper.isMultipartZip(file)
                    val isMulti7z = MultipartArchiveHelper.isMultipart7z(file)
                    val isMultiRar = MultipartArchiveHelper.isMultipartRar(file)
                    val kind = when {
                        isMultiZip -> 2
                        isMulti7z -> 3
                        isMultiRar || file.extension.equals("rar", ignoreCase = true) -> 4
                        else -> 5
                    }
                    Pair(kind, EncryptionCheckHelper.isEncrypted(file))
                } catch (e: Exception) {
                    Pair(5, false)
                }
            }
            route = info.first
            encrypted = info.second
        }

        var password: String? = null
        if (encrypted) {
            val (proceed, typed) = zxAskPassword(file.name)
            if (!proceed) return ZxResult(ZxOutcome.CANCELLED)
            password = typed
        }

        val waiter = viewLifecycleOwner.lifecycleScope.async(start = CoroutineStart.UNDISPATCHED) {
            EventBus.events.first {
                it is AppEvent.ExtractionComplete || it is AppEvent.ExtractionError ||
                    it is AppEvent.ExtractionCancelled || it is AppEvent.ExtractionLimitExceeded
            }
        }

        when (route) {
            0 -> startExtractionCsService(filePath, destinationPath)
            1 -> startExtractionService(filePath, null, destinationPath)
            2 -> startMultiZipExtractionService(filePath, password, destinationPath)
            3 -> startMulti7zExtractionService(filePath, password, destinationPath)
            4 -> startRarExtractionService(filePath, password, destinationPath)
            else -> startExtractionService(filePath, password, destinationPath)
        }

        val running = OngoingTaskManager.currentTask.value
        if (running == null || running.status != TaskStatus.RUNNING) {
            waiter.cancel()
            return ZxResult(ZxOutcome.FAILED)
        }

        val event = waiter.await()
        return when (event) {
            is AppEvent.ExtractionComplete -> ZxResult(ZxOutcome.SUCCESS, event.dirPath)
            is AppEvent.ExtractionCancelled -> ZxResult(ZxOutcome.CANCELLED)
            else -> ZxResult(ZxOutcome.FAILED)
        }
    }

    private suspend fun zxAskPassword(name: String): Pair<Boolean, String?> = suspendCancellableCoroutine { cont ->
        val pwBinding = PasswordInputDialogBinding.inflate(layoutInflater)
        val dialog = MaterialAlertDialogBuilder(requireContext(), R.style.MaterialDialog)
            .setTitle(getString(R.string.enter_password))
            .setMessage(name)
            .setView(pwBinding.root)
            .setPositiveButton(getString(R.string.ok)) { _, _ ->
                if (cont.isActive) cont.resume(Pair(true, pwBinding.passwordInput.text.toString().ifBlank { null }))
            }
            .setNegativeButton(getString(R.string.no_password)) { _, _ ->
                if (cont.isActive) cont.resume(Pair(true, null))
            }
            .setOnCancelListener {
                if (cont.isActive) cont.resume(Pair(false, null))
            }
            .create()
        dialog.show()
        cont.invokeOnCancellation { dialog.dismiss() }
    }

    // Extract here: the service extracts into <parent>/<archive name>/, then the content is moved up.
    private fun zxMergeIntoParent(extractedDir: File, parent: File) {
        try {
            if (!extractedDir.isDirectory) return
            if (extractedDir.parentFile?.canonicalPath != parent.canonicalPath) return
            val temp = File(parent, ".zx_extract_" + System.nanoTime())
            if (!extractedDir.renameTo(temp)) return
            zxMoveChildren(temp, parent)
            temp.deleteRecursively()
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }

    private fun zxMoveChildren(src: File, dstDir: File) {
        val children = src.listFiles() ?: return
        for (child in children) {
            var target = File(dstDir, child.name)
            if (child.isDirectory && target.isDirectory) {
                zxMoveChildren(child, target)
                child.delete()
                continue
            }
            if (target.exists()) target = zxUniqueFile(dstDir, child)
            if (!child.renameTo(target)) {
                try {
                    child.copyRecursively(target, overwrite = false)
                    child.deleteRecursively()
                } catch (e: Exception) {
                    e.printStackTrace()
                }
            }
        }
    }

    private fun zxUniqueFile(dir: File, original: File): File {
        val isDir = original.isDirectory
        val base = if (isDir) original.name else original.nameWithoutExtension
        val ext = if (isDir || original.extension.isEmpty()) "" else "." + original.extension
        var n = 1
        var candidate = File(dir, "$base ($n)$ext")
        while (candidate.exists()) {
            n++
            candidate = File(dir, "$base ($n)$ext")
        }
        return candidate
    }

    private fun zxTestArchives(files: List<File>) {
        if (files.isEmpty()) return
        viewLifecycleOwner.lifecycleScope.launch {
            val progress = MaterialAlertDialogBuilder(requireContext(), R.style.MaterialDialog)
                .setMessage(getString(R.string.please_wait))
                .setCancelable(false)
                .create()
            progress.show()
            val lines = ArrayList<String>()
            var allOk = true
            try {
                for (file in files) {
                    progress.setMessage(getString(R.string.testing_archive, file.name))
                    var res = withContext(Dispatchers.IO) { ArchiveTestHelper.test(file, null) }
                    if (res.status == ArchiveTestHelper.Status.NEEDS_PASSWORD) {
                        val (proceed, typed) = zxAskPassword(file.name)
                        if (proceed && typed != null) {
                            res = withContext(Dispatchers.IO) { ArchiveTestHelper.test(file, typed) }
                        }
                    }
                    when (res.status) {
                        ArchiveTestHelper.Status.OK -> lines.add("\u2713 " + file.name)
                        ArchiveTestHelper.Status.NEEDS_PASSWORD -> {
                            allOk = false
                            lines.add("\u26A0 " + file.name + " - " + getString(R.string.test_needs_password))
                        }
                        ArchiveTestHelper.Status.UNSUPPORTED -> {
                            allOk = false
                            lines.add("\u26A0 " + file.name + " - " + getString(R.string.test_unsupported))
                        }
                        ArchiveTestHelper.Status.FAILED -> {
                            allOk = false
                            val detail = res.detail
                            lines.add("\u2717 " + file.name + (if (detail.isNullOrBlank()) "" else " - $detail"))
                        }
                    }
                }
            } finally {
                progress.dismiss()
            }
            if (!isAdded) return@launch
            MaterialAlertDialogBuilder(requireContext(), R.style.MaterialDialog)
                .setTitle(if (allOk) R.string.test_all_ok else R.string.test_failed_short)
                .setMessage(lines.joinToString("\n"))
                .setPositiveButton(R.string.ok, null)
                .show()
        }
    }

'''

for d in each_fragment():
    d.imports([
        "import androidx.appcompat.widget.PopupMenu",
        "import kotlinx.coroutines.CoroutineStart",
        "import kotlinx.coroutines.async",
        "import kotlinx.coroutines.flow.first",
        "import kotlinx.coroutines.suspendCancellableCoroutine",
        "import kotlin.coroutines.resume",
        "import com.wirelessalien.zipxtract.helper.ArchiveTestHelper",
    ])
    d.before("    private fun showBottomSheetOptions(filePaths: String, file: File) {\n", ZX_BLOCK)

    # tap on an archive -> ZArchiver-style popup
    d.sub(
        "                if (file.extension.equals(\"tar\", ignoreCase = true)) {\n                    showCompressorArchiveDialog(filePath, file)\n                } else {\n                    showBottomSheetOptions(filePath, file)\n                }",
        "                if (!MimeTypeHelper.isNonArchive(file)) {\n                    showArchivePopup(file)\n                } else if (file.extension.equals(\"tar\", ignoreCase = true)) {\n                    showCompressorArchiveDialog(filePath, file)\n                } else {\n                    showBottomSheetOptions(filePath, file)\n                }",
        label="onItemClick",
    )

    # action mode: archive-only entries
    d.sub(
        "                override fun onPrepareActionMode(mode: ActionMode?, menu: Menu?): Boolean {\n                    return true\n                }",
        '''                override fun onPrepareActionMode(mode: ActionMode?, menu: Menu?): Boolean {
                    val allArchives = selectedFiles.isNotEmpty() && selectedFiles.all { zxIsArchiveFile(it) }
                    val archiveIds = intArrayOf(
                        R.id.menu_action_extract_here,
                        R.id.menu_action_extract_named,
                        R.id.menu_action_extract_custom,
                        R.id.menu_action_test,
                        R.id.menu_action_compress
                    )
                    for (id in archiveIds) menu?.findItem(id)?.isVisible = allArchives
                    val createIds = intArrayOf(R.id.m_archive_zip, R.id.m_archive_7z, R.id.m_archive_tar)
                    for (id in createIds) menu?.findItem(id)?.isVisible = !allArchives
                    return true
                }''',
        label="onPrepareActionMode",
    )
    d.sub(
        "                        R.id.menu_action_select_all -> {\n                            selectAllFiles()",
        '''                        R.id.menu_action_extract_here -> {
                            zxExtractArchives(selectedFiles.toList(), ZxExtractMode.HERE, null)
                            true
                        }
                        R.id.menu_action_extract_named -> {
                            zxExtractArchives(selectedFiles.toList(), ZxExtractMode.NAMED, null)
                            true
                        }
                        R.id.menu_action_extract_custom -> {
                            zxPickPathAndExtract(selectedFiles.toList())
                            true
                        }
                        R.id.menu_action_test -> {
                            zxTestArchives(selectedFiles.toList())
                            true
                        }
                        R.id.menu_action_compress -> {
                            zxShowCompressChooser(selectedFiles.toList())
                            true
                        }
                        R.id.menu_action_select_all -> {
                            selectAllFiles()''',
        label="onActionItemClicked",
    )
    d.sub(
        "        actionMode?.title = getString(R.string.selection_status_format, selectedItemCount, countLabel, sizeString)\n",
        "        actionMode?.title = getString(R.string.selection_status_format, selectedItemCount, countLabel, sizeString)\n        actionMode?.invalidate()\n",
        label="updateActionModeTitle",
    )

    # keep selection after extraction, skip snackbar when extracting here
    m = re.search(r"is AppEvent\.ExtractionComplete -> \{.*?(?=                    is AppEvent\.ArchiveComplete -> \{)", d.text, re.S)
    if not m:
        raise SystemExit("[patch] extraction event block not found in " + d.rel)
    block = m.group(0)
    if block.count("unselectAllFiles()") != 4:
        raise SystemExit("[patch] expected 4 unselectAllFiles in extraction events, got %d" % block.count("unselectAllFiles()"))
    block2 = block.replace("unselectAllFiles()", "// ZX: keep selection after extraction")
    if "                        if (dirPath.isNotEmpty()) {" not in block2:
        raise SystemExit("[patch] dirPath anchor missing")
    block2 = block2.replace(
        "                        if (dirPath.isNotEmpty()) {",
        "                        if (zxSuppressSnackbar) {\n                            // shown by the extract-here queue\n                        } else if (dirPath.isNotEmpty()) {",
        1,
    )
    d.text = d.text.replace(block, block2, 1)
    d.save()

mark(TAG)
print("ok " + TAG)
