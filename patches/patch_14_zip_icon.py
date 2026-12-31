import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import *

TAG = "p14-zip-icon"
if already(TAG):
    print("skip " + TAG)
    sys.exit(0)

write_new(JAVA + "/helper/ArchiveIconDrawable.kt", '''package com.wirelessalien.zipxtract.helper

import android.graphics.Canvas
import android.graphics.Color
import android.graphics.ColorFilter
import android.graphics.Paint
import android.graphics.Path
import android.graphics.PixelFormat
import android.graphics.Typeface
import android.graphics.drawable.Drawable
import java.util.Locale

class ArchiveIconDrawable(name: String) : Drawable() {

    private val label = labelFor(name)
    private val paint = Paint(Paint.ANTI_ALIAS_FLAG)

    private val body = Path().apply {
        moveTo(10f, 1f)
        lineTo(31f, 1f)
        lineTo(43f, 13f)
        lineTo(43f, 43f)
        quadTo(43f, 47f, 39f, 47f)
        lineTo(9f, 47f)
        quadTo(5f, 47f, 5f, 43f)
        lineTo(5f, 6f)
        quadTo(5f, 1f, 10f, 1f)
        close()
    }

    private val fold = Path().apply {
        moveTo(31f, 1f)
        lineTo(43f, 13f)
        lineTo(34f, 13f)
        quadTo(31f, 13f, 31f, 10f)
        close()
    }

    private val band = Path().apply {
        moveTo(5f, 30f)
        lineTo(43f, 30f)
        lineTo(43f, 43f)
        quadTo(43f, 47f, 39f, 47f)
        lineTo(9f, 47f)
        quadTo(5f, 47f, 5f, 43f)
        close()
    }

    override fun draw(canvas: Canvas) {
        val scale = minOf(bounds.width(), bounds.height()) / 48f
        if (scale <= 0f) return
        canvas.save()
        canvas.translate(bounds.exactCenterX() - 24f * scale, bounds.exactCenterY() - 24f * scale)
        canvas.scale(scale, scale)

        paint.color = Color.parseColor("#F59A0C")
        canvas.drawPath(body, paint)
        paint.color = Color.parseColor("#FFCB75")
        canvas.drawPath(fold, paint)

        paint.color = Color.WHITE
        for (i in 0 until 5) {
            val x = if (i % 2 == 0) 13f else 17f
            val y = 3f + i * 3.8f
            canvas.drawRect(x, y, x + 4f, y + 3.8f, paint)
        }
        canvas.drawRoundRect(14f, 22.5f, 20f, 28f, 1.5f, 1.5f, paint)

        paint.color = Color.parseColor("#C56F00")
        canvas.drawPath(band, paint)

        paint.color = Color.WHITE
        paint.typeface = Typeface.DEFAULT_BOLD
        paint.textAlign = Paint.Align.CENTER
        paint.textSize = 14f
        val width = paint.measureText(label)
        if (width > 34f) paint.textSize = 14f * 34f / width
        canvas.drawText(label, 24f, 38.5f - (paint.ascent() + paint.descent()) / 2f, paint)
        canvas.restore()
    }

    override fun setAlpha(alpha: Int) {}

    override fun setColorFilter(colorFilter: ColorFilter?) {
        paint.colorFilter = colorFilter
    }

    @Deprecated("Deprecated in Java")
    override fun getOpacity(): Int = PixelFormat.TRANSLUCENT

    private fun labelFor(name: String): String {
        val lower = name.lowercase(Locale.ROOT)
        return when {
            lower.endsWith(".7z.001") -> "7Z"
            Regex("[.]tar[.][a-z0-9]+$").containsMatchIn(lower) -> "TAR"
            else -> lower.substringAfterLast('.').uppercase(Locale.ROOT).take(4)
        }
    }
}
''')

d = Doc(JAVA + "/helper/FileIconHelper.kt")
d.sub_re(
    r"            FileCategory\.ARCHIVE -> \{\n.*?\n            \}\n(?=\n            FileCategory\.IMAGE)",
    '''            FileCategory.ARCHIVE -> {
                cardView.setCardBackgroundColor(android.graphics.Color.TRANSPARENT)
                fileIcon.imageTintList = null
                fileIcon.setPadding(0, 0, 0, 0)
                fileIcon.setImageDrawable(ArchiveIconDrawable(name))
                fileIcon.visibility = View.VISIBLE
                fileExtension.visibility = View.GONE
            }
''',
    label="archive branch",
)
d.save()

mark(TAG)
print("ok " + TAG)
