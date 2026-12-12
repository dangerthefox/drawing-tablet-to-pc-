package com.dangerthefox.drawingtablet

import org.json.JSONObject
import java.io.BufferedWriter
import java.io.OutputStreamWriter
import java.net.InetSocketAddress
import java.net.Socket
import java.util.ArrayDeque
import java.util.concurrent.Executors

/**
 * Sends touch data on one dedicated writer thread.
 *
 * Move events are coalesced: if the network is briefly slower than the touch
 * sampling rate, only the newest pending position is retained. Down/up/cancel
 * events are preserved so strokes do not get stuck.
 */
class NetworkClient {
    private val connectionExecutor = Executors.newSingleThreadExecutor()
    private val queueLock = Object()
    private val pending = ArrayDeque<TouchEventData>()
    @Volatile private var socket: Socket? = null
    @Volatile private var writer: BufferedWriter? = null
    @Volatile private var connected = false

    fun connect(host: String, port: Int, callback: (Boolean, String) -> Unit) {
        connectionExecutor.execute {
            try {
                closeConnection()
                val candidate = Socket()
                candidate.tcpNoDelay = true
                candidate.connect(InetSocketAddress(host, port), 4000)
                socket = candidate
                writer = BufferedWriter(OutputStreamWriter(candidate.getOutputStream(), Charsets.UTF_8))
                connected = true
                Thread({ writeLoop() }, "DrawingTablet-Sender").apply {
                    isDaemon = true
                    start()
                }
                callback(true, "$host:$port")
            } catch (error: Exception) {
                closeConnection()
                callback(false, error.message ?: "Unknown connection error")
            }
        }
    }

    fun sendTouch(event: TouchEventData) {
        if (!connected) return
        synchronized(queueLock) {
            if (!connected) return
            if (event.action == "move" && pending.isNotEmpty() && pending.peekLast().action == "move") {
                pending.removeLast()
            }

            // Bound memory and latency if the PC temporarily cannot keep up.
            if (pending.size >= 128) {
                val iterator = pending.iterator()
                var removed = false
                while (iterator.hasNext()) {
                    if (iterator.next().action == "move") {
                        iterator.remove()
                        removed = true
                        break
                    }
                }
                if (!removed && event.action == "move") return
            }
            pending.addLast(event)
            queueLock.notifyAll()
        }
    }

    private fun writeLoop() {
        while (connected) {
            val event = synchronized(queueLock) {
                while (connected && pending.isEmpty()) queueLock.wait()
                if (!connected) null else pending.pollFirst()
            } ?: return

            try {
                val output = writer ?: return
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
                return
            }
        }
    }

    fun disconnect() {
        connectionExecutor.execute { closeConnection() }
    }

    private fun closeConnection() {
        connected = false
        synchronized(queueLock) {
            pending.clear()
            queueLock.notifyAll()
        }
        try { writer?.close() } catch (_: Exception) {}
        try { socket?.close() } catch (_: Exception) {}
        writer = null
        socket = null
    }
}
