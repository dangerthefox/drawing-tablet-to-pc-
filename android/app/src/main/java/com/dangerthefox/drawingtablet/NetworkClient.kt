package com.dangerthefox.drawingtablet

import org.json.JSONObject
import java.io.BufferedWriter
import java.io.OutputStreamWriter
import java.net.InetSocketAddress
import java.net.Socket
import java.util.concurrent.Executors

class NetworkClient {
    private val executor = Executors.newSingleThreadExecutor()
    @Volatile private var socket: Socket? = null
    @Volatile private var writer: BufferedWriter? = null

    fun connect(host: String, port: Int, callback: (Boolean, String) -> Unit) {
        executor.execute {
            try {
                closeConnection()
                val candidate = Socket()
                candidate.connect(InetSocketAddress(host, port), 4000)
                socket = candidate
                writer = BufferedWriter(OutputStreamWriter(candidate.getOutputStream(), Charsets.UTF_8))
                callback(true, "$host:$port")
            } catch (error: Exception) {
                closeConnection()
                callback(false, error.message ?: "Unknown connection error")
            }
        }
    }

    fun sendTouch(event: TouchEventData) {
        executor.execute {
            try {
                val output = writer ?: return@execute
                val json = JSONObject()
                    .put("type", "touch")
                    .put("action", event.action)
                    .put("x", event.x.toDouble())
                    .put("y", event.y.toDouble())
                    .put("pressure", event.pressure.toDouble())
                    .put("pointer", event.pointer)
                output.write(json.toString())
                output.newLine()
                output.flush()
            } catch (_: Exception) {
                closeConnection()
            }
        }
    }

    fun disconnect() {
        executor.execute { closeConnection() }
    }

    private fun closeConnection() {
        try { writer?.close() } catch (_: Exception) {}
        try { socket?.close() } catch (_: Exception) {}
        writer = null
        socket = null
    }
}
