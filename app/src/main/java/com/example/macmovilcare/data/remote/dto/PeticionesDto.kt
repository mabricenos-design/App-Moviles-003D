package com.example.macmovilcare.data.remote.dto

data class LoginRequest(
    val correo: String,
    val clave: String
)

data class GoogleLoginRequest(
    val idToken: String
)

data class RegistroRequest(
    val nombre: String,
    val correo: String,
    val clave: String,
    val rol: String = "CLIENTE",
    val telefono: String? = null,
    val empresa: String? = null
)

data class SolicitarCodigoRequest(
    val correo: String
)

data class RecuperarClaveRequest(
    val correo: String,
    val codigo: String,
    val nuevaClave: String
)

data class ActualizarPerfilRequest(
    val nombre: String,
    val correo: String,
    val telefono: String? = null,
    val empresa: String? = null,
    val claveActual: String? = null,
    val nuevaClave: String? = null
)

data class NuevaSolicitudRequest(
    val equipoId: String,
    val clienteId: String = "CLI-01",
    val fechaIngreso: String,
    val estado: String = "INGRESADO",
    val diagnostico: String
)

data class NuevaCotizacionRequest(
    val diagnostico: String,
    val montoTotal: Double,
    val detallesServicios: String
)

data class ActualizarEstadoRequest(
    val nuevoEstado: String
)

data class LoginResponse(
    val token: String,
    val usuario: UsuarioDto
)

data class MensajeResponse(
    val mensaje: String,
    val codigoSimulado: String? = null
)