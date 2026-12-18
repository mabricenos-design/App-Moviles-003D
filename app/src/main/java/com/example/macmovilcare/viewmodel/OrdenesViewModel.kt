package com.example.macmovilcare.viewmodel

import android.app.Application
import android.content.Context
import android.net.ConnectivityManager
import android.net.Network
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.example.macmovilcare.data.local.AppDatabase
import com.example.macmovilcare.data.local.entity.OrdenEntity
import com.example.macmovilcare.data.remote.RetiroQrApiService
import com.example.macmovilcare.data.remote.RetrofitClient
import com.example.macmovilcare.data.remote.RetrofitIndicadoresClient
import com.example.macmovilcare.data.repository.MCmovilRepository
import com.example.macmovilcare.data.repository.ResultadoRemoto
import com.example.macmovilcare.model.Cotizacion
import com.example.macmovilcare.model.EstadoOrden
import com.example.macmovilcare.model.Evidencia
import com.example.macmovilcare.model.OrdenTrabajo
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.io.File
import java.net.URI
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicBoolean

typealias MapaQrOrdenes = Map<String, String>

class OrdenesViewModel(
    application: Application,
    private val repositoryOverride: MCmovilRepository? = null
) : AndroidViewModel(application) {

    constructor(application: Application) : this(application, null)

    private val repository: MCmovilRepository by lazy {
        repositoryOverride ?: MCmovilRepository(
            ordenDao = AppDatabase.getDatabase(getApplication()).ordenDao(),
            apiService = RetrofitClient.apiService
        )
    }

    private val prefs = application.getSharedPreferences("mcmovil_cache", Context.MODE_PRIVATE)
    private val gson = Gson()
    private val semillaEvaluada = AtomicBoolean(false)

    @Volatile
    private var tokenSesion: String? = null

    private val _ordenes = MutableStateFlow<List<OrdenTrabajo>>(emptyList())
    val ordenes: StateFlow<List<OrdenTrabajo>> = _ordenes.asStateFlow()

    private val _ordenSeleccionada = MutableStateFlow<OrdenTrabajo?>(null)
    val ordenSeleccionada: StateFlow<OrdenTrabajo?> = _ordenSeleccionada.asStateFlow()

    private val _notificacionTecnico = MutableStateFlow<String?>(null)
    val notificacionTecnico: StateFlow<String?> = _notificacionTecnico.asStateFlow()

    private val _valorDolar = MutableStateFlow<Double>(
        prefs.getFloat("ultimo_dolar", 950.0f).toDouble()
    )
    val valorDolar: StateFlow<Double> = _valorDolar.asStateFlow()

    private val _urlsQrPorOrden = MutableStateFlow<MapaQrOrdenes>(emptyMap())
    val urlsQrPorOrden: StateFlow<MapaQrOrdenes> = _urlsQrPorOrden.asStateFlow()

    private val _resultadoEscaneoQr = MutableStateFlow<String?>(null)
    val resultadoEscaneoQr: StateFlow<String?> = _resultadoEscaneoQr.asStateFlow()

    private val cotizacionesMap = ConcurrentHashMap<String, Cotizacion>()
    private val evidenciasMap = ConcurrentHashMap<String, List<Evidencia>>()

    private val connectivityManager =
        application.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
    private val networkCallback = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) {
            cargarValorDolar()
        }
    }

    init {
        cargarEvidenciasDesdePreferencias()
        sincronizarYObservarOrdenes()
        cargarValorDolar()
        try {
            connectivityManager.registerDefaultNetworkCallback(networkCallback)
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }

    fun actualizarToken(token: String?) {
        tokenSesion = token?.takeIf { it.isNotBlank() }
    }

    fun sincronizarDesdeServidor() {
        viewModelScope.launch(Dispatchers.IO) {
            runCatching { repository.sincronizarOrdenes() }
        }
    }

    private fun mensajeErrorHttp(accion: String, code: Int, detalle: String): String {
        return if (code == 401) {
            "Sesión expirada. Vuelve a iniciar sesión."
        } else {
            "No se pudo $accion: $detalle"
        }
    }

    private fun cargarEvidenciasDesdePreferencias() {
        runCatching {
            val json = prefs.getString(KEY_EVIDENCIAS_JSON, null)
            if (!json.isNullOrBlank()) {
                val listaTipo = TypeToken.getParameterized(List::class.java, Evidencia::class.java).type
                val tipo = TypeToken.getParameterized(Map::class.java, String::class.java, listaTipo).type
                val recuperadas: Map<String, List<Evidencia?>>? = gson.fromJson(json, tipo)
                recuperadas?.forEach { (ordenId, lista) ->
                    val limpias = lista.filterNotNull()
                    if (limpias.isNotEmpty()) {
                        evidenciasMap[ordenId] = limpias
                    }
                }
            }
        }
    }

    private fun persistirEvidencias() {
        runCatching {
            val snapshot = HashMap<String, List<Evidencia>>()
            evidenciasMap.forEach { (k, v) -> snapshot[k] = v.toList() }
            prefs.edit().putString(KEY_EVIDENCIAS_JSON, gson.toJson(snapshot)).apply()
        }
    }

    private fun borrarArchivosLocales(evidencias: List<Evidencia>) {
        val dirEvidencias = runCatching {
            File(getApplication<Application>().filesDir, "evidencias").canonicalPath
        }.getOrNull() ?: return

        evidencias.forEach { ev ->
            runCatching {
                if (ev.urlImagenOPathLocal.startsWith("file://")) {
                    val path = URI(ev.urlImagenOPathLocal).path ?: return@runCatching
                    val archivo = File(path)
                    if (archivo.canonicalPath.startsWith(dirEvidencias) && archivo.exists()) {
                        archivo.delete()
                    }
                }
            }
        }
    }

    private fun estadoTieneQr(estado: EstadoOrden): Boolean = when (estado) {
        EstadoOrden.APROBADO,
        EstadoOrden.EN_REPARACION,
        EstadoOrden.LISTO_PARA_ENTREGA,
        EstadoOrden.ENTREGADO -> true
        else -> false
    }

    private suspend fun insertarSemillasIniciales() {
        repository.guardarOrdenLocal(
            OrdenEntity(
                id = "101",
                equipoId = "EQ-550",
                clienteId = "CLI-01",
                fechaIngreso = "10-10-2026",
                estado = "COTIZADO_PENDIENTE",
                diagnostico = "Falla en la tarjeta de video y suciedad interna.",
                montoCotizacion = 45000.0,
                detalleCotizacion = "Limpieza profunda + cambio de componente electrónico"
            )
        )
        repository.guardarOrdenLocal(
            OrdenEntity(
                id = "102",
                equipoId = "EQ-720",
                clienteId = "CLI-01",
                fechaIngreso = "14-10-2026",
                estado = "EN_REPARACION",
                diagnostico = "Mantención preventiva y cambio de batería."
            )
        )
    }

    private fun estadoAutorizacionSegunOrden(estadoOrden: EstadoOrden): String {
        return when (estadoOrden) {
            EstadoOrden.APROBADO,
            EstadoOrden.EN_REPARACION,
            EstadoOrden.LISTO_PARA_ENTREGA,
            EstadoOrden.ENTREGADO -> "APROBADO"
            EstadoOrden.RECHAZADO -> "RECHAZADO"
            else -> "PENDIENTE"
        }
    }

    private fun sincronizarYObservarOrdenes() {
        val syncJob = viewModelScope.launch(Dispatchers.IO) {
            runCatching { repository.sincronizarOrdenes() }
        }

        viewModelScope.launch(Dispatchers.IO) {
            try {
                repository.todasLasOrdenes.collect { entidades ->
                    val listaFinal = if (entidades.isEmpty()) {
                        val debeEvaluarSemilla = semillaEvaluada.compareAndSet(false, true)
                        if (debeEvaluarSemilla && !prefs.getBoolean(KEY_SEMILLAS_INSERTADAS, false)) {
                            syncJob.join()
                            prefs.edit().putBoolean(KEY_SEMILLAS_INSERTADAS, true).apply()
                            val actualesTrasSync = repository.todasLasOrdenes.first()
                            if (actualesTrasSync.isEmpty()) {
                                insertarSemillasIniciales()
                                return@collect
                            }
                            actualesTrasSync
                        } else {
                            emptyList()
                        }
                    } else {
                        if (semillaEvaluada.compareAndSet(false, true) &&
                            !prefs.getBoolean(KEY_SEMILLAS_INSERTADAS, false)
                        ) {
                            prefs.edit().putBoolean(KEY_SEMILLAS_INSERTADAS, true).apply()
                        }
                        entidades
                    }

                    val listaMapeada = listaFinal.map { entidad ->
                        val estadoOrden = runCatching {
                            EstadoOrden.valueOf(entidad.estado.uppercase(Locale.ROOT))
                        }.getOrDefault(EstadoOrden.INGRESADO)

                        if (estadoTieneQr(estadoOrden)) {
                            _urlsQrPorOrden.update { actual ->
                                if (actual.containsKey(entidad.id)) {
                                    actual
                                } else {
                                    actual + (entidad.id to RetiroQrApiService.construirUrlImagenQr(entidad.id))
                                }
                            }
                        } else {
                            _urlsQrPorOrden.update { actual ->
                                if (actual.containsKey(entidad.id)) actual - entidad.id else actual
                            }
                        }

                        val cotizacionBase = cotizacionesMap[entidad.id]
                            ?: entidad.montoCotizacion?.takeIf { it > 0.0 }?.let { monto ->
                                Cotizacion(
                                    id = "COT-${entidad.id}",
                                    montoTotal = monto,
                                    detalleServicios = entidad.detalleCotizacion ?: "Servicio técnico",
                                    requiereAutorizacion = true,
                                    estadoAutorizacion = "PENDIENTE"
                                )
                            }

                        val cotizacionSincronizada = cotizacionBase?.let { cot ->
                            val montoFinal = entidad.montoCotizacion?.takeIf { it > 0.0 } ?: cot.montoTotal
                            val detalleFinal = entidad.detalleCotizacion?.takeIf { it.isNotBlank() } ?: cot.detalleServicios
                            cot.copy(
                                montoTotal = montoFinal,
                                detalleServicios = detalleFinal,
                                estadoAutorizacion = estadoAutorizacionSegunOrden(estadoOrden)
                            )
                        }

                        OrdenTrabajo(
                            id = entidad.id,
                            equipoId = entidad.equipoId,
                            clienteId = entidad.clienteId,
                            fechaIngreso = entidad.fechaIngreso,
                            estado = estadoOrden,
                            diagnostico = entidad.diagnostico,
                            cotizacion = cotizacionSincronizada,
                            evidencias = evidenciasMap[entidad.id] ?: emptyList()
                        )
                    }

                    _ordenes.value = listaMapeada
                    _ordenSeleccionada.update { actual ->
                        actual?.let { sel -> listaMapeada.find { it.id == sel.id } }
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    fun seleccionarOrden(ordenId: String) {
        val encontrada = _ordenes.value.find { it.id == ordenId }
        _ordenSeleccionada.value = encontrada

        if (encontrada != null && estadoTieneQr(encontrada.estado)) {
            val urlQr = RetiroQrApiService.construirUrlImagenQr(ordenId)
            _urlsQrPorOrden.update { it + (ordenId to urlQr) }
        }

        sincronizarQrDesdeNube(ordenId)
    }

    fun sincronizarQrDesdeNube(ordenId: String) {
        viewModelScope.launch(Dispatchers.IO) {
            val ticket = RetiroQrApiService.consultarTicketRemoto(ordenId)
            if (ticket != null && ticket.aprobadoPorCliente) {
                val urlQr = RetiroQrApiService.construirUrlImagenQr(ordenId, ticket.tokenRetiro)
                _urlsQrPorOrden.update { it + (ordenId to urlQr) }
                if (ticket.retiradoConfirmado) {
                    repository.actualizarEstadoOrden(ordenId, EstadoOrden.ENTREGADO.name)
                }
            }
        }
    }

    fun responderCotizacion(ordenId: String, aprobada: Boolean) {
        val token = tokenSesion ?: run {
            _notificacionTecnico.value = "Sesión expirada. Vuelve a iniciar sesión."
            return
        }

        val nuevoEstado = if (aprobada) "APROBADO" else "RECHAZADO"
        val cotizacionPrevia = synchronized(cotizacionesMap) {
            val previa = cotizacionesMap[ordenId]
            previa?.let { cot ->
                cotizacionesMap[ordenId] = cot.copy(estadoAutorizacion = nuevoEstado)
            }
            previa
        }
        val qrPrevio = _urlsQrPorOrden.value[ordenId]

        if (aprobada) {
            val urlQrInmediata = RetiroQrApiService.construirUrlImagenQr(ordenId)
            _urlsQrPorOrden.update { it + (ordenId to urlQrInmediata) }
        } else {
            _urlsQrPorOrden.update { it - ordenId }
        }

        viewModelScope.launch(Dispatchers.IO) {
            val resultado = repository.responderCotizacionRemotaResultado(
                token = token,
                ordenId = ordenId,
                nuevoEstado = nuevoEstado
            )
            when (resultado) {
                is ResultadoRemoto.Exito -> {
                    if (aprobada) {
                        val ticket = RetiroQrApiService.registrarAprobacionYGenerarTicket(ordenId)
                        val urlQr = RetiroQrApiService.construirUrlImagenQr(ordenId, ticket.tokenRetiro)
                        _urlsQrPorOrden.update { it + (ordenId to urlQr) }
                    }
                }
                is ResultadoRemoto.SinConexion -> {
                    repository.actualizarEstadoOrden(ordenId, nuevoEstado)
                    if (aprobada) {
                        val ticket = RetiroQrApiService.registrarAprobacionYGenerarTicket(ordenId)
                        val urlQr = RetiroQrApiService.construirUrlImagenQr(ordenId, ticket.tokenRetiro)
                        _urlsQrPorOrden.update { it + (ordenId to urlQr) }
                    }
                }
                is ResultadoRemoto.ErrorHttp -> {
                    synchronized(cotizacionesMap) {
                        if (cotizacionPrevia != null) {
                            cotizacionesMap[ordenId] = cotizacionPrevia
                        } else {
                            cotizacionesMap.remove(ordenId)
                        }
                    }
                    _urlsQrPorOrden.update { actual ->
                        if (qrPrevio != null) actual + (ordenId to qrPrevio) else actual - ordenId
                    }
                    _notificacionTecnico.value = mensajeErrorHttp(
                        accion = "responder la cotización",
                        code = resultado.code,
                        detalle = resultado.detalle
                    )
                }
            }
        }
    }

    fun procesarQrEscaneadoPorTecnico(qrContenido: String) {
        val partes = qrContenido.trim().split("|")
        if (partes.size == 3 && partes[0] == "MCMOVIL") {
            val idQr = partes[1].trim()
            val ordenLocal = _ordenes.value.find { it.id == idQr }
            if (ordenLocal?.estado == EstadoOrden.ENTREGADO) {
                _resultadoEscaneoQr.value =
                    "Error: Este QR ya fue utilizado para retirar la Orden #$idQr."
                return
            }
        }

        viewModelScope.launch(Dispatchers.IO) {
            val resultado = RetiroQrApiService.validarYConfirmarRetiroPorQr(qrContenido)
            resultado.onSuccess { ordenIdConfirmada ->
                val token = tokenSesion
                if (token != null) {
                    val remoto = repository.responderCotizacionRemotaResultado(
                        token = token,
                        ordenId = ordenIdConfirmada,
                        nuevoEstado = EstadoOrden.ENTREGADO.name
                    )
                    when (remoto) {
                        is ResultadoRemoto.Exito -> Unit
                        is ResultadoRemoto.SinConexion -> {
                            repository.actualizarEstadoOrden(ordenIdConfirmada, EstadoOrden.ENTREGADO.name)
                        }
                        is ResultadoRemoto.ErrorHttp -> {
                            if (remoto.code == 401) {
                                _resultadoEscaneoQr.value = "Error: Sesión expirada. Vuelve a iniciar sesión."
                                return@onSuccess
                            }
                            repository.actualizarEstadoOrden(ordenIdConfirmada, EstadoOrden.ENTREGADO.name)
                        }
                    }
                } else {
                    repository.actualizarEstadoOrden(ordenIdConfirmada, EstadoOrden.ENTREGADO.name)
                }
                _resultadoEscaneoQr.value =
                    "Retiro aprobado con éxito para Orden #$ordenIdConfirmada (Estado: ENTREGADO)."
            }.onFailure { error ->
                _resultadoEscaneoQr.value = "Error: ${error.message}"
            }
        }
    }

    fun limpiarResultadoEscaneoQr() {
        _resultadoEscaneoQr.value = null
    }

    fun eliminarOrden(ordenId: String) {
        val token = tokenSesion ?: run {
            _notificacionTecnico.value = "Sesión expirada. Vuelve a iniciar sesión."
            return
        }

        viewModelScope.launch(Dispatchers.IO) {
            val resultado = repository.eliminarOrdenResultado(token = token, ordenId = ordenId)
            val debeLimpiarLocal = resultado is ResultadoRemoto.Exito ||
                    resultado is ResultadoRemoto.SinConexion ||
                    (resultado is ResultadoRemoto.ErrorHttp && resultado.code == 404)

            if (debeLimpiarLocal) {
                val sigueEnRoom = runCatching {
                    repository.todasLasOrdenes.first().any { it.id == ordenId }
                }.getOrDefault(false)

                if (!sigueEnRoom) {
                    cotizacionesMap.remove(ordenId)
                    val evidenciasEliminadas = evidenciasMap.remove(ordenId)
                    if (evidenciasEliminadas != null) {
                        borrarArchivosLocales(evidenciasEliminadas)
                        persistirEvidencias()
                    }
                    _urlsQrPorOrden.update { it - ordenId }
                    _ordenSeleccionada.update { actual ->
                        if (actual?.id == ordenId) null else actual
                    }
                }
            } else if (resultado is ResultadoRemoto.ErrorHttp) {
                _notificacionTecnico.value = mensajeErrorHttp(
                    accion = "eliminar la orden",
                    code = resultado.code,
                    detalle = resultado.detalle
                )
            }
        }
    }

    fun cambiarEstadoOrdenAdmin(ordenId: String, nuevoEstado: EstadoOrden) {
        val token = tokenSesion ?: run {
            _notificacionTecnico.value = "Sesión expirada. Vuelve a iniciar sesión."
            return
        }

        val qrPrevio = _urlsQrPorOrden.value[ordenId]
        if (!estadoTieneQr(nuevoEstado)) {
            _urlsQrPorOrden.update { it - ordenId }
        }

        viewModelScope.launch(Dispatchers.IO) {
            val resultado = repository.responderCotizacionRemotaResultado(
                token = token,
                ordenId = ordenId,
                nuevoEstado = nuevoEstado.name
            )
            when (resultado) {
                is ResultadoRemoto.Exito -> Unit
                is ResultadoRemoto.SinConexion -> {
                    repository.actualizarEstadoOrden(ordenId, nuevoEstado.name)
                }
                is ResultadoRemoto.ErrorHttp -> {
                    if (qrPrevio != null) {
                        _urlsQrPorOrden.update { it + (ordenId to qrPrevio) }
                    }
                    _notificacionTecnico.value = mensajeErrorHttp(
                        accion = "cambiar el estado",
                        code = resultado.code,
                        detalle = resultado.detalle
                    )
                }
            }
        }
    }

    fun dispararNotificacionNuevaSolicitud(equipoId: String, descripcion: String) {
        _notificacionTecnico.value = "Nueva solicitud recibida para equipo $equipoId: $descripcion"
    }

    fun limpiarNotificacion() {
        _notificacionTecnico.value = null
    }

    fun responderSolicitudComoTecnico(
        ordenId: String,
        diagnostico: String,
        monto: Double,
        detalles: String,
        uriFoto: String? = null
    ) {
        val token = tokenSesion ?: run {
            _notificacionTecnico.value = "Sesión expirada. Vuelve a iniciar sesión."
            return
        }

        val cotizacionPrevia = synchronized(cotizacionesMap) {
            val previa = cotizacionesMap[ordenId]
            cotizacionesMap[ordenId] = Cotizacion(
                id = "COT-$ordenId",
                montoTotal = monto,
                detalleServicios = detalles,
                requiereAutorizacion = true,
                estadoAutorizacion = "PENDIENTE"
            )
            previa
        }

        if (!uriFoto.isNullOrBlank()) {
            val nuevaEvidencia = Evidencia(
                id = "EV-${System.currentTimeMillis()}",
                ordenId = ordenId,
                urlImagenOPathLocal = uriFoto,
                descripcion = "Evidencia técnica adjunta",
                fechaRegistro = SimpleDateFormat("dd-MM-yyyy", Locale.getDefault()).format(Date())
            )
            val listaActualizada = synchronized(evidenciasMap) {
                val listaActual = evidenciasMap[ordenId]?.toMutableList() ?: mutableListOf()
                listaActual.add(nuevaEvidencia)
                evidenciasMap[ordenId] = listaActual
                persistirEvidencias()
                listaActual.toList()
            }
            _ordenes.update { lista ->
                lista.map { orden ->
                    if (orden.id == ordenId) orden.copy(evidencias = listaActualizada) else orden
                }
            }
            _ordenSeleccionada.update { actual ->
                if (actual?.id == ordenId) actual.copy(evidencias = listaActualizada) else actual
            }
        }

        viewModelScope.launch(Dispatchers.IO) {
            val resultado = repository.enviarCotizacionTecnicoResultado(
                token = token,
                ordenId = ordenId,
                diagnostico = diagnostico,
                montoTotal = monto,
                detallesServicios = detalles
            )
            when (resultado) {
                is ResultadoRemoto.Exito -> Unit
                is ResultadoRemoto.SinConexion -> {
                    val actual = _ordenes.value.find { it.id == ordenId }
                    if (actual != null) {
                        repository.guardarOrdenLocal(
                            OrdenEntity(
                                id = actual.id,
                                equipoId = actual.equipoId,
                                clienteId = actual.clienteId,
                                fechaIngreso = actual.fechaIngreso,
                                estado = "COTIZADO_PENDIENTE",
                                diagnostico = diagnostico,
                                montoCotizacion = monto,
                                detalleCotizacion = detalles
                            )
                        )
                    }
                }
                is ResultadoRemoto.ErrorHttp -> {
                    synchronized(cotizacionesMap) {
                        if (cotizacionPrevia != null) {
                            cotizacionesMap[ordenId] = cotizacionPrevia
                        } else {
                            cotizacionesMap.remove(ordenId)
                        }
                    }
                    _notificacionTecnico.value = mensajeErrorHttp(
                        accion = "enviar la cotización",
                        code = resultado.code,
                        detalle = resultado.detalle
                    )
                }
            }
        }
    }

    fun cargarValorDolar() {
        viewModelScope.launch(Dispatchers.IO) {
            try {
                val response = RetrofitIndicadoresClient.apiService.obtenerIndicadores()
                val nuevoValor = response.dolar.valor
                _valorDolar.value = nuevoValor
                prefs.edit().putFloat("ultimo_dolar", nuevoValor.toFloat()).apply()
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    override fun onCleared() {
        super.onCleared()
        try {
            connectivityManager.unregisterNetworkCallback(networkCallback)
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }

    private companion object {
        const val KEY_SEMILLAS_INSERTADAS = "semillas_insertadas"
        const val KEY_EVIDENCIAS_JSON = "evidencias_por_orden_json"
    }
}