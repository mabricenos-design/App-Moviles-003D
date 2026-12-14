package com.example.macmovilcare.viewmodel

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.macmovilcare.data.local.UserPreferences
import com.example.macmovilcare.model.LoginErrores
import com.example.macmovilcare.model.LoginUiState
import com.example.macmovilcare.model.RolUsuario
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch

class AuthViewModel(
    private val userPreferences: UserPreferences? = null
) : ViewModel() {

    private val _uiState = MutableStateFlow(LoginUiState())
    val uiState: StateFlow<LoginUiState> = _uiState.asStateFlow()

    // Estado del Rol del Usuario Activo (Por defecto CLIENTE para pruebas)
    private val _rolActivo = MutableStateFlow(RolUsuario.CLIENTE)
    val rolActivo: StateFlow<RolUsuario> = _rolActivo.asStateFlow()

    fun onCorreoChange(nuevoCorreo: String) {
        _uiState.update { estado ->
            estado.copy(
                correo = nuevoCorreo,
                errores = estado.errores.copy(correo = null)
            )
        }
    }

    fun onClaveChange(nuevaClave: String) {
        _uiState.update { estado ->
            estado.copy(
                clave = nuevaClave,
                errores = estado.errores.copy(clave = null)
            )
        }
    }

    // Permite seleccionar el rol de prueba manualmente
    fun seleccionarRolPrueba(rol: RolUsuario) {
        _rolActivo.value = rol
    }

    // Validación centralizada y desacoplada de la UI
    fun validarYEntrar(onLoginExitoso: (RolUsuario, String) -> Unit) {
        val correoLimpio = _uiState.value.correo.trim().lowercase()
        val claveLimpia = _uiState.value.clave.trim()

        if (!correoLimpio.contains("@") || correoLimpio.substringBefore("@").isBlank()) {
            _uiState.update {
                it.copy(errores = LoginErrores(correo = "Ingresa un nombre válido antes del @"))
            }
            return
        }

        val nombreCapitalizado = correoLimpio
            .substringBefore("@")
            .replaceFirstChar { it.uppercase() }

        val (rolValido, errorClave) = when {
            correoLimpio.endsWith("@cliente.com") ->
                if (claveLimpia == "cliente123") RolUsuario.CLIENTE to null
                else null to "Contraseña incorrecta para perfil Cliente"

            correoLimpio.endsWith("@tecnico.com") ->
                if (claveLimpia == "tecnico123") RolUsuario.TECNICO to null
                else null to "Contraseña incorrecta para perfil Técnico"

            correoLimpio.endsWith("@admin.com") ->
                if (claveLimpia == "admin123") RolUsuario.ADMINISTRADOR to null
                else null to "Contraseña incorrecta para perfil Admin"

            else -> null to null
        }

        when {
            rolValido != null -> {
                _rolActivo.value = rolValido
                _uiState.update { it.copy(errores = LoginErrores()) }
                viewModelScope.launch {
                    userPreferences?.guardarSesion(usuarioId = "USER-101", rol = rolValido.name)
                }
                onLoginExitoso(rolValido, nombreCapitalizado)
            }
            errorClave != null -> {
                _uiState.update { it.copy(errores = LoginErrores(clave = errorClave)) }
            }
            else -> {
                _uiState.update {
                    it.copy(
                        errores = LoginErrores(
                            correo = "El correo debe terminar en @cliente.com, @tecnico.com o @admin.com"
                        )
                    )
                }
            }
        }
    }

    fun iniciarSesion(onSuccess: () -> Unit) {
        val correo = _uiState.value.correo
        val clave = _uiState.value.clave

        val errorCorreo = if (correo.isBlank()) "El correo no puede estar vacío"
        else if (!correo.contains("@")) "Formato de correo inválido" else null
        val errorClave = if (clave.isBlank()) "La contraseña no puede estar vacía" else null

        if (errorCorreo != null || errorClave != null) {
            _uiState.update {
                it.copy(errores = LoginErrores(correo = errorCorreo, clave = errorClave))
            }
            return
        }

        viewModelScope.launch {
            _uiState.update { it.copy(cargando = true) }
            delay(1000)

            userPreferences?.guardarSesion(usuarioId = "USER-101", rol = _rolActivo.value.name)

            _uiState.update { it.copy(cargando = false) }
            onSuccess()
        }
    }
}