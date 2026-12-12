package com.dangerthefox.drawingtablet

import android.content.Context

class TabletSettings(context: Context) {
    private val preferences = context.getSharedPreferences("drawing_tablet", Context.MODE_PRIVATE)

    var lastHost: String
        get() = preferences.getString("last_host", "") ?: ""
        set(value) = preferences.edit().putString("last_host", value).apply()

    var transport: String
        get() = preferences.getString("transport", "usb") ?: "usb"
        set(value) = preferences.edit().putString("transport", value).apply()
}
