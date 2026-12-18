package com.example.macmovilcare.viewmodel

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.example.macmovilcare.data.local.AppDatabase
import com.example.macmovilcare.data.local.entity.OrdenEntity
import com.example.macmovilcare.data.remote.RetrofitClient
import com.example.macmovilcare.data.repository.MCmovilRepository
import com.example.macmovilcare.model.SolicitudErrores
import com.example.macmovilcare.model.SolicitudUiState
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.UUID

class SolicitudViewModel(application: Application) : AndroidViewModel(application) {

    private val repository: MCmovilRepository by lazy {
        val dao = AppDatabase.getDatabase(getApplication()).ordenDao()
        MCmovilRepository(ordenDao = dao, apiService = RetrofitClient.apiService)
    }

    private val _uiState = MutableStateFlow(SolicitudUiState())
    val uiState: StateFlow<SolicitudUiState> = _uiState.asStateFlow()

    fun onEquipoIdChange(nuevoEquipoId: String) {
        _uiState.update {
            it.copy(
                equipoId = nuevoEquipoId,
                mensajeExito = null,
                errores = it.errores.copy(equipoId = null)
            )
        }
    }

    fun onDescripcionChange(nuevaDescripcion: String) {
        _uiState.update {
            it.copy(
                descripcionProblema = nuevaDescripcion,
                mensajeExito = null,
                errores = it.errores.copy(descripcionProblema = null)
            )
        }
    }

    fun limpiarFormulario() {
        _uiState.value = SolicitudUiState()
    }

    fun enviarSolicitud(
        token: String = "token-academico-simulacion",
        clienteId: String = "CLI-01",
        onExito: (String, String) -> Unit = { _, _ -> }
    ) {
        val equipoId = _uiState.value.equipoId.trim()
        val descripcion = _uiState.value.descripcionProblema.trim()

        val errorEquipo = if (equipoId.isBlank()) "Debe ingresar el ID o N° de serie del equipo" else null
        val errorDescripcion = if (descripcion.isBlank()) "Debe detallar el problema reportado" else null

        if (errorEquipo != null || errorDescripcion != null) {
            _uiState.update {
                it.copy(
                    errores = SolicitudErrores(
                        equipoId = errorEquipo,
                        descripcionProblema = errorDescripcion
                    )
                )
            }
            return
        }

        viewModelScope.launch {
            _uiState.update { it.copy(cargando = true, mensajeExito = null) }
            try {
                val exitoRemoto = withContext(Dispatchers.IO) {
                    val enviado = repository.enviarNuevaSolicitud(
                        token = token,
                        equipoId = equipoId,
                        descripcionProblema = descripcion,
                        clienteId = clienteId
                    )
                    if (!enviado) {
                        val nuevoId = UUID.randomUUID().toString().replace("-", "").take(6).uppercase()
                        val fechaActual = SimpleDateFormat("dd-MM-yyyy", Locale.getDefault()).format(Date())
                        repository.guardarOrdenLocal(
                            OrdenEntity(
                                id = nuevoId,
                                equipoId = equipoId,
                                clienteId = clienteId,
                                fechaIngreso = fechaActual,
                                estado = "INGRESADO",
                                diagnostico = descripcion
                            )
                        )
                    }
                    enviado
                }

                _uiState.update {
                    it.copy(
                        equipoId = "",
                        descripcionProblema = "",
                        mensajeExito = if (exitoRemoto) {
                            "Solicitud enviada y sincronizada con taller."
                        } else {
                            "Sin conexión: solicitud guardada localmente en el equipo."
                        }
                    )
                }
                onExito(equipoId, descripcion)
            } finally {
                _uiState.update { it.copy(cargando = false) }
            }
        }
    }
}