package com.dangerthefox.drawingtablet

import android.graphics.Bitmap
import android.graphics.BitmapFactory
import java.io.DataInputStream
import java.net.InetSocketAddress
import java.net.Socket
import kotlin.concurrent.thread

/** Receives length-prefixed JPEG frames from the Windows display streamer. */
class DisplayClient {
    @Volatile private var socket: Socket? = null
    @Volatile private var running = false

    fun connect(
        host: String,
        port: Int = 8766,
        onFrame: (Bitmap) -> Unit,
        onStatus: (String) -> Unit
    ) {
        disconnect()
        thread(name = "DrawingTablet-Display", isDaemon = true) {
            try {
                val connection = Socket()
                connection.tcpNoDelay = true
                connection.receiveBufferSize = 2 * 1024 * 1024
                connection.connect(InetSocketAddress(host, port), 5000)
                socket = connection
                running = true
                onStatus("Screen stream connected")
                val input = DataInputStream(connection.getInputStream())

                while (running) {
                    val frameSize = input.readInt()
                    if (frameSize !in 1..16_777_216) {
                        throw IllegalStateException("Invalid frame size: $frameSize")
                    }
                    val bytes = ByteArray(frameSize)
                    input.readFully(bytes)
                    val bitmap = BitmapFactory.decodeByteArray(bytes, 0, bytes.size)
                        ?: continue
                    onFrame(bitmap)
                }
            } catch (error: Exception) {
                if (running) onStatus("Screen stream stopped: ${error.message ?: "connection lost"}")
            } finally {
                running = false
                try { socket?.close() } catch (_: Exception) {}
                socket = null
            }
        }
    }

    fun disconnect() {
        running = false
        try { socket?.close() } catch (_: Exception) {}
        socket = null
    }
}
