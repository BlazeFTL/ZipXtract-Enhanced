import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p07-batch-progress"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

SERVICE = MAIN + "/java/com/wirelessalien/zipxtract/service"

add_strings([
    ("batch_waiting", "Waiting"),
    ("batch_preparing", "Preparing&#8230;"),
    ("batch_title", "Extracting %1$d of %2$d"),
    ("batch_done", "Done"),
    ("batch_failed", "Failed"),
    ("batch_skipped", "Skipped"),
    ("batch_cancelled_row", "Cancelled"),
    ("batch_done_summary", "Extracted %1$d archive(s)"),
    ("batch_failed_summary", "Finished: %1$d extracted, %2$d failed"),
    ("batch_cancelled_summary", "Cancelled: %1$d extracted, %2$d failed"),
    ("batch_file_missing", "File no longer exists"),
    ("batch_password_skipped", "Skipped: no password entered"),
    ("keep_screen_on", "Keep screen on"),
])

# ---------------------------------------------------------------- helpers
write_new(JAVA + "/helper/ExtractionFileTracker.kt", '''package com.wirelessalien.zipxtract.helper

import java.io.File

/** Path inside the archive of the file being written right now. Read by the progress dialogs. */
object ExtractionFileTracker {

    @Volatile
    private var currentPath: String? = null

    fun set(root: File, file: File) {
        val path = file.path.removePrefix(root.path).trimStart('/')
        if (path.isNotEmpty()) currentPath = path
    }

    fun setEntry(baseDir: File, entryName: String?) {
        if (entryName.isNullOrBlank()) return
        val entry = File(entryName)
        set(baseDir, if (entry.isAbsolute) entry else File(baseDir, entryName))
    }

    fun get(): String? = currentPath

    fun clear() {
        currentPath = null
    }
}
''')

write_new(JAVA + "/helper/KeepScreenHelper.kt", '''package com.wirelessalien.zipxtract.helper

import android.app.Activity
import android.content.Context
import android.view.WindowManager
import androidx.core.content.edit
import androidx.preference.PreferenceManager

object KeepScreenHelper {

    private const val KEY = "zx_keep_screen_on"

    fun isEnabled(context: Context): Boolean {
        return PreferenceManager.getDefaultSharedPreferences(context).getBoolean(KEY, false)
    }

    fun onToggle(activity: Activity, enabled: Boolean) {
        PreferenceManager.getDefaultSharedPreferences(activity).edit { putBoolean(KEY, enabled) }
        setActive(activity, enabled && OngoingTaskManager.isTaskRunning)
    }

    fun setActive(activity: Activity?, on: Boolean) {
        val window = activity?.window ?: return
        if (on) {
            window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        } else {
            window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        }
    }
}
''')

write_new(JAVA + "/helper/MaxHeightScrollView.kt", '''package com.wirelessalien.zipxtract.helper

import android.content.Context
import android.util.AttributeSet
import android.view.View
import android.widget.ScrollView

class MaxHeightScrollView @JvmOverloads constructor(
    context: Context,
    attrs: AttributeSet? = null,
    defStyleAttr: Int = 0
) : ScrollView(context, attrs, defStyleAttr) {

    var maxHeightPx: Int = 0

    override fun onMeasure(widthMeasureSpec: Int, heightMeasureSpec: Int) {
        var spec = heightMeasureSpec
        if (maxHeightPx > 0) {
            val size = View.MeasureSpec.getSize(spec)
            val mode = View.MeasureSpec.getMode(spec)
            if (mode == View.MeasureSpec.UNSPECIFIED || size > maxHeightPx) {
                spec = View.MeasureSpec.makeMeasureSpec(maxHeightPx, View.MeasureSpec.AT_MOST)
            }
        }
        super.onMeasure(widthMeasureSpec, spec)
    }
}
''')

write_new(JAVA + "/helper/BatchExtractDialog.kt", '''package com.wirelessalien.zipxtract.helper

import android.app.Activity
import android.os.Handler
import android.os.Looper
import android.view.LayoutInflater
import android.view.View
import androidx.appcompat.app.AlertDialog
import com.google.android.material.color.MaterialColors
import com.google.android.material.dialog.MaterialAlertDialogBuilder
import com.wirelessalien.zipxtract.R
import com.wirelessalien.zipxtract.databinding.DialogBatchExtractBinding
import com.wirelessalien.zipxtract.databinding.ItemBatchExtractBinding
import java.io.File

/** One dialog for a whole extraction queue: a progress row per pending archive with its current file, failures. */
class BatchExtractDialog(
    private val activity: Activity,
    private val names: List<String>,
    private val onCancelRequested: () -> Unit
) {

    private enum class RowState { WAITING, RUNNING, DONE, FAILED, SKIPPED }

    private val binding: DialogBatchExtractBinding = DialogBatchExtractBinding.inflate(LayoutInflater.from(activity))
    private val rows = ArrayList<ItemBatchExtractBinding>()
    private val states = ArrayList<RowState>()
    private val handler = Handler(Looper.getMainLooper())
    private lateinit var dialog: AlertDialog
    private var runningIndex = -1

    var isFinished = false
        private set

    private val fileTicker = object : Runnable {
        override fun run() {
            if (isFinished || !dialog.isShowing) return
            updateFile(ExtractionFileTracker.get())
            handler.postDelayed(this, 250L)
        }
    }

    init {
        val inflater = LayoutInflater.from(activity)
        for (name in names) {
            val row = ItemBatchExtractBinding.inflate(inflater, binding.batchList, false)
            row.rowName.text = name
            row.rowStatus.text = activity.getString(R.string.batch_waiting)
            binding.batchList.addView(row.root)
            rows.add(row)
            states.add(RowState.WAITING)
        }
        binding.batchScroll.maxHeightPx = (activity.resources.displayMetrics.heightPixels * 0.48f).toInt()
        binding.batchTitle.text = activity.getString(R.string.extraction_ongoing)
        binding.batchKeepScreen.isChecked = KeepScreenHelper.isEnabled(activity)
        binding.batchKeepScreen.setOnCheckedChangeListener { _, checked ->
            KeepScreenHelper.onToggle(activity, checked)
        }
        binding.cancelButton.setOnClickListener { onCancelRequested() }
        binding.backgroundButton.setOnClickListener { dismiss() }
        dialog = MaterialAlertDialogBuilder(activity, R.style.MaterialDialog)
            .setView(binding.root)
            .setCancelable(false)
            .create()
    }

    fun show() {
        if (!dialog.isShowing) {
            try {
                dialog.show()
            } catch (e: Exception) {
                e.printStackTrace()
                return
            }
        }
        handler.removeCallbacks(fileTicker)
        if (!isFinished) handler.post(fileTicker)
    }

    fun dismiss() {
        handler.removeCallbacks(fileTicker)
        try {
            if (dialog.isShowing) dialog.dismiss()
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }

    fun markRunning(index: Int) {
        if (index !in rows.indices) return
        runningIndex = index
        states[index] = RowState.RUNNING
        ExtractionFileTracker.clear()
        val row = rows[index]
        row.rowProgress.progress = 0
        row.rowStatus.text = "0%"
        binding.batchTitle.text = if (names.size > 1) {
            activity.getString(R.string.batch_title, index + 1, names.size)
        } else {
            activity.getString(R.string.extraction_ongoing)
        }
        row.rowFilePath.visibility = View.GONE
        row.rowFileName.text = activity.getString(R.string.batch_preparing)
        row.rowFileName.visibility = View.VISIBLE
        binding.batchScroll.post {
            binding.batchScroll.smoothScrollTo(0, row.root.top)
        }
    }

    fun onProgress(percent: Int) {
        val index = runningIndex
        if (index !in rows.indices || states[index] != RowState.RUNNING) return
        val value = percent.coerceIn(0, 100)
        rows[index].rowProgress.progress = value
        rows[index].rowStatus.text = "$value%"
        updateFile(ExtractionFileTracker.get())
    }

    fun markDone(index: Int) {
        if (index !in rows.indices) return
        states[index] = RowState.DONE
        rows[index].rowProgress.progress = 100
        rows[index].rowStatus.text = activity.getString(R.string.batch_done)
        hideFile(index)
        rows[index].root.visibility = View.GONE
    }

    fun markFailed(index: Int, message: String) {
        if (index !in rows.indices) return
        states[index] = RowState.FAILED
        val row = rows[index]
        row.rowProgress.progress = 100
        row.rowProgress.setIndicatorColor(errorColor())
        row.rowStatus.text = activity.getString(R.string.batch_failed)
        row.rowError.text = message
        row.rowError.visibility = View.VISIBLE
        hideFile(index)
    }

    fun markCancelled(index: Int) {
        if (index !in rows.indices) return
        states[index] = RowState.SKIPPED
        rows[index].rowStatus.text = activity.getString(R.string.batch_cancelled_row)
        hideFile(index)
    }

    fun finish(done: Int, failed: Int, cancelled: Boolean) {
        isFinished = true
        runningIndex = -1
        handler.removeCallbacks(fileTicker)
        for (i in rows.indices) {
            hideFile(i)
            if (states[i] == RowState.WAITING) {
                states[i] = RowState.SKIPPED
                rows[i].rowStatus.text = activity.getString(R.string.batch_skipped)
            }
        }
        binding.batchTitle.text = when {
            cancelled -> activity.getString(R.string.batch_cancelled_summary, done, failed)
            failed > 0 -> activity.getString(R.string.batch_failed_summary, done, failed)
            else -> activity.getString(R.string.batch_done_summary, done)
        }
        binding.batchKeepScreen.visibility = View.GONE
        binding.cancelButton.visibility = View.GONE
        binding.backgroundButton.text = activity.getString(R.string.close)
    }

    private fun updateFile(path: String?) {
        val index = runningIndex
        if (path.isNullOrEmpty() || index !in rows.indices || states[index] != RowState.RUNNING) return
        val file = File(path)
        val row = rows[index]
        val folder = file.parent
        row.rowFilePath.text = folder?.let { "$it/" } ?: ""
        row.rowFilePath.visibility = if (folder == null) View.GONE else View.VISIBLE
        row.rowFileName.text = file.name
    }

    private fun hideFile(index: Int) {
        rows[index].rowFilePath.visibility = View.GONE
        rows[index].rowFileName.visibility = View.GONE
    }

    private fun errorColor(): Int {
        return MaterialColors.getColor(activity, androidx.appcompat.R.attr.colorError, 0)
    }
}
''')

# ---------------------------------------------------------------- layouts
write_new(RES + "/layout/dialog_batch_extract.xml", '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical">

    <TextView
        android:id="@+id/batchTitle"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginStart="24dp"
        android:layout_marginTop="24dp"
        android:layout_marginEnd="24dp"
        android:layout_marginBottom="12dp"
        android:text="@string/extraction_ongoing"
        android:textSize="18sp" />

    <com.wirelessalien.zipxtract.helper.MaxHeightScrollView
        android:id="@+id/batchScroll"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginStart="12dp"
        android:layout_marginEnd="12dp"
        android:scrollbars="none">

        <LinearLayout
            android:id="@+id/batchList"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="vertical" />
    </com.wirelessalien.zipxtract.helper.MaxHeightScrollView>

    <com.google.android.material.checkbox.MaterialCheckBox
        android:id="@+id/batchKeepScreen"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginStart="16dp"
        android:layout_marginTop="12dp"
        android:layout_marginEnd="24dp"
        android:text="@string/keep_screen_on" />

    <RelativeLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginStart="24dp"
        android:layout_marginTop="12dp"
        android:layout_marginEnd="24dp"
        android:layout_marginBottom="24dp">

        <com.google.android.material.button.MaterialButton
            android:id="@+id/cancelButton"
            style="@style/Widget.Material3.Button.IconButton.Filled.Tonal"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_alignParentStart="true"
            android:layout_marginEnd="8dp"
            app:icon="@drawable/ic_close" />

        <com.google.android.material.button.MaterialButton
            android:id="@+id/backgroundButton"
            style="@style/Widget.Material3.Button.TonalButton"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_alignParentEnd="true"
            android:layout_toEndOf="@id/cancelButton"
            android:layout_marginStart="8dp"
            android:text="@string/background" />
    </RelativeLayout>
</LinearLayout>
''')

write_new(RES + "/layout/item_batch_extract.xml", '''<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:paddingStart="12dp"
    android:paddingTop="6dp"
    android:paddingEnd="12dp"
    android:paddingBottom="6dp">

    <LinearLayout
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:gravity="center_vertical"
        android:orientation="horizontal">

        <TextView
            android:id="@+id/rowName"
            android:layout_width="0dp"
            android:layout_height="wrap_content"
            android:layout_weight="1"
            android:ellipsize="middle"
            android:singleLine="true"
            android:textAppearance="?attr/textAppearanceBodyMedium" />

        <TextView
            android:id="@+id/rowStatus"
            android:layout_width="wrap_content"
            android:layout_height="wrap_content"
            android:layout_marginStart="8dp"
            android:textAppearance="?attr/textAppearanceLabelMedium"
            android:textColor="?attr/colorOnSurfaceVariant" />
    </LinearLayout>

    <com.google.android.material.progressindicator.LinearProgressIndicator
        android:id="@+id/rowProgress"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="4dp"
        android:indeterminate="false"
        android:max="100"
        android:progress="0" />

    <TextView
        android:id="@+id/rowFilePath"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="4dp"
        android:ellipsize="start"
        android:singleLine="true"
        android:textAppearance="?attr/textAppearanceBodySmall"
        android:textColor="?attr/colorOnSurfaceVariant"
        android:visibility="gone" />

    <TextView
        android:id="@+id/rowFileName"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="2dp"
        android:ellipsize="middle"
        android:singleLine="true"
        android:textAppearance="?attr/textAppearanceBodySmall"
        android:visibility="gone" />

    <TextView
        android:id="@+id/rowError"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginTop="4dp"
        android:textAppearance="?attr/textAppearanceBodySmall"
        android:textColor="?attr/colorError"
        android:visibility="gone" />
</LinearLayout>
''')

# ---------------------------------------------------------------- single-archive dialog: current file + keep screen on
d = Doc(RES + "/layout/progress_dialog_extract.xml")
d.before(
    "    <RelativeLayout\n",
    '''    <LinearLayout
        android:id="@+id/progressFileGroup"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginStart="24dp"
        android:layout_marginTop="16dp"
        android:layout_marginEnd="24dp"
        android:orientation="vertical">

        <TextView
            android:id="@+id/progressFilePath"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:ellipsize="start"
            android:singleLine="true"
            android:textAppearance="?attr/textAppearanceBodySmall"
            android:textColor="?attr/colorOnSurfaceVariant" />

        <TextView
            android:id="@+id/progressFileName"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="2dp"
            android:ellipsize="middle"
            android:singleLine="true"
            android:textAppearance="?attr/textAppearanceBodyMedium" />
    </LinearLayout>

    <com.google.android.material.checkbox.MaterialCheckBox
        android:id="@+id/progressKeepScreen"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:layout_marginStart="16dp"
        android:layout_marginTop="4dp"
        android:layout_marginEnd="24dp"
        android:text="@string/keep_screen_on" />

''',
    label="progress_dialog_extract",
)
d.save()

# ---------------------------------------------------------------- MainFragment (foss + ps)
FIELDS = '''    private var eFilePathText: TextView? = null
    private var eFileNameText: TextView? = null
    private var eKeepScreen: android.widget.CompoundButton? = null
    private val zxUiHandler = Handler(Looper.getMainLooper())
    private val zxFileTicker = object : Runnable {
        override fun run() {
            if (!isAdded || !::eProgressDialog.isInitialized || !eProgressDialog.isShowing) return
            zxApplyFileLine(ExtractionFileTracker.get())
            zxUiHandler.postDelayed(this, 250L)
        }
    }
'''

FUNS = '''    private fun zxShowExtractDialog() {
        if (zxBatchActive) return
        ExtractionFileTracker.clear()
        eFilePathText?.text = ""
        eFileNameText?.text = getString(R.string.batch_preparing)
        eKeepScreen?.isChecked = KeepScreenHelper.isEnabled(requireContext())
        eProgressDialog.show()
        zxUiHandler.removeCallbacks(zxFileTicker)
        zxUiHandler.post(zxFileTicker)
    }

    private fun zxApplyFileLine(path: String?) {
        if (path.isNullOrEmpty()) return
        val file = File(path)
        eFilePathText?.text = file.parent ?: ""
        eFileNameText?.text = file.name
    }

'''

KEEP_FLOW = '''        extractProgressDialog()
        archiveProgressDialog()

        // keep the screen on while an extraction runs, when the user ticked the box
        viewLifecycleOwner.lifecycleScope.launch {
            OngoingTaskManager.currentTask.collect { task ->
                val ctx = context ?: return@collect
                val running = (task != null && task.status == TaskStatus.RUNNING && task.type == TaskType.EXTRACTION) || zxBatchActive
                KeepScreenHelper.setActive(activity, running && KeepScreenHelper.isEnabled(ctx))
            }
        }
'''

for d in each_fragment():
    d.imports([
        "import com.wirelessalien.zipxtract.helper.ExtractionFileTracker",
        "import com.wirelessalien.zipxtract.helper.KeepScreenHelper",
    ])
    d.after("    private lateinit var eProgressText: TextView\n", FIELDS, label="fields")
    d.sub(
        "        eProgressBar = binding.progressBar\n        eProgressText = binding.progressText\n",
        '''        eProgressBar = binding.progressBar
        eProgressText = binding.progressText
        eFilePathText = binding.progressFilePath
        eFileNameText = binding.progressFileName
        eKeepScreen = binding.progressKeepScreen
        binding.progressKeepScreen.setOnCheckedChangeListener { _, checked ->
            activity?.let { KeepScreenHelper.onToggle(it, checked) }
        }
''',
        label="extractProgressDialog wiring",
    )
    d.before("    private fun startExtractionService(file: String, password: String?, destinationPath: String?) {\n", FUNS, label="zxShowExtractDialog")
    d.sub(
        "?: return\n        eProgressDialog.show()\n",
        "?: return\n        zxShowExtractDialog()\n",
        count=5,
        label="start*ExtractionService show",
    )
    d.sub(
        "        extractProgressDialog()\n        archiveProgressDialog()\n",
        KEEP_FLOW,
        label="keep screen flow",
    )
    # per-archive failures are listed in the batch dialog, not toasted one by one
    d.sub(
        "                        Toast.makeText(requireContext(), event.errorMessage, Toast.LENGTH_SHORT).show()\n",
        "                        if (!zxBatchActive) {\n                            Toast.makeText(requireContext(), event.errorMessage, Toast.LENGTH_SHORT).show()\n                        }\n",
        label="extraction error toast",
    )
    d.sub(
        "                        ZipLimitOverrideHelper.showOverrideDialog(\n",
        "                        if (zxBatchActive) return@collect\n                        ZipLimitOverrideHelper.showOverrideDialog(\n",
        label="limit dialog in batch",
    )
    # percent for the running row of the batch dialog
    d.sub(
        "                    is AppEvent.ExtractionProgress -> {\n                        val progress = event.progress\n                        updateProgressBar(progress)\n",
        "                    is AppEvent.ExtractionProgress -> {\n                        val progress = event.progress\n                        updateProgressBar(progress)\n                        zxBatchUi?.onProgress(progress)\n",
        label="batch progress",
    )
    # reopen the right dialog from the ongoing-task sheet
    d.sub(
        "                TaskType.EXTRACTION -> {\n                    if (::eProgressDialog.isInitialized && !eProgressDialog.isShowing) {\n                        eProgressDialog.show()\n                    }\n                }\n",
        "                TaskType.EXTRACTION -> {\n                    val batchUi = zxBatchUi\n                    if (batchUi != null) {\n                        batchUi.show()\n                    } else if (::eProgressDialog.isInitialized && !eProgressDialog.isShowing) {\n                        zxShowExtractDialog()\n                    }\n                }\n",
        label="expandOngoingTask",
    )
    d.save()

# ---------------------------------------------------------------- services: report the file being written
IMP = "import com.wirelessalien.zipxtract.helper.ExtractionFileTracker"

d = Doc(SERVICE + "/ExtractArchiveService.kt")
d.imports([IMP])
d.sub(
    '                                throw IOException("Zip Slip detected: $entryPath")\n                            }\n\n                            val lastModifiedTime = if (ArchiveEntry.mtimeIsSet(entry)) {',
    '                                throw IOException("Zip Slip detected: $entryPath")\n                            }\n                            ExtractionFileTracker.set(destinationDir, outputFile)\n\n                            val lastModifiedTime = if (ArchiveEntry.mtimeIsSet(entry)) {',
    label="libarchive entry",
)
d.sub(
    '                            throw IOException("Zip Slip detected: ${entry.name}")\n                        }\n\n                        if (entry.isDirectory) {\n                            outputFile.mkdirs()\n                            val lastModified = if (entry.lastModifiedDate.time > 0)',
    '                            throw IOException("Zip Slip detected: ${entry.name}")\n                        }\n                        ExtractionFileTracker.set(destinationDir, outputFile)\n\n                        if (entry.isDirectory) {\n                            outputFile.mkdirs()\n                            val lastModified = if (entry.lastModifiedDate.time > 0)',
    label="zip entry",
)
d.sub(
    '                        throw IOException("Zip Slip detected: ${entry.name}")\n                    }\n\n                    if (entry.isDirectory) {\n                        outputFile.mkdirs()\n                        val lastModified = if (entry.modTime.time > 0)',
    '                        throw IOException("Zip Slip detected: ${entry.name}")\n                    }\n                    ExtractionFileTracker.set(destinationDir, outputFile)\n\n                    if (entry.isDirectory) {\n                        outputFile.mkdirs()\n                        val lastModified = if (entry.modTime.time > 0)',
    label="tar entry",
)
d.sub(
    "                        if (progressMonitor!!.state.equals(ProgressMonitor.State.BUSY)) {\n                            val percentDone = if (totalUncompressedSize > 0L) {",
    "                        if (progressMonitor!!.state.equals(ProgressMonitor.State.BUSY)) {\n                            ExtractionFileTracker.setEntry(finalDestinationDir, progressMonitor!!.fileName)\n                            val percentDone = if (totalUncompressedSize > 0L) {",
    label="zip4j selective",
)
d.sub(
    "                    if (progressMonitor!!.state.equals(ProgressMonitor.State.BUSY)) {\n                        val percentDone = (progressMonitor!!.percentDone)",
    "                    if (progressMonitor!!.state.equals(ProgressMonitor.State.BUSY)) {\n                        ExtractionFileTracker.setEntry(finalDestinationDir, progressMonitor!!.fileName)\n                        val percentDone = (progressMonitor!!.percentDone)",
    label="zip4j all",
)
d.sub(
    "            this.currentUnpackedFile = targetFile\n\n            if (isDir) {",
    "            this.currentUnpackedFile = targetFile\n            ExtractionFileTracker.set(dstDir, targetFile)\n\n            if (isDir) {",
    label="7z entry",
)
d.save()

for name in ("ExtractRarService", "ExtractMultipart7zService"):
    d = Doc(SERVICE + "/" + name + ".kt")
    d.imports([IMP])
    d.sub(
        "            this.currentUnpackedFile = targetFile\n\n            if (isDir) {",
        "            this.currentUnpackedFile = targetFile\n            ExtractionFileTracker.set(dstDir, targetFile)\n\n            if (isDir) {",
        label=name + " entry",
    )
    d.save()

d = Doc(SERVICE + "/ExtractMultipartZipService.kt")
d.imports([IMP])
d.sub(
    "                if (progressMonitor!!.state == ProgressMonitor.State.BUSY) {\n                    val percentDone = progressMonitor!!.percentDone",
    "                if (progressMonitor!!.state == ProgressMonitor.State.BUSY) {\n                    ExtractionFileTracker.setEntry(extractDir, progressMonitor!!.fileName)\n                    val percentDone = progressMonitor!!.percentDone",
    label="multipart zip",
)
d.save()

d = Doc(SERVICE + "/ExtractCsArchiveService.kt")
d.imports([IMP])
d.sub(
    '                        throw IOException("Zip Slip detected: ${entry.name}")\n                    }\n\n                    if (entry.isDirectory) {\n                        outputFile.mkdirs()',
    '                        throw IOException("Zip Slip detected: ${entry.name}")\n                    }\n                    ExtractionFileTracker.set(destinationDir, outputFile)\n\n                    if (entry.isDirectory) {\n                        outputFile.mkdirs()',
    label="cs entry",
)
d.save()

mark(TAG)
print("ok " + TAG)
