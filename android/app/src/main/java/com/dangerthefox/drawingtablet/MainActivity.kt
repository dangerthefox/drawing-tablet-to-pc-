package com.dangerthefox.drawingtablet

import android.app.Activity
import android.os.Bundle
import android.view.Gravity
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.Spinner
import android.widget.TextView

class MainActivity : Activity() {
    private lateinit var network: NetworkClient
    private lateinit var status: TextView
    private lateinit var hostInput: EditText
    private lateinit var modeSpinner: Spinner

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        network = NetworkClient()

        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(22, 22, 22, 22)
        }

        root.addView(TextView(this).apply {
            text = "DRAWING TABLET"
            textSize = 23f
            gravity = Gravity.CENTER
        }, LinearLayout.LayoutParams(-1, -2))

        status = TextView(this).apply {
            text = "Disconnected"
            gravity = Gravity.CENTER
            setPadding(0, 12, 0, 12)
        }
        root.addView(status, LinearLayout.LayoutParams(-1, -2))

        modeSpinner = Spinner(this)
        modeSpinner.adapter = ArrayAdapter(
            this, android.R.layout.simple_spinner_dropdown_item,
            listOf("USB (ADB)", "Wi-Fi")
        )
        root.addView(modeSpinner, LinearLayout.LayoutParams(-1, -2))

        hostInput = EditText(this).apply {
            hint = "Windows PC IPv4 address (Wi-Fi)"
            setSingleLine(true)
            setText("192.168.1.100")
        }
        root.addView(hostInput, LinearLayout.LayoutParams(-1, -2))

        root.addView(Button(this).apply {
            text = "CONNECT"
            setOnClickListener { connectToPc() }
        }, LinearLayout.LayoutParams(-1, -2))

        root.addView(Button(this).apply {
            text = "DISCONNECT"
            setOnClickListener {
                network.disconnect()
                status.text = "Disconnected"
            }
        }, LinearLayout.LayoutParams(-1, -2))

        root.addView(TextView(this).apply {
            text = "DRAWING AREA — draw here"
            gravity = Gravity.CENTER
            setPadding(0, 14, 0, 8)
        }, LinearLayout.LayoutParams(-1, -2))

        val drawingArea = TouchCapture(this) { event -> network.sendTouch(event) }
        drawingArea.setBackgroundColor(0xFFE5E5E5.toInt())
        root.addView(drawingArea, LinearLayout.LayoutParams(-1, 0, 1f))

        setContentView(root)
    }

    private fun connectToPc() {
        val usb = modeSpinner.selectedItemPosition == 0
        val host = if (usb) "127.0.0.1" else hostInput.text.toString().trim()
        if (host.isBlank()) {
            status.text = "Enter the PC IPv4 address"
            return
        }
        status.text = "Connecting to $host:8765..."
        network.connect(host, 8765) { success, detail ->
            runOnUiThread {
                status.text = if (success) "Connected — $detail" else "Connection failed — $detail"
            }
        }
    }

    override fun onDestroy() {
        network.disconnect()
        super.onDestroy()
    }
}
