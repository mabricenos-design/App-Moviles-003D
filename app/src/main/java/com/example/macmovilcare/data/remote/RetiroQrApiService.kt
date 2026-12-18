package com.example.macmovilcare.data.remote

import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.net.URLEncoder
import java.nio.charset.StandardCharsets
import java.security.MessageDigest
import java.util.concurrent.TimeUnit

object RetiroQrApiService {

    private const val QR_IMAGE_API = "https://quickchart.io/qr"
    private const val CLOUD_CHANNEL_BASE = "https://ntfy.sh/mcmovilcare_sync_orden_"
    private const val TOKEN_PREFIX = "MCMOVIL2026-"
    private val ORDEN_ID_REGEX = Regex("^[A-Za-z0-9_-]+$")

    private val client = OkHttpClient.Builder()
        .connectTimeout(10, TimeUnit.SECONDS)
        .readTimeout(10, TimeUnit.SECONDS)
        .writeTimeout(10, TimeUnit.SECONDS)
        .build()

    data class TicketRetiroRemoto(
        val ordenId: String,
        val tokenRetiro: String,
        val aprobadoPorCliente: Boolean,
        val retiradoConfirmado: Boolean
    )

    fun generarTokenParaOrden(ordenId: String): String {
        val digest = MessageDigest.getInstance("SHA-256")
            .digest("$TOKEN_PREFIX${ordenId.trim()}".toByteArray(StandardCharsets.UTF_8))
        return digest.take(4).joinToString("") { "%02X".format(it) }
    }

    fun construirUrlImagenQr(
        ordenId: String,
        tokenRetiro: String = generarTokenParaOrden(ordenId)
    ): String {
        val payload = "MCMOVIL|$ordenId|$tokenRetiro"
        val encoded = URLEncoder.encode(payload, StandardCharsets.UTF_8.name())
        return "$QR_IMAGE_API?text=$encoded&size=350&margin=2&dark=0f2624&light=ffffff"
    }

    private fun esOrdenIdValido(ordenId: String): Boolean =
        ORDEN_ID_REGEX.matches(ordenId)

    fun registrarAprobacionYGenerarTicket(ordenId: String): TicketRetiroRemoto {
        val idLimpio = ordenId.trim()
        val tokenUnico = generarTokenParaOrden(idLimpio)

        if (esOrdenIdValido(idLimpio)) {
            try {
                val json = JSONObject().apply {
                    put("ordenId", idLimpio)
                    put("tokenRetiro", tokenUnico)
                    put("aprobadoPorCliente", true)
                    put("retiradoConfirmado", false)
                }

                val body = json.toString().toRequestBody("text/plain; charset=utf-8".toMediaType())
                val request = Request.Builder()
                    .url("$CLOUD_CHANNEL_BASE$idLimpio")
                    .post(body)
                    .build()

                client.newCall(request).execute().use { response ->
                    if (!response.isSuccessful) {
                        System.err.println("Error publicando QR en ntfy: HTTP ${response.code}")
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }

        return TicketRetiroRemoto(
            ordenId = idLimpio,
            tokenRetiro = tokenUnico,
            aprobadoPorCliente = true,
            retiradoConfirmado = false
        )
    }

    fun consultarTicketRemoto(ordenId: String): TicketRetiroRemoto? {
        val idLimpio = ordenId.trim()
        if (!esOrdenIdValido(idLimpio)) return null

        return try {
            val request = Request.Builder()
                .url("$CLOUD_CHANNEL_BASE$idLimpio/json?poll=1&since=all")
                .get()
                .build()

            client.newCall(request).execute().use { response ->
                if (!response.isSuccessful) return null
                val lineas = response.body?.string()?.trim()?.lines() ?: return null
                var ultimoTicket: TicketRetiroRemoto? = null

                for (linea in lineas) {
                    if (linea.isBlank()) continue
                    runCatching {
                        val envelope = JSONObject(linea)
                        val mensaje = envelope.optString("message", "")
                        if (mensaje.startsWith("{")) {
                            val data = JSONObject(mensaje)
                            ultimoTicket = TicketRetiroRemoto(
                                ordenId = data.optString("ordenId", idLimpio),
                                tokenRetiro = data.optString("tokenRetiro", generarTokenParaOrden(idLimpio)),
                                aprobadoPorCliente = data.optBoolean("aprobadoPorCliente", true),
                                retiradoConfirmado = data.optBoolean("retiradoConfirmado", false)
                            )
                        }
                    }
                }
                ultimoTicket
            }
        } catch (e: Exception) {
            e.printStackTrace()
            null
        }
    }

    fun validarYConfirmarRetiroPorQr(qrLeido: String): Result<String> {
        return try {
            val partes = qrLeido.trim().split("|")
            if (partes.size != 3 || partes[0] != "MCMOVIL") {
                return Result.failure(Exception("Código QR no pertenece a MCmovil Care."))
            }

            val ordenId = partes[1].trim()
            val tokenEscaneado = partes[2].trim().uppercase()

            if (!esOrdenIdValido(ordenId) || tokenEscaneado.isBlank()) {
                return Result.failure(Exception("Formato de orden o token inválido en el QR."))
            }

            val tokenEsperado = generarTokenParaOrden(ordenId)
            if (tokenEscaneado != tokenEsperado) {
                return Result.failure(Exception("Token de seguridad inválido para la Orden #$ordenId."))
            }

            val ticketNube = consultarTicketRemoto(ordenId)
            if (ticketNube != null) {
                if (ticketNube.tokenRetiro.uppercase() != tokenEscaneado) {
                    return Result.failure(Exception("El token no coincide con el registro remoto de la Orden #$ordenId."))
                }
                if (ticketNube.retiradoConfirmado) {
                    return Result.failure(Exception("Este QR ya fue utilizado para retirar la Orden #$ordenId."))
                }
            }

            val jsonConfirmado = JSONObject().apply {
                put("ordenId", ordenId)
                put("tokenRetiro", tokenEscaneado)
                put("aprobadoPorCliente", true)
                put("retiradoConfirmado", true)
            }

            val body = jsonConfirmado.toString().toRequestBody("text/plain; charset=utf-8".toMediaType())
            val request = Request.Builder()
                .url("$CLOUD_CHANNEL_BASE$ordenId")
                .post(body)
                .build()

            client.newCall(request).execute().use { response ->
                if (!response.isSuccessful) {
                    return Result.failure(
                        Exception("No se pudo confirmar el retiro en la nube (HTTP ${response.code}).")
                    )
                }
            }

            Result.success(ordenId)
        } catch (e: Exception) {
            Result.failure(Exception("Error al validar QR: ${e.message}"))
        }
    }
}