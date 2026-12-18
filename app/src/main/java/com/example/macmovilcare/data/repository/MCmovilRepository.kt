package com.example.macmovilcare.data.repository

import com.example.macmovilcare.data.local.dao.OrdenesDao
import com.example.macmovilcare.data.local.entity.OrdenEntity
import com.example.macmovilcare.data.remote.ApiService
import com.example.macmovilcare.data.remote.dto.*
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.Flow
import retrofit2.Response
import java.io.IOException

class MCmovilRepository(
    private val ordenDao: OrdenesDao,
    private val apiService: ApiService
) {

    val todasLasOrdenes: Flow<List<OrdenEntity>> = ordenDao.obtenerTodasLasOrdenes()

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

    suspend fun eliminarOrden(token: String, ordenId: String): Boolean {
        var eliminarLocal = false
        var exitoRemoto = false
        try {
            val response = apiService.eliminarOrden("Bearer $token", ordenId)
            exitoRemoto = response.isSuccessful
            eliminarLocal = response.isSuccessful || response.code() == 404
        } catch (e: CancellationException) {
            throw e
        } catch (e: IOException) {
            // Sin conexión: permite borrado local en modo offline
            eliminarLocal = true
        } catch (e: Exception) {
            e.printStackTrace()
            eliminarLocal = false
        }
        if (eliminarLocal) {
            ordenDao.eliminarOrden(ordenId)
        }
        return exitoRemoto
    }

    suspend fun login(correo: String, clave: String): Response<LoginResponse> {
        return apiService.login(LoginRequest(correo = correo, clave = clave))
    }

    suspend fun enviarNuevaSolicitud(
        token: String,
        equipoId: String,
        descripcionProblema: String,
        clienteId: String = "CLI-01"
    ): Boolean {
        return try {
            val fechaActual = java.text.SimpleDateFormat("dd-MM-yyyy", java.util.Locale.getDefault())
                .format(java.util.Date())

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
                true
            } else {
                false
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }

    suspend fun responderCotizacionRemota(
        token: String,
        ordenId: String,
        nuevoEstado: String
    ): Boolean {
        return try {
            val request = ActualizarEstadoRequest(nuevoEstado = nuevoEstado.uppercase())
            val response = apiService.actualizarEstadoOrden("Bearer $token", ordenId, request)

            if (response.isSuccessful) {
                val estadoConfirmado = response.body()?.estado
                    ?.uppercase()
                    ?.takeIf { it.isNotBlank() }
                    ?: nuevoEstado.uppercase()
                ordenDao.actualizarEstado(ordenId, estadoConfirmado)
                true
            } else {
                false
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }

    suspend fun enviarCotizacionTecnico(
        token: String,
        ordenId: String,
        diagnostico: String,
        montoTotal: Double,
        detallesServicios: String
    ): Boolean {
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
                true
            } else {
                false
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }
}