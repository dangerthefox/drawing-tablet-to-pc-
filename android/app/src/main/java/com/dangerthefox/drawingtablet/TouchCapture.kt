package com.dangerthefox.drawingtablet

import android.content.Context
import android.view.MotionEvent
import android.view.View

data class TouchEventData(
    val action: String,
    val x: Float,
    val y: Float,
    val pressure: Float,
    val pointer: Int
)

class TouchCapture(
    context: Context,
    private val onTouch: (TouchEventData) -> Unit
) : View(context) {
    override fun onTouchEvent(event: MotionEvent): Boolean {
        val action = when (event.actionMasked) {
            MotionEvent.ACTION_DOWN, MotionEvent.ACTION_POINTER_DOWN -> "down"
            MotionEvent.ACTION_MOVE -> "move"
            MotionEvent.ACTION_UP, MotionEvent.ACTION_POINTER_UP -> "up"
            MotionEvent.ACTION_CANCEL -> "cancel"
            else -> return true
        }

        val index = if (
            event.actionMasked == MotionEvent.ACTION_POINTER_DOWN ||
            event.actionMasked == MotionEvent.ACTION_POINTER_UP
        ) event.actionIndex else 0
        val safeIndex = index.coerceIn(0, event.pointerCount - 1)
        val normalizedX = (event.getX(safeIndex) / width.coerceAtLeast(1)).coerceIn(0f, 1f)
        val normalizedY = (event.getY(safeIndex) / height.coerceAtLeast(1)).coerceIn(0f, 1f)

        onTouch(TouchEventData(
            action,
            normalizedX,
            normalizedY,
            event.getPressure(safeIndex).coerceIn(0f, 1f),
            event.getPointerId(safeIndex)
        ))
        return true
    }
}
