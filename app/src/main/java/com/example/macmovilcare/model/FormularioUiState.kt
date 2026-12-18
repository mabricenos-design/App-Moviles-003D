package com.example.macmovilcare.model

data class LoginUiState(
    val correo: String = "",
    val clave: String = "",
    val cargando: Boolean = false,
    val cargandoGoogle: Boolean = false,
    val errorGoogle: String? = null,
    val errores: LoginErrores = LoginErrores()
)

data class LoginErrores(
    val correo: String? = null,
    val clave: String? = null
)

data class RegistroUiState(
    val nombre: String = "",
    val correo: String = "",
    val telefono: String = "",
    val empresa: String = "",
    val rol: RolUsuario = RolUsuario.CLIENTE,
    val clave: String = "",
    val confirmarClave: String = "",
    val cargando: Boolean = false,
    val errores: RegistroErrores = RegistroErrores()
)

data class RegistroErrores(
    val nombre: String? = null,
    val correo: String? = null,
    val telefono: String? = null,
    val clave: String? = null,
    val confirmarClave: String? = null
)

data class RecuperacionUiState(
    val correo: String = "",
    val codigoIngresado: String = "",
    val codigoGenerado: String? = null,
    val nuevaClave: String = "",
    val confirmarNuevaClave: String = "",
    val paso: Int = 1,
    val completado: Boolean = false,
    val mensajeInfo: String? = null,
    val mensajeExito: String? = null,
    val errores: RecuperacionErrores = RecuperacionErrores()
)

data class RecuperacionErrores(
    val correo: String? = null,
    val codigo: String? = null,
    val nuevaClave: String? = null,
    val confirmarNuevaClave: String? = null
)

data class PerfilUiState(
    val nombre: String = "",
    val correo: String = "",
    val telefono: String = "",
    val empresa: String = "",
    val claveActual: String = "",
    val nuevaClave: String = "",
    val confirmarNuevaClave: String = "",
    val esSesionGoogle: Boolean = false,
    val mensajeExito: String? = null,
    val errores: PerfilErrores = PerfilErrores()
)

data class PerfilErrores(
    val nombre: String? = null,
    val correo: String? = null,
    val telefono: String? = null,
    val claveActual: String? = null,
    val nuevaClave: String? = null,
    val confirmarNuevaClave: String? = null
)