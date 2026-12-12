package com.dangerthefox.drawingtablet

import android.app.Activity
import android.graphics.Bitmap
import android.graphics.Color
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.Button
import android.widget.FrameLayout
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.TextView

class MainActivity : Activity() {
    private lateinit var network: NetworkClient
    private lateinit var displayClient: DisplayClient
    private lateinit var status: TextView
    private lateinit var drawingArea: TouchCapture
    private lateinit var screenImage: ImageView
    private lateinit var hostInput: android.widget.EditText
    private lateinit var modeSpinner: android.widget.Spinner
    private var screenMode = false

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        network = NetworkClient()
        displayClient = DisplayClient()

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(16, 12, 16, 12)
            setBackgroundColor(Color.rgb(18, 18, 22))
        }

        root.addView(TextView(this).apply {
            text = "DRAWING TABLET"
            textSize = 22f
            setTextColor(Color.WHITE)
            gravity = Gravity.CENTER
        }, LinearLayout.LayoutParams(-1, -2))

        status = TextView(this).apply {
            text = "Disconnected"
            textSize = 13f
            setTextColor(Color.LTGRAY)
            gravity = Gravity.CENTER
            setPadding(0, 8, 0, 8)
        }
        root.addView(status, LinearLayout.LayoutParams(-1, -2))

        val connectionRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        modeSpinner = android.widget.Spinner(this)
        modeSpinner.adapter = android.widget.ArrayAdapter(
            this, android.R.layout.simple_spinner_dropdown_item, listOf("USB (ADB)", "Wi-Fi")
        )
        connectionRow.addView(modeSpinner, LinearLayout.LayoutParams(0, -2, 1f))

        hostInput = android.widget.EditText(this).apply {
            hint = "PC IPv4 address"
            setSingleLine(true)
            setText("")
            setTextColor(Color.WHITE)
            setHintTextColor(Color.GRAY)
        }
        connectionRow.addView(hostInput, LinearLayout.LayoutParams(0, -2, 1.4f))
        root.addView(connectionRow, LinearLayout.LayoutParams(-1, -2))

        val actionRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        actionRow.addView(Button(this@MainActivity).apply {
            text = "CONNECT"
            setOnClickListener { connectToPc() }
        }, LinearLayout.LayoutParams(0, -2, 1f))
        actionRow.addView(Button(this@MainActivity).apply {
            text = "DRAW"
            setOnClickListener { setScreenMode(false) }
        }, LinearLayout.LayoutParams(0, -2, 1f))
        actionRow.addView(Button(this@MainActivity).apply {
            text = "PC SCREEN"
            setOnClickListener { setScreenMode(true) }
        }, LinearLayout.LayoutParams(0, -2, 1f))
        actionRow.addView(Button(this@MainActivity).apply {
            text = "STOP"
            setOnClickListener {
                network.disconnect()
                displayClient.disconnect()
                status.text = "Disconnected"
            }
        }, LinearLayout.LayoutParams(0, -2, 1f))
        root.addView(actionRow, LinearLayout.LayoutParams(-1, -2))

        val surface = FrameLayout(this).apply { setBackgroundColor(Color.BLACK) }
        screenImage = ImageView(this).apply {
            scaleType = ImageView.ScaleType.FIT_XY
            visibility = View.GONE
            setBackgroundColor(Color.BLACK)
        }
        surface.addView(screenImage, FrameLayout.LayoutParams(-1, -1))

        drawingArea = TouchCapture(this) { event -> network.sendTouch(event) }
        drawingArea.setBackgroundColor(Color.TRANSPARENT)
        surface.addView(drawingArea, FrameLayout.LayoutParams(-1, -1))
        root.addView(surface, LinearLayout.LayoutParams(-1, 0, 1f))

        setContentView(root)
        setScreenMode(false)
    }

    private fun setScreenMode(enabled: Boolean) {
        screenMode = enabled
        screenImage.visibility = if (enabled) View.VISIBLE else View.GONE
        drawingArea.setBackgroundColor(if (enabled) Color.TRANSPARENT else Color.rgb(232, 232, 236))
        status.text = if (enabled) "PC screen mode — connect to view the PC" else "Drawing mode"
    }

    private fun connectToPc() {
        val usb = modeSpinner.selectedItemPosition == 0
        val host = if (usb) "127.0.0.1" else hostInput.text.toString().trim()
        if (host.isBlank()) {
            status.text = "Enter the PC IPv4 address"
            return
        }
        setScreenMode(true)
        status.text = "Connecting to $host..."
        network.connect(host, 8765) { success, detail ->
            runOnUiThread {
                status.text = if (success) "Touch connected — $detail" else "Touch connection failed — $detail"
            }
        }
        displayClient.connect(host, 8766, onFrame = { bitmap: Bitmap ->
            runOnUiThread { screenImage.setImageBitmap(bitmap) }
        }, onStatus = { message ->
            runOnUiThread { status.text = message }
        })
    }

    override fun onDestroy() {
        displayClient.disconnect()
        network.disconnect()
        super.onDestroy()
    }
}
