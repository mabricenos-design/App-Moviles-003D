package com.example.macmovilcare.viewmodel

import android.content.Context
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.macmovilcare.data.local.UserPreferences
import com.example.macmovilcare.data.remote.ApiService
import com.example.macmovilcare.data.remote.RetrofitClient
import com.example.macmovilcare.data.remote.dto.ActualizarPerfilRequest
import com.example.macmovilcare.data.remote.dto.GoogleLoginRequest
import com.example.macmovilcare.data.remote.dto.LoginRequest
import com.example.macmovilcare.data.remote.dto.RecuperarClaveRequest
import com.example.macmovilcare.data.remote.dto.RegistroRequest
import com.example.macmovilcare.data.remote.dto.SolicitarCodigoRequest
import com.example.macmovilcare.data.remote.dto.UsuarioDto
import com.example.macmovilcare.model.*
import com.google.gson.Gson
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import retrofit2.Response
import java.io.IOException

class AuthViewModel(
    private val userPreferences: UserPreferences? = null,
    private val apiService: ApiService? = null
) : ViewModel() {

    private var preferenciasActivas: UserPreferences? = userPreferences
    private val api: ApiService by lazy { apiService ?: RetrofitClient.apiService }
    private val emailRegex = Regex("^[A-Za-z0-9+_.-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$")

    private var recuperacionEnCurso = false
    private var perfilEnCurso = false

    private val _uiState = MutableStateFlow(LoginUiState())
    val uiState: StateFlow<LoginUiState> = _uiState.asStateFlow()

    private val _registroState = MutableStateFlow(RegistroUiState())
    val registroState: StateFlow<RegistroUiState> = _registroState.asStateFlow()

    private val _recuperacionState = MutableStateFlow(RecuperacionUiState())
    val recuperacionState: StateFlow<RecuperacionUiState> = _recuperacionState.asStateFlow()

    private val _perfilState = MutableStateFlow(PerfilUiState())
    val perfilState: StateFlow<PerfilUiState> = _perfilState.asStateFlow()

    private val _rolActivo = MutableStateFlow(RolUsuario.CLIENTE)
    val rolActivo: StateFlow<RolUsuario> = _rolActivo.asStateFlow()

    private val _usuarioActual = MutableStateFlow<Usuario?>(null)
    val usuarioActual: StateFlow<Usuario?> = _usuarioActual.asStateFlow()

    private val _esSesionGoogle = MutableStateFlow(false)
    val esSesionGoogle: StateFlow<Boolean> = _esSesionGoogle.asStateFlow()

    private val _tokenSesion = MutableStateFlow<String?>(null)
    val tokenSesion: StateFlow<String?> = _tokenSesion.asStateFlow()

    fun inicializarPreferencias(context: Context) {
        if (preferenciasActivas == null) {
            preferenciasActivas = UserPreferences(context.applicationContext)
        }
    }

    // ---------------------------------------------------------
    // HELPERS DE VALIDACIÓN, CONVERSIÓN Y ERRORES HTTP
    // ---------------------------------------------------------
    private fun esCorreoValido(correo: String): Boolean =
        emailRegex.matches(correo.trim())

    private fun esTelefonoValido(telefono: String): Boolean {
        val limpio = telefono.trim()
        if (limpio.isEmpty()) return true
        val soloDigitos = limpio.replace(" ", "").replace("-", "").replace("+", "")
        return soloDigitos.all { it.isDigit() } && soloDigitos.length in 8..15
    }

    private fun dtoAUsuario(dto: UsuarioDto): Usuario = Usuario(
        id = dto.id,
        nombre = dto.nombre,
        correo = dto.correo,
        rol = runCatching { RolUsuario.valueOf(dto.rol.uppercase()) }.getOrDefault(RolUsuario.CLIENTE),
        empresa = dto.empresa?.takeIf { it.isNotBlank() },
        telefono = dto.telefono?.takeIf { it.isNotBlank() }
    )

    private val gson = Gson()

    private data class ErrorApiDto(
        val detail: String? = null,
        val mensaje: String? = null
    )

    private fun extraerDetalleError(response: Response<*>, fallback: String): String {
        return try {
            val raw = response.errorBody()?.string().orEmpty()
            if (raw.isBlank()) {
                fallback
            } else {
                val dto = gson.fromJson(raw, ErrorApiDto::class.java)
                val detail = dto?.detail
                val mensaje = dto?.mensaje
                when {
                    !detail.isNullOrBlank() -> detail
                    !mensaje.isNullOrBlank() -> mensaje
                    else -> fallback
                }
            }
        } catch (_: Exception) {
            fallback
        }
    }

    private fun activarSesion(usuario: Usuario, token: String, esGoogle: Boolean) {
        _tokenSesion.value = token
        _rolActivo.value = usuario.rol
        _usuarioActual.value = usuario
        _esSesionGoogle.value = esGoogle
        viewModelScope.launch {
            preferenciasActivas?.guardarSesionCompleta(usuario = usuario, token = token)
        }
    }

    // ---------------------------------------------------------
    // LOGIN
    // ---------------------------------------------------------
    fun onCorreoChange(nuevoCorreo: String) {
        _uiState.update { estado ->
            estado.copy(
                correo = nuevoCorreo,
                errorGoogle = null,
                errores = estado.errores.copy(correo = null)
            )
        }
    }

    fun onClaveChange(nuevaClave: String) {
        _uiState.update { estado ->
            estado.copy(
                clave = nuevaClave,
                errorGoogle = null,
                errores = estado.errores.copy(clave = null)
            )
        }
    }

    fun seleccionarRolPrueba(rol: RolUsuario) {
        _rolActivo.value = rol
    }

    fun cambiarRolActivo(nuevoRol: RolUsuario) {
        // Cambia solo la vista activa sin sobrescribir el rol real guardado en el backend
        _rolActivo.value = nuevoRol
        val idSesion = _usuarioActual.value?.id ?: "USER-101"
        viewModelScope.launch {
            preferenciasActivas?.guardarSesion(usuarioId = idSesion, rol = nuevoRol.name)
        }
    }

    fun setCargandoGoogle(cargando: Boolean) {
        _uiState.update {
            it.copy(
                cargandoGoogle = cargando,
                errorGoogle = if (cargando) null else it.errorGoogle,
                errores = if (cargando) LoginErrores() else it.errores
            )
        }
    }

    fun setErrorGoogle(mensaje: String) {
        _uiState.update {
            it.copy(
                cargandoGoogle = false,
                errorGoogle = mensaje
            )
        }
    }

    fun completarLoginGoogle(
        correo: String,
        nombre: String,
        idToken: String,
        onLoginExitoso: (RolUsuario, String) -> Unit
    ) {
        if (idToken.isBlank()) {
            setErrorGoogle("No se recibió un token válido de Google.")
            return
        }

        viewModelScope.launch {
            _uiState.update {
                it.copy(cargandoGoogle = true, errorGoogle = null, errores = LoginErrores())
            }
            try {
                val response = api.loginGoogle(GoogleLoginRequest(idToken = idToken))
                val body = response.body()
                if (response.isSuccessful && body != null) {
                    val usuario = dtoAUsuario(body.usuario)
                    activarSesion(usuario = usuario, token = body.token, esGoogle = true)
                    _uiState.update {
                        it.copy(
                            correo = usuario.correo,
                            clave = "",
                            cargando = false,
                            cargandoGoogle = false,
                            errorGoogle = null,
                            errores = LoginErrores()
                        )
                    }
                    onLoginExitoso(usuario.rol, usuario.nombre)
                } else {
                    val detalle = extraerDetalleError(response, "No se pudo validar tu cuenta de Google en el servidor")
                    _uiState.update {
                        it.copy(cargandoGoogle = false, errorGoogle = detalle)
                    }
                }
            } catch (e: CancellationException) {
                throw e
            } catch (_: IOException) {
                _uiState.update {
                    it.copy(
                        cargandoGoogle = false,
                        errorGoogle = "Sin conexión con el servidor. Verifica que el backend esté activo."
                    )
                }
            } catch (e: Exception) {
                _uiState.update {
                    it.copy(
                        cargandoGoogle = false,
                        errorGoogle = "Error al iniciar con Google: ${e.localizedMessage ?: "intenta nuevamente"}"
                    )
                }
            }
        }
    }

    fun validarYEntrar(onLoginExitoso: (RolUsuario, String) -> Unit) {
        if (_uiState.value.cargando) return

        val correoLimpio = _uiState.value.correo.trim().lowercase()
        val claveLimpia = _uiState.value.clave.trim()

        if (!esCorreoValido(correoLimpio)) {
            _uiState.update {
                it.copy(
                    errorGoogle = null,
                    errores = LoginErrores(correo = "Ingresa un correo válido (ej. cliente@cliente.com)")
                )
            }
            return
        }

        if (claveLimpia.isBlank()) {
            _uiState.update {
                it.copy(
                    errorGoogle = null,
                    errores = LoginErrores(clave = "Ingresa tu contraseña")
                )
            }
            return
        }

        viewModelScope.launch {
            _uiState.update { it.copy(cargando = true, errorGoogle = null, errores = LoginErrores()) }
            try {
                val response = api.login(LoginRequest(correo = correoLimpio, clave = claveLimpia))
                val body = response.body()

                if (response.isSuccessful && body != null) {
                    val usuario = dtoAUsuario(body.usuario)
                    activarSesion(usuario = usuario, token = body.token, esGoogle = false)
                    _uiState.update {
                        it.copy(
                            correo = usuario.correo,
                            clave = "",
                            errorGoogle = null,
                            errores = LoginErrores()
                        )
                    }
                    onLoginExitoso(usuario.rol, usuario.nombre)
                } else {
                    val detalle = extraerDetalleError(response, "Correo o contraseña inválidos")
                    val esCuentaGoogle = detalle.contains("Google", ignoreCase = true)
                    _uiState.update {
                        it.copy(
                            errorGoogle = if (response.code() >= 500) detalle else null,
                            errores = when {
                                response.code() >= 500 -> LoginErrores()
                                esCuentaGoogle -> LoginErrores(correo = detalle)
                                else -> LoginErrores(clave = detalle)
                            }
                        )
                    }
                }
            } catch (e: CancellationException) {
                throw e
            } catch (_: IOException) {
                _uiState.update {
                    it.copy(errorGoogle = "No se pudo conectar con el servidor (puerto 8080).")
                }
            } catch (e: Exception) {
                _uiState.update {
                    it.copy(errorGoogle = "Error inesperado: ${e.localizedMessage ?: "intenta nuevamente"}")
                }
            } finally {
                _uiState.update { it.copy(cargando = false) }
            }
        }
    }

    // Método conservado para compatibilidad con AuthViewModelTest
    fun iniciarSesion(onSuccess: () -> Unit) {
        val correo = _uiState.value.correo
        val clave = _uiState.value.clave

        val errorCorreo = if (correo.isBlank()) "El correo no puede estar vacío"
        else if (!esCorreoValido(correo)) "Formato de correo inválido" else null
        val errorClave = if (clave.isBlank()) "La contraseña no puede estar vacía" else null

        if (errorCorreo != null || errorClave != null) {
            _uiState.update {
                it.copy(errores = LoginErrores(correo = errorCorreo, clave = errorClave))
            }
            return
        }

        viewModelScope.launch {
            _uiState.update { it.copy(cargando = true, errorGoogle = null) }
            delay(1000)

            _esSesionGoogle.value = false
            preferenciasActivas?.guardarSesion(usuarioId = "USER-101", rol = _rolActivo.value.name)

            _uiState.update { it.copy(cargando = false) }
            onSuccess()
        }
    }

    // ---------------------------------------------------------
    // REGISTRO DE USUARIO
    // ---------------------------------------------------------
    fun limpiarRegistro() {
        _registroState.value = RegistroUiState()
    }

    fun onRegistroNombreChange(valor: String) {
        _registroState.update { it.copy(nombre = valor, errores = it.errores.copy(nombre = null)) }
    }

    fun onRegistroCorreoChange(valor: String) {
        _registroState.update { it.copy(correo = valor, errores = it.errores.copy(correo = null)) }
    }

    fun onRegistroTelefonoChange(valor: String) {
        _registroState.update { it.copy(telefono = valor, errores = it.errores.copy(telefono = null)) }
    }

    fun onRegistroEmpresaChange(valor: String) {
        _registroState.update { it.copy(empresa = valor) }
    }

    fun onRegistroRolChange(rol: RolUsuario) {
        _registroState.update { it.copy(rol = rol) }
    }

    fun onRegistroClaveChange(valor: String) {
        _registroState.update { it.copy(clave = valor, errores = it.errores.copy(clave = null)) }
    }

    fun onRegistroConfirmarClaveChange(valor: String) {
        _registroState.update { it.copy(confirmarClave = valor, errores = it.errores.copy(confirmarClave = null)) }
    }

    fun registrarUsuario(onRegistroExitoso: (RolUsuario, String) -> Unit) {
        if (_registroState.value.cargando) return

        val st = _registroState.value
        val nombreLimpio = st.nombre.trim()
        val correoLimpio = st.correo.trim().lowercase()
        val telefonoLimpio = st.telefono.trim()
        val empresaLimpia = st.empresa.trim().ifBlank { null }
        val claveLimpia = st.clave.trim()
        val confirmarLimpia = st.confirmarClave.trim()

        val errNombre = if (nombreLimpio.length < 3) "Ingresa tu nombre completo (mín. 3 caracteres)" else null
        val errCorreo = when {
            correoLimpio.isBlank() -> "El correo es obligatorio"
            !esCorreoValido(correoLimpio) -> "Formato de correo electrónico inválido"
            else -> null
        }
        val errTelefono = if (!esTelefonoValido(telefonoLimpio)) {
            "Teléfono inválido (8 a 15 dígitos)"
        } else null
        val errClave = if (claveLimpia.length < 6) "La contraseña debe tener al menos 6 caracteres" else null
        val errConfirmar = if (confirmarLimpia != claveLimpia) "Las contraseñas no coinciden" else null

        if (listOf(errNombre, errCorreo, errTelefono, errClave, errConfirmar).any { it != null }) {
            _registroState.update {
                it.copy(
                    errores = RegistroErrores(
                        nombre = errNombre,
                        correo = errCorreo,
                        telefono = errTelefono,
                        clave = errClave,
                        confirmarClave = errConfirmar
                    )
                )
            }
            return
        }

        viewModelScope.launch {
            _registroState.update { it.copy(cargando = true, errores = RegistroErrores()) }
            try {
                val request = RegistroRequest(
                    nombre = nombreLimpio,
                    correo = correoLimpio,
                    clave = claveLimpia,
                    rol = st.rol.name,
                    telefono = telefonoLimpio.ifBlank { null },
                    empresa = empresaLimpia
                )
                val response = api.registro(request)
                val body = response.body()

                if (response.isSuccessful && body != null) {
                    val usuario = dtoAUsuario(body.usuario)
                    activarSesion(usuario = usuario, token = body.token, esGoogle = false)
                    _uiState.update {
                        it.copy(
                            correo = usuario.correo,
                            clave = "",
                            errorGoogle = null,
                            errores = LoginErrores()
                        )
                    }
                    _registroState.value = RegistroUiState()
                    onRegistroExitoso(usuario.rol, usuario.nombre)
                } else {
                    val detalle = extraerDetalleError(response, "No se pudo completar el registro")
                    _registroState.update {
                        it.copy(errores = RegistroErrores(correo = detalle))
                    }
                }
            } catch (e: CancellationException) {
                throw e
            } catch (_: IOException) {
                _registroState.update {
                    it.copy(errores = RegistroErrores(correo = "Sin conexión con el servidor (puerto 8080)."))
                }
            } catch (e: Exception) {
                _registroState.update {
                    it.copy(errores = RegistroErrores(correo = "Error inesperado: ${e.localizedMessage ?: "intenta nuevamente"}"))
                }
            } finally {
                _registroState.update { it.copy(cargando = false) }
            }
        }
    }

    // ---------------------------------------------------------
    // RECUPERACIÓN DE CONTRASEÑA (2 pasos)
    // ---------------------------------------------------------
    fun limpiarRecuperacion() {
        _recuperacionState.value = RecuperacionUiState(correo = _uiState.value.correo)
    }

    fun onRecuperacionCorreoChange(valor: String) {
        _recuperacionState.update { it.copy(correo = valor, errores = it.errores.copy(correo = null)) }
    }

    fun onRecuperacionCodigoChange(valor: String) {
        _recuperacionState.update {
            it.copy(
                codigoIngresado = valor.filter { c -> c.isDigit() }.take(6),
                errores = it.errores.copy(codigo = null)
            )
        }
    }

    fun onRecuperacionNuevaClaveChange(valor: String) {
        _recuperacionState.update { it.copy(nuevaClave = valor, errores = it.errores.copy(nuevaClave = null)) }
    }

    fun onRecuperacionConfirmarClaveChange(valor: String) {
        _recuperacionState.update { it.copy(confirmarNuevaClave = valor, errores = it.errores.copy(confirmarNuevaClave = null)) }
    }

    fun solicitarCodigoRecuperacion() {
        if (recuperacionEnCurso) return

        val correoLimpio = _recuperacionState.value.correo.trim().lowercase()
        if (!esCorreoValido(correoLimpio)) {
            _recuperacionState.update {
                it.copy(errores = RecuperacionErrores(correo = "Ingresa un correo electrónico válido"))
            }
            return
        }

        viewModelScope.launch {
            recuperacionEnCurso = true
            _recuperacionState.update { it.copy(errores = RecuperacionErrores()) }
            try {
                val response = api.solicitarCodigoRecuperacion(SolicitarCodigoRequest(correo = correoLimpio))
                val body = response.body()

                if (response.isSuccessful && body != null) {
                    val codigo = body.codigoSimulado
                    val info = if (!codigo.isNullOrBlank()) {
                        "Código enviado (simulación de correo): $codigo"
                    } else {
                        body.mensaje
                    }
                    _recuperacionState.update {
                        it.copy(
                            correo = correoLimpio,
                            codigoGenerado = codigo,
                            codigoIngresado = "",
                            paso = 2,
                            mensajeInfo = info,
                            errores = RecuperacionErrores()
                        )
                    }
                } else {
                    val detalle = extraerDetalleError(response, "No encontramos una cuenta asociada a este correo")
                    _recuperacionState.update {
                        it.copy(errores = RecuperacionErrores(correo = detalle))
                    }
                }
            } catch (e: CancellationException) {
                throw e
            } catch (_: IOException) {
                _recuperacionState.update {
                    it.copy(errores = RecuperacionErrores(correo = "Sin conexión con el servidor (puerto 8080)."))
                }
            } catch (e: Exception) {
                _recuperacionState.update {
                    it.copy(errores = RecuperacionErrores(correo = "Error inesperado: ${e.localizedMessage ?: "intenta nuevamente"}"))
                }
            } finally {
                recuperacionEnCurso = false
            }
        }
    }

    fun confirmarRecuperacionClave() {
        if (recuperacionEnCurso) return

        val st = _recuperacionState.value
        val correoLimpio = st.correo.trim().lowercase()
        val codigo = st.codigoIngresado.trim()
        val nuevaClave = st.nuevaClave.trim()
        val confirmar = st.confirmarNuevaClave.trim()

        val errCodigo = if (codigo.length != 6) "Ingresa el código de 6 dígitos" else null
        val errNueva = if (nuevaClave.length < 6) "La nueva contraseña debe tener al menos 6 caracteres" else null
        val errConfirmar = if (confirmar != nuevaClave) "Las contraseñas no coinciden" else null

        if (errCodigo != null || errNueva != null || errConfirmar != null) {
            _recuperacionState.update {
                it.copy(
                    errores = RecuperacionErrores(
                        codigo = errCodigo,
                        nuevaClave = errNueva,
                        confirmarNuevaClave = errConfirmar
                    )
                )
            }
            return
        }

        viewModelScope.launch {
            recuperacionEnCurso = true
            _recuperacionState.update { it.copy(errores = RecuperacionErrores()) }
            try {
                val response = api.recuperarClave(
                    RecuperarClaveRequest(
                        correo = correoLimpio,
                        codigo = codigo,
                        nuevaClave = nuevaClave
                    )
                )

                if (response.isSuccessful) {
                    _uiState.update {
                        it.copy(
                            correo = correoLimpio,
                            clave = "",
                            errores = LoginErrores()
                        )
                    }
                    _recuperacionState.update {
                        it.copy(
                            completado = true,
                            mensajeExito = response.body()?.mensaje
                                ?: "Contraseña actualizada correctamente. Ya puedes iniciar sesión.",
                            errores = RecuperacionErrores()
                        )
                    }
                } else {
                    val detalle = extraerDetalleError(response, "Código inválido o expirado")
                    _recuperacionState.update {
                        it.copy(errores = RecuperacionErrores(codigo = detalle))
                    }
                }
            } catch (e: CancellationException) {
                throw e
            } catch (_: IOException) {
                _recuperacionState.update {
                    it.copy(errores = RecuperacionErrores(codigo = "Sin conexión con el servidor (puerto 8080)."))
                }
            } catch (e: Exception) {
                _recuperacionState.update {
                    it.copy(errores = RecuperacionErrores(codigo = "Error inesperado: ${e.localizedMessage ?: "intenta nuevamente"}"))
                }
            } finally {
                recuperacionEnCurso = false
            }
        }
    }

    // ---------------------------------------------------------
    // MODIFICACIÓN DE PERFIL
    // ---------------------------------------------------------
    fun prepararEdicionPerfil() {
        val actual = _usuarioActual.value
        _perfilState.value = PerfilUiState(
            nombre = actual?.nombre.orEmpty(),
            correo = actual?.correo ?: _uiState.value.correo,
            telefono = actual?.telefono.orEmpty(),
            empresa = actual?.empresa.orEmpty(),
            esSesionGoogle = _esSesionGoogle.value
        )
    }

    fun limpiarEstadoPerfil() {
        _perfilState.update { it.copy(mensajeExito = null, errores = PerfilErrores()) }
    }

    fun onPerfilNombreChange(valor: String) {
        _perfilState.update { it.copy(nombre = valor, mensajeExito = null, errores = it.errores.copy(nombre = null)) }
    }

    fun onPerfilCorreoChange(valor: String) {
        _perfilState.update { it.copy(correo = valor, mensajeExito = null, errores = it.errores.copy(correo = null)) }
    }

    fun onPerfilTelefonoChange(valor: String) {
        _perfilState.update { it.copy(telefono = valor, mensajeExito = null, errores = it.errores.copy(telefono = null)) }
    }

    fun onPerfilEmpresaChange(valor: String) {
        _perfilState.update { it.copy(empresa = valor, mensajeExito = null) }
    }

    fun onPerfilClaveActualChange(valor: String) {
        _perfilState.update { it.copy(claveActual = valor, mensajeExito = null, errores = it.errores.copy(claveActual = null)) }
    }

    fun onPerfilNuevaClaveChange(valor: String) {
        _perfilState.update { it.copy(nuevaClave = valor, mensajeExito = null, errores = it.errores.copy(nuevaClave = null)) }
    }

    fun onPerfilConfirmarClaveChange(valor: String) {
        _perfilState.update { it.copy(confirmarNuevaClave = valor, mensajeExito = null, errores = it.errores.copy(confirmarNuevaClave = null)) }
    }

    fun guardarCambiosPerfil(onExito: (String) -> Unit) {
        if (perfilEnCurso) return

        val st = _perfilState.value
        val actual = _usuarioActual.value
        val token = _tokenSesion.value

        if (actual == null || token.isNullOrBlank()) {
            _perfilState.update {
                it.copy(errores = PerfilErrores(correo = "Sesión expirada. Vuelve a iniciar sesión."))
            }
            return
        }

        val nombreLimpio = st.nombre.trim()
        val correoLimpio = st.correo.trim().lowercase()
        val telefonoLimpio = st.telefono.trim()
        val empresaLimpia = st.empresa.trim().ifBlank { null }

        val errNombre = if (nombreLimpio.length < 3) "El nombre debe tener al menos 3 caracteres" else null
        val errCorreo = when {
            correoLimpio.isBlank() -> "El correo no puede estar vacío"
            !esCorreoValido(correoLimpio) -> "Formato de correo electrónico inválido"
            else -> null
        }
        val errTelefono = if (!esTelefonoValido(telefonoLimpio)) {
            "Teléfono inválido (8 a 15 dígitos)"
        } else null

        val quiereCambiarClave = !_esSesionGoogle.value && (
                st.claveActual.isNotBlank() || st.nuevaClave.isNotBlank() || st.confirmarNuevaClave.isNotBlank()
                )

        var errClaveActual: String? = null
        var errNuevaClave: String? = null
        var errConfirmarClave: String? = null

        if (quiereCambiarClave) {
            errClaveActual = if (st.claveActual.isBlank()) "Ingresa tu contraseña actual" else null
            errNuevaClave = if (st.nuevaClave.trim().length < 6) {
                "La nueva contraseña debe tener al menos 6 caracteres"
            } else null
            errConfirmarClave = if (st.confirmarNuevaClave.trim() != st.nuevaClave.trim()) {
                "Las contraseñas no coinciden"
            } else null
        }

        if (listOf(errNombre, errCorreo, errTelefono, errClaveActual, errNuevaClave, errConfirmarClave).any { it != null }) {
            _perfilState.update {
                it.copy(
                    errores = PerfilErrores(
                        nombre = errNombre,
                        correo = errCorreo,
                        telefono = errTelefono,
                        claveActual = errClaveActual,
                        nuevaClave = errNuevaClave,
                        confirmarNuevaClave = errConfirmarClave
                    )
                )
            }
            return
        }

        viewModelScope.launch {
            perfilEnCurso = true
            _perfilState.update { it.copy(mensajeExito = null, errores = PerfilErrores()) }
            try {
                val request = ActualizarPerfilRequest(
                    nombre = nombreLimpio,
                    correo = correoLimpio,
                    telefono = telefonoLimpio.ifBlank { null },
                    empresa = empresaLimpia,
                    claveActual = if (quiereCambiarClave) st.claveActual.trim() else null,
                    nuevaClave = if (quiereCambiarClave) st.nuevaClave.trim() else null
                )
                val response = api.actualizarPerfil(
                    token = "Bearer $token",
                    idUsuario = actual.id,
                    request = request
                )
                val body = response.body()

                if (response.isSuccessful && body != null) {
                    val usuarioActualizado = dtoAUsuario(body)
                    _usuarioActual.value = usuarioActualizado
                    _uiState.update { it.copy(correo = usuarioActualizado.correo) }
                    _perfilState.update {
                        it.copy(
                            nombre = usuarioActualizado.nombre,
                            correo = usuarioActualizado.correo,
                            telefono = usuarioActualizado.telefono.orEmpty(),
                            empresa = usuarioActualizado.empresa.orEmpty(),
                            claveActual = "",
                            nuevaClave = "",
                            confirmarNuevaClave = "",
                            mensajeExito = "Perfil actualizado correctamente",
                            errores = PerfilErrores()
                        )
                    }
                    preferenciasActivas?.guardarSesionCompleta(
                        usuario = usuarioActualizado,
                        token = token
                    )
                    onExito(usuarioActualizado.nombre)
                } else {
                    val detalle = extraerDetalleError(response, "No se pudo actualizar el perfil")
                    val esErrorClave = response.code() == 401 && quiereCambiarClave
                    _perfilState.update {
                        it.copy(
                            errores = if (esErrorClave) {
                                PerfilErrores(claveActual = detalle)
                            } else {
                                PerfilErrores(correo = detalle)
                            }
                        )
                    }
                }
            } catch (e: CancellationException) {
                throw e
            } catch (_: IOException) {
                _perfilState.update {
                    it.copy(errores = PerfilErrores(correo = "Sin conexión con el servidor (puerto 8080)."))
                }
            } catch (e: Exception) {
                _perfilState.update {
                    it.copy(errores = PerfilErrores(correo = "Error inesperado: ${e.localizedMessage ?: "intenta nuevamente"}"))
                }
            } finally {
                perfilEnCurso = false
            }
        }
    }

    fun cerrarSesion() {
        _tokenSesion.value = null
        _esSesionGoogle.value = false
        _rolActivo.value = RolUsuario.CLIENTE
        _usuarioActual.value = null
        _perfilState.value = PerfilUiState()
        _uiState.update {
            it.copy(
                clave = "",
                cargando = false,
                cargandoGoogle = false,
                errorGoogle = null,
                errores = LoginErrores()
            )
        }
        viewModelScope.launch {
            preferenciasActivas?.cerrarSesion()
        }
    }
}