import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p06-file-icons"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

write_new(JAVA + "/helper/ThumbHelper.kt", '''package com.wirelessalien.zipxtract.helper

import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Color
import android.graphics.pdf.PdfRenderer
import android.media.MediaMetadataRetriever
import android.os.Handler
import android.os.Looper
import android.os.ParcelFileDescriptor
import android.util.LruCache
import android.view.View
import android.widget.ImageView
import android.widget.TextView
import androidx.core.graphics.drawable.toBitmap
import com.google.android.material.card.MaterialCardView
import java.io.File
import java.util.Collections
import java.util.Locale
import java.util.concurrent.ExecutorService
import java.util.concurrent.Executors

/**
 * Real previews for the file list: app icon for APK, first page for PDF,
 * a frame for video and embedded cover art for audio. Loaded off the main thread and cached.
 */
object ThumbHelper {

    private const val KIND_APK = 1
    private const val KIND_PDF = 2
    private const val KIND_VIDEO = 3
    private const val KIND_AUDIO = 4

    private val executor: ExecutorService = Executors.newFixedThreadPool(3)
    private val mainHandler = Handler(Looper.getMainLooper())
    private val failed: MutableSet<String> = Collections.synchronizedSet(HashSet<String>())
    private val cache = object : LruCache<String, Bitmap>(16 * 1024 * 1024) {
        override fun sizeOf(key: String, value: Bitmap): Int = value.byteCount
    }

    fun attach(
        cardView: MaterialCardView,
        fileIcon: ImageView,
        fileExtension: TextView,
        name: String,
        file: File
    ) {
        val ext = name.lowercase(Locale.getDefault()).substringAfterLast('.', "")
        val category = FileIconHelper.getFileCategory(name, false)
        val kind = when {
            ext == "apk" -> KIND_APK
            ext == "pdf" -> KIND_PDF
            category == FileIconHelper.FileCategory.VIDEO -> KIND_VIDEO
            category == FileIconHelper.FileCategory.AUDIO -> KIND_AUDIO
            else -> 0
        }
        if (kind == 0 || !file.exists()) return

        val context = cardView.context.applicationContext
        val sizePx = (48 * cardView.resources.displayMetrics.density).toInt().coerceAtLeast(48)
        val key = kind.toString() + ":" + file.absolutePath + ":" + file.lastModified() + ":" + file.length()
        fileIcon.tag = key

        val cached = cache.get(key)
        if (cached != null) {
            show(cardView, fileIcon, fileExtension, cached, kind)
            return
        }
        if (failed.contains(key)) return

        executor.execute {
            val bitmap: Bitmap? = try {
                when (kind) {
                    KIND_APK -> loadApkIcon(context, file, sizePx)
                    KIND_PDF -> renderPdf(file, sizePx)
                    KIND_VIDEO -> loadVideoFrame(file, sizePx)
                    else -> loadAudioArt(file, sizePx)
                }
            } catch (e: Throwable) {
                null
            }
            if (bitmap == null) {
                failed.add(key)
                return@execute
            }
            cache.put(key, bitmap)
            mainHandler.post {
                if (fileIcon.tag == key) {
                    show(cardView, fileIcon, fileExtension, bitmap, kind)
                }
            }
        }
    }

    private fun show(
        cardView: MaterialCardView,
        fileIcon: ImageView,
        fileExtension: TextView,
        bitmap: Bitmap,
        kind: Int
    ) {
        val density = cardView.resources.displayMetrics.density
        fileIcon.imageTintList = null
        fileIcon.setImageBitmap(bitmap)
        fileIcon.visibility = View.VISIBLE
        fileExtension.visibility = View.GONE
        if (kind == KIND_APK) {
            cardView.setCardBackgroundColor(Color.TRANSPARENT)
            fileIcon.scaleType = ImageView.ScaleType.FIT_CENTER
            val pad = (2 * density).toInt()
            fileIcon.setPadding(pad, pad, pad, pad)
        } else {
            fileIcon.scaleType = ImageView.ScaleType.CENTER_CROP
            fileIcon.setPadding(0, 0, 0, 0)
        }
    }

    private fun loadApkIcon(context: Context, file: File, sizePx: Int): Bitmap? {
        val pm = context.packageManager
        val info = pm.getPackageArchiveInfo(file.absolutePath, 0) ?: return null
        val appInfo = info.applicationInfo ?: return null
        appInfo.sourceDir = file.absolutePath
        appInfo.publicSourceDir = file.absolutePath
        val drawable = appInfo.loadIcon(pm) ?: return null
        return drawable.toBitmap(sizePx, sizePx)
    }

    private fun renderPdf(file: File, sizePx: Int): Bitmap? {
        var pfd: ParcelFileDescriptor? = null
        var renderer: PdfRenderer? = null
        try {
            pfd = ParcelFileDescriptor.open(file, ParcelFileDescriptor.MODE_READ_ONLY)
            renderer = PdfRenderer(pfd)
            if (renderer.pageCount == 0) return null
            val page = renderer.openPage(0)
            try {
                val scale = sizePx.toFloat() / page.width
                val height = (page.height * scale).toInt().coerceAtLeast(1)
                val bitmap = Bitmap.createBitmap(sizePx, height, Bitmap.Config.ARGB_8888)
                bitmap.eraseColor(Color.WHITE)
                page.render(bitmap, null, null, PdfRenderer.Page.RENDER_MODE_FOR_DISPLAY)
                return bitmap
            } finally {
                page.close()
            }
        } catch (e: Exception) {
            return null
        } finally {
            try {
                renderer?.close()
            } catch (_: Exception) {
            }
            try {
                pfd?.close()
            } catch (_: Exception) {
            }
        }
    }

    private fun loadVideoFrame(file: File, sizePx: Int): Bitmap? {
        val retriever = MediaMetadataRetriever()
        try {
            retriever.setDataSource(file.absolutePath)
            val frame = retriever.getFrameAtTime(1_000_000L, MediaMetadataRetriever.OPTION_CLOSEST_SYNC)
                ?: retriever.getFrameAtTime(0L)
                ?: return null
            val side = minOf(frame.width, frame.height)
            val scale = sizePx.toFloat() / side
            if (scale >= 1f) return frame
            return Bitmap.createScaledBitmap(
                frame,
                (frame.width * scale).toInt().coerceAtLeast(1),
                (frame.height * scale).toInt().coerceAtLeast(1),
                true
            )
        } catch (e: Exception) {
            return null
        } finally {
            try {
                retriever.release()
            } catch (_: Exception) {
            }
        }
    }

    private fun loadAudioArt(file: File, sizePx: Int): Bitmap? {
        val retriever = MediaMetadataRetriever()
        try {
            retriever.setDataSource(file.absolutePath)
            val data = retriever.embeddedPicture ?: return null
            val bounds = BitmapFactory.Options()
            bounds.inJustDecodeBounds = true
            BitmapFactory.decodeByteArray(data, 0, data.size, bounds)
            var sample = 1
            while (bounds.outWidth / (sample * 2) >= sizePx && bounds.outHeight / (sample * 2) >= sizePx) {
                sample *= 2
            }
            val options = BitmapFactory.Options()
            options.inSampleSize = sample
            return BitmapFactory.decodeByteArray(data, 0, data.size, options)
        } catch (e: Exception) {
            return null
        } finally {
            try {
                retriever.release()
            } catch (_: Exception) {
            }
        }
    }
}
''')

d = Doc(JAVA + "/helper/FileIconHelper.kt")
d.sub(
    "    fun bindFileIcon(\n        cardView: MaterialCardView,",
    '''    fun bindFileIcon(
        cardView: MaterialCardView,
        fileIcon: ImageView,
        fileExtension: TextView,
        name: String,
        isDirectory: Boolean,
        file: File? = null
    ) {
        fileIcon.tag = null
        bindFileIconBase(cardView, fileIcon, fileExtension, name, isDirectory, file)
        if (file != null && !isDirectory) {
            ThumbHelper.attach(cardView, fileIcon, fileExtension, name, file)
        }
    }

    private fun bindFileIconBase(
        cardView: MaterialCardView,''',
    label="bindFileIcon",
)
d.save()

mark(TAG)
print("ok " + TAG)
