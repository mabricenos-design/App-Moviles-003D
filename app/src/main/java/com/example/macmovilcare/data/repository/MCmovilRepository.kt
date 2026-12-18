package com.example.macmovilcare.data.repository

import com.example.macmovilcare.data.local.dao.OrdenesDao
import com.example.macmovilcare.data.local.entity.OrdenEntity
import com.example.macmovilcare.data.remote.ApiService
import com.example.macmovilcare.data.remote.dto.*
import com.google.gson.Gson
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.Flow
import retrofit2.Response
import java.io.IOException
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

sealed class ResultadoRemoto {
    data object Exito : ResultadoRemoto()
    data object SinConexion : ResultadoRemoto()
    data class ErrorHttp(val code: Int, val detalle: String) : ResultadoRemoto()
}

class MCmovilRepository(
    private val ordenDao: OrdenesDao,
    private val apiService: ApiService
) {

    private val gson = Gson()

    private data class ErrorApiDto(
        val detail: String? = null,
        val mensaje: String? = null
    )

    val todasLasOrdenes: Flow<List<OrdenEntity>> = ordenDao.obtenerTodasLasOrdenes()

    private fun extraerDetalleError(response: Response<*>, fallback: String): String {
        val raw = runCatching { response.errorBody()?.string().orEmpty() }.getOrDefault("")
        if (raw.isBlank()) return fallback
        return runCatching {
            val dto = gson.fromJson(raw, ErrorApiDto::class.java)
            val detail = dto?.detail
            val mensaje = dto?.mensaje
            when {
                !detail.isNullOrBlank() -> detail
                !mensaje.isNullOrBlank() -> mensaje
                else -> fallback
            }
        }.getOrDefault(fallback)
    }

    private fun leerCodigo(response: Response<*>): Int =
        runCatching { response.code() }.getOrDefault(0)

    suspend fun sincronizarOrdenes() {
        try {
            val ordenesRemotas = apiService.obtenerOrdenes()
            val entidades = ordenesRemotas.map { dto ->
                OrdenEntity(
                    id = dto.id,
                    equipoId = dto.equipoId,
                    clienteId = dto.clienteId,
                    fechaIngreso = dto.fechaIngreso,
                    estado = dto.estado.uppercase(),
                    diagnostico = dto.diagnostico,
                    montoCotizacion = dto.montoTotal?.takeIf { it > 0.0 },
                    detalleCotizacion = dto.detalleServicios?.takeIf { it.isNotBlank() }
                )
            }
            ordenDao.insertarOrdenes(entidades)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }

    suspend fun guardarOrdenLocal(orden: OrdenEntity) {
        ordenDao.insertarOrden(orden)
    }

    suspend fun actualizarEstadoOrden(ordenId: String, nuevoEstado: String) {
        ordenDao.actualizarEstado(ordenId, nuevoEstado.uppercase())
    }

    suspend fun eliminarOrdenResultado(token: String, ordenId: String): ResultadoRemoto {
        return try {
            val response = apiService.eliminarOrden("Bearer $token", ordenId)
            val code = leerCodigo(response)
            when {
                response.isSuccessful -> {
                    ordenDao.eliminarOrden(ordenId)
                    ResultadoRemoto.Exito
                }
                code == 404 -> {
                    ordenDao.eliminarOrden(ordenId)
                    ResultadoRemoto.ErrorHttp(
                        code = 404,
                        detalle = extraerDetalleError(response, "Orden no encontrada en el servidor")
                    )
                }
                else -> ResultadoRemoto.ErrorHttp(
                    code = code,
                    detalle = extraerDetalleError(response, "No se pudo eliminar la orden")
                )
            }
        } catch (e: CancellationException) {
            throw e
        } catch (_: IOException) {
            // Sin conexión: permite borrado local en modo offline
            ordenDao.eliminarOrden(ordenId)
            ResultadoRemoto.SinConexion
        } catch (e: Exception) {
            e.printStackTrace()
            ResultadoRemoto.ErrorHttp(0, e.localizedMessage ?: "Error inesperado al eliminar")
        }
    }

    suspend fun eliminarOrden(token: String, ordenId: String): Boolean =
        eliminarOrdenResultado(token, ordenId) is ResultadoRemoto.Exito

    suspend fun login(correo: String, clave: String): Response<LoginResponse> {
        return apiService.login(LoginRequest(correo = correo, clave = clave))
    }

    suspend fun enviarNuevaSolicitudResultado(
        token: String,
        equipoId: String,
        descripcionProblema: String,
        clienteId: String = "CLI-01"
    ): ResultadoRemoto {
        return try {
            val fechaActual = SimpleDateFormat("dd-MM-yyyy", Locale.getDefault()).format(Date())
            val request = NuevaSolicitudRequest(
                equipoId = equipoId.trim(),
                clienteId = clienteId,
                fechaIngreso = fechaActual,
                estado = "INGRESADO",
                diagnostico = descripcionProblema.trim()
            )
            val response = apiService.crearSolicitud("Bearer $token", request)

            if (response.isSuccessful && response.body() != null) {
                val dto = response.body()!!
                ordenDao.insertarOrden(
                    OrdenEntity(
                        id = dto.id,
                        equipoId = dto.equipoId,
                        clienteId = dto.clienteId,
                        fechaIngreso = dto.fechaIngreso,
                        estado = dto.estado.uppercase(),
                        diagnostico = dto.diagnostico,
                        montoCotizacion = dto.montoTotal?.takeIf { it > 0.0 },
                        detalleCotizacion = dto.detalleServicios?.takeIf { it.isNotBlank() }
                    )
                )
                ResultadoRemoto.Exito
            } else {
                ResultadoRemoto.ErrorHttp(
                    code = leerCodigo(response),
                    detalle = extraerDetalleError(response, "No se pudo crear la solicitud")
                )
            }
        } catch (e: CancellationException) {
            throw e
        } catch (_: IOException) {
            ResultadoRemoto.SinConexion
        } catch (e: Exception) {
            e.printStackTrace()
            ResultadoRemoto.ErrorHttp(0, e.localizedMessage ?: "Error inesperado al enviar la solicitud")
        }
    }

    suspend fun enviarNuevaSolicitud(
        token: String,
        equipoId: String,
        descripcionProblema: String,
        clienteId: String = "CLI-01"
    ): Boolean = enviarNuevaSolicitudResultado(
        token = token,
        equipoId = equipoId,
        descripcionProblema = descripcionProblema,
        clienteId = clienteId
    ) is ResultadoRemoto.Exito

    suspend fun responderCotizacionRemotaResultado(
        token: String,
        ordenId: String,
        nuevoEstado: String
    ): ResultadoRemoto {
        return try {
            val request = ActualizarEstadoRequest(nuevoEstado = nuevoEstado.uppercase())
            val response = apiService.actualizarEstadoOrden("Bearer $token", ordenId, request)

            if (response.isSuccessful) {
                val estadoConfirmado = response.body()?.estado
                    ?.uppercase()
                    ?.takeIf { it.isNotBlank() }
                    ?: nuevoEstado.uppercase()
                ordenDao.actualizarEstado(ordenId, estadoConfirmado)
                ResultadoRemoto.Exito
            } else {
                ResultadoRemoto.ErrorHttp(
                    code = leerCodigo(response),
                    detalle = extraerDetalleError(response, "No se pudo actualizar el estado")
                )
            }
        } catch (e: CancellationException) {
            throw e
        } catch (_: IOException) {
            ResultadoRemoto.SinConexion
        } catch (e: Exception) {
            e.printStackTrace()
            ResultadoRemoto.ErrorHttp(0, e.localizedMessage ?: "Error inesperado al actualizar estado")
        }
    }

    suspend fun responderCotizacionRemota(
        token: String,
        ordenId: String,
        nuevoEstado: String
    ): Boolean = responderCotizacionRemotaResultado(
        token = token,
        ordenId = ordenId,
        nuevoEstado = nuevoEstado
    ) is ResultadoRemoto.Exito

    suspend fun enviarCotizacionTecnicoResultado(
        token: String,
        ordenId: String,
        diagnostico: String,
        montoTotal: Double,
        detallesServicios: String
    ): ResultadoRemoto {
        return try {
            val request = NuevaCotizacionRequest(
                diagnostico = diagnostico.trim(),
                montoTotal = montoTotal,
                detallesServicios = detallesServicios.trim()
            )
            val response = apiService.generarCotizacion("Bearer $token", ordenId, request)

            if (response.isSuccessful && response.body() != null) {
                val dto = response.body()!!
                ordenDao.insertarOrden(
                    OrdenEntity(
                        id = dto.id,
                        equipoId = dto.equipoId,
                        clienteId = dto.clienteId,
                        fechaIngreso = dto.fechaIngreso,
                        estado = dto.estado.uppercase(),
                        diagnostico = dto.diagnostico,
                        montoCotizacion = dto.montoTotal?.takeIf { it > 0.0 } ?: montoTotal,
                        detalleCotizacion = dto.detalleServicios?.takeIf { it.isNotBlank() } ?: detallesServicios.trim()
                    )
                )
                ResultadoRemoto.Exito
            } else {
                ResultadoRemoto.ErrorHttp(
                    code = leerCodigo(response),
                    detalle = extraerDetalleError(response, "No se pudo enviar la cotización")
                )
            }
        } catch (e: CancellationException) {
            throw e
        } catch (_: IOException) {
            ResultadoRemoto.SinConexion
        } catch (e: Exception) {
            e.printStackTrace()
            ResultadoRemoto.ErrorHttp(0, e.localizedMessage ?: "Error inesperado al enviar cotización")
        }
    }

    suspend fun enviarCotizacionTecnico(
        token: String,
        ordenId: String,
        diagnostico: String,
        montoTotal: Double,
        detallesServicios: String
    ): Boolean = enviarCotizacionTecnicoResultado(
        token = token,
        ordenId = ordenId,
        diagnostico = diagnostico,
        montoTotal = montoTotal,
        detallesServicios = detallesServicios
    ) is ResultadoRemoto.Exito
}