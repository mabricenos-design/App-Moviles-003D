package com.example.macmovilcare.viewmodel

import android.content.Context
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.macmovilcare.data.local.CuentaLocal
import com.example.macmovilcare.data.local.UserPreferences
import com.example.macmovilcare.model.*
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.UUID

class AuthViewModel(
    private val userPreferences: UserPreferences? = null
) : ViewModel() {

    private var preferenciasActivas: UserPreferences? = userPreferences
    private val emailRegex = Regex("^[A-Za-z0-9+_.-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$")
    private val cuentasLocales = mutableListOf<CuentaLocal>()
    private val random = SecureRandom()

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

    init {
        preferenciasActivas?.let { prefs ->
            viewModelScope.launch {
                cargarCuentasDesdePreferencias(prefs)
            }
        }
    }

    fun inicializarPreferencias(context: Context) {
        if (preferenciasActivas == null) {
            val prefs = UserPreferences(context.applicationContext)
            preferenciasActivas = prefs
            viewModelScope.launch {
                cargarCuentasDesdePreferencias(prefs)
            }
        }
    }

    private suspend fun cargarCuentasDesdePreferencias(prefs: UserPreferences) {
        val guardadas = prefs.obtenerCuentas()
        if (guardadas.isNotEmpty()) {
            guardadas.forEach { cuenta ->
                val yaExiste = cuentasLocales.any {
                    it.id == cuenta.id || it.correo.equals(cuenta.correo, ignoreCase = true)
                }
                if (!yaExiste) {
                    cuentasLocales.add(cuenta)
                }
            }
        }
    }

    // ---------------------------------------------------------
    // HELPERS DE SEGURIDAD Y VALIDACIÓN (100% compatibles JVM)
    // ---------------------------------------------------------
    private fun generarSalt(): String {
        val bytes = ByteArray(16)
        random.nextBytes(bytes)
        return bytes.joinToString("") { "%02x".format(it) }
    }

    private fun hashearClave(clave: String, salt: String): String {
        val digest = MessageDigest.getInstance("SHA-256")
        val bytes = digest.digest("$salt:$clave".toByteArray(Charsets.UTF_8))
        return bytes.joinToString("") { "%02x".format(it) }
    }

    private fun esCorreoValido(correo: String): Boolean =
        emailRegex.matches(correo.trim())

    private fun esTelefonoValido(telefono: String): Boolean {
        val limpio = telefono.trim()
        if (limpio.isEmpty()) return true
        val soloDigitos = limpio.replace(" ", "").replace("-", "").replace("+", "")
        return soloDigitos.all { it.isDigit() } && soloDigitos.length in 8..15
    }

    private fun inferirCuentaDemoPorDominio(correoLimpio: String): Pair<RolUsuario, String>? = when {
        correoLimpio.endsWith("@cliente.com") -> RolUsuario.CLIENTE to "cliente123"
        correoLimpio.endsWith("@recepcion.com") -> RolUsuario.RECEPCIONISTA to "recepcion123"
        correoLimpio.endsWith("@tecnico.com") -> RolUsuario.TECNICO to "tecnico123"
        correoLimpio.endsWith("@admin.com") -> RolUsuario.ADMINISTRADOR to "admin123"
        else -> null
    }

    private fun capitalizarNombreDesdeCorreo(correo: String): String =
        correo.substringBefore("@")
            .replace(".", " ")
            .replace("_", " ")
            .split(" ")
            .filter { it.isNotBlank() }
            .joinToString(" ") { palabra -> palabra.replaceFirstChar { it.uppercase() } }
            .ifBlank { "Usuario" }

    private fun persistirCuentasAsync() {
        val snapshot = cuentasLocales.toList()
        viewModelScope.launch {
            preferenciasActivas?.guardarCuentas(snapshot)
        }
    }

    private fun cuentaAUsuario(cuenta: CuentaLocal): Usuario = Usuario(
        id = cuenta.id,
        nombre = cuenta.nombre,
        correo = cuenta.correo,
        rol = runCatching { RolUsuario.valueOf(cuenta.rol) }.getOrDefault(RolUsuario.CLIENTE),
        empresa = cuenta.empresa,
        telefono = cuenta.telefono
    )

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
        // Cambia solo la vista activa sin sobrescribir el rol real de la cuenta guardada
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
        val correoLimpio = correo.trim().lowercase()
        val idGoogle = "GOOGLE-$correoLimpio"
        val existente = cuentasLocales.find {
            it.id == idGoogle || it.correo.equals(correoLimpio, ignoreCase = true)
        }

        val usuario = if (existente != null) {
            cuentaAUsuario(existente)
        } else {
            val nuevo = Usuario(
                id = idGoogle,
                nombre = nombre.ifBlank { capitalizarNombreDesdeCorreo(correoLimpio) },
                correo = correoLimpio,
                rol = RolUsuario.CLIENTE
            )
            cuentasLocales.add(
                CuentaLocal(
                    id = nuevo.id,
                    nombre = nuevo.nombre,
                    correo = nuevo.correo,
                    rol = nuevo.rol.name,
                    claveHash = "",
                    salt = "",
                    esGoogle = true
                )
            )
            persistirCuentasAsync()
            nuevo
        }

        _rolActivo.value = usuario.rol
        _usuarioActual.value = usuario
        _esSesionGoogle.value = true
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
        viewModelScope.launch {
            preferenciasActivas?.guardarSesionCompleta(usuario)
        }
        onLoginExitoso(usuario.rol, usuario.nombre)
    }

    fun validarYEntrar(onLoginExitoso: (RolUsuario, String) -> Unit) {
        val correoLimpio = _uiState.value.correo.trim().lowercase()
        val claveLimpia = _uiState.value.clave.trim()

        if (!esCorreoValido(correoLimpio)) {
            _uiState.update {
                it.copy(
                    errorGoogle = null,
                    errores = LoginErrores(correo = "Ingresa un correo válido (ej. nombre@cliente.com)")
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

        // 1) Priorizar cuentas registradas localmente, Google o modificadas
        val cuentaGuardada = cuentasLocales.find { it.correo.equals(correoLimpio, ignoreCase = true) }
        if (cuentaGuardada != null) {
            if (cuentaGuardada.esGoogle) {
                _uiState.update {
                    it.copy(
                        errorGoogle = null,
                        errores = LoginErrores(
                            correo = "Esta cuenta está vinculada a Google. Usa \"Continuar con Google\"."
                        )
                    )
                }
                return
            }

            val hashIngresado = hashearClave(claveLimpia, cuentaGuardada.salt)
            if (hashIngresado == cuentaGuardada.claveHash) {
                val usuario = cuentaAUsuario(cuentaGuardada)
                _rolActivo.value = usuario.rol
                _usuarioActual.value = usuario
                _esSesionGoogle.value = false
                _uiState.update { it.copy(errorGoogle = null, errores = LoginErrores()) }
                viewModelScope.launch {
                    preferenciasActivas?.guardarSesionCompleta(usuario)
                }
                onLoginExitoso(usuario.rol, usuario.nombre)
            } else {
                _uiState.update {
                    it.copy(
                        errorGoogle = null,
                        errores = LoginErrores(clave = "Contraseña incorrecta para esta cuenta")
                    )
                }
            }
            return
        }

        // 2) Fallback institucional para los 4 dominios de prueba
        val demo = inferirCuentaDemoPorDominio(correoLimpio)
        if (demo == null) {
            _uiState.update {
                it.copy(
                    errorGoogle = null,
                    errores = LoginErrores(
                        correo = "Usa @cliente.com, @recepcion.com, @tecnico.com, @admin.com o regístrate"
                    )
                )
            }
            return
        }

        val (rolDemo, claveDemo) = demo
        if (claveLimpia != claveDemo) {
            val etiqueta = rolDemo.name.lowercase().replaceFirstChar { it.uppercase() }
            _uiState.update {
                it.copy(
                    errorGoogle = null,
                    errores = LoginErrores(clave = "Contraseña incorrecta para perfil $etiqueta")
                )
            }
            return
        }

        val usuarioDemo = Usuario(
            id = "USER-${correoLimpio.substringBefore("@").uppercase()}",
            nombre = capitalizarNombreDesdeCorreo(correoLimpio),
            correo = correoLimpio,
            rol = rolDemo
        )
        _rolActivo.value = rolDemo
        _usuarioActual.value = usuarioDemo
        _esSesionGoogle.value = false
        _uiState.update { it.copy(errorGoogle = null, errores = LoginErrores()) }
        viewModelScope.launch {
            preferenciasActivas?.guardarSesionCompleta(usuarioDemo)
        }
        onLoginExitoso(rolDemo, usuarioDemo.nombre)
    }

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
            cuentasLocales.any { it.correo.equals(correoLimpio, ignoreCase = true) } ->
                "Este correo ya está registrado"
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

        val salt = generarSalt()
        val hash = hashearClave(claveLimpia, salt)
        val nuevoId = "USR-${UUID.randomUUID().toString().take(8).uppercase()}"
        val nuevaCuenta = CuentaLocal(
            id = nuevoId,
            nombre = nombreLimpio,
            correo = correoLimpio,
            rol = st.rol.name,
            telefono = telefonoLimpio.ifBlank { null },
            empresa = empresaLimpia,
            claveHash = hash,
            salt = salt,
            esGoogle = false
        )
        cuentasLocales.add(nuevaCuenta)
        persistirCuentasAsync()

        val usuario = cuentaAUsuario(nuevaCuenta)
        _usuarioActual.value = usuario
        _rolActivo.value = usuario.rol
        _esSesionGoogle.value = false
        _uiState.update {
            it.copy(
                correo = usuario.correo,
                clave = "",
                errorGoogle = null,
                errores = LoginErrores()
            )
        }
        _registroState.value = RegistroUiState()

        viewModelScope.launch {
            preferenciasActivas?.guardarSesionCompleta(usuario)
        }
        onRegistroExitoso(usuario.rol, usuario.nombre)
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
        val correoLimpio = _recuperacionState.value.correo.trim().lowercase()
        if (!esCorreoValido(correoLimpio)) {
            _recuperacionState.update {
                it.copy(errores = RecuperacionErrores(correo = "Ingresa un correo electrónico válido"))
            }
            return
        }

        val cuentaLocal = cuentasLocales.find { it.correo.equals(correoLimpio, ignoreCase = true) }
        val esDemo = inferirCuentaDemoPorDominio(correoLimpio) != null

        if (cuentaLocal == null && !esDemo) {
            _recuperacionState.update {
                it.copy(errores = RecuperacionErrores(correo = "No encontramos una cuenta asociada a este correo"))
            }
            return
        }

        if (cuentaLocal?.esGoogle == true) {
            _recuperacionState.update {
                it.copy(errores = RecuperacionErrores(correo = "Esta cuenta usa Google Sign-In; gestiona tu clave en Google"))
            }
            return
        }

        val codigo = (100000 + random.nextInt(900000)).toString()
        _recuperacionState.update {
            it.copy(
                correo = correoLimpio,
                codigoGenerado = codigo,
                codigoIngresado = "",
                paso = 2,
                mensajeInfo = "Código enviado (simulación de correo): $codigo",
                errores = RecuperacionErrores()
            )
        }
    }

    fun confirmarRecuperacionClave() {
        val st = _recuperacionState.value
        val correoLimpio = st.correo.trim().lowercase()
        val codigo = st.codigoIngresado.trim()
        val nuevaClave = st.nuevaClave.trim()
        val confirmar = st.confirmarNuevaClave.trim()

        val errCodigo = when {
            codigo.length != 6 -> "Ingresa el código de 6 dígitos"
            codigo != st.codigoGenerado -> "El código no coincide"
            else -> null
        }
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

        val nuevoSalt = generarSalt()
        val nuevoHash = hashearClave(nuevaClave, nuevoSalt)
        val indice = cuentasLocales.indexOfFirst { it.correo.equals(correoLimpio, ignoreCase = true) }

        if (indice >= 0) {
            cuentasLocales[indice] = cuentasLocales[indice].copy(
                salt = nuevoSalt,
                claveHash = nuevoHash,
                esGoogle = false
            )
        } else {
            val rolInferido = inferirCuentaDemoPorDominio(correoLimpio)?.first ?: RolUsuario.CLIENTE
            cuentasLocales.add(
                CuentaLocal(
                    id = "USER-${correoLimpio.substringBefore("@").uppercase()}",
                    nombre = capitalizarNombreDesdeCorreo(correoLimpio),
                    correo = correoLimpio,
                    rol = rolInferido.name,
                    claveHash = nuevoHash,
                    salt = nuevoSalt
                )
            )
        }
        persistirCuentasAsync()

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
                mensajeExito = "Contraseña actualizada correctamente. Ya puedes iniciar sesión.",
                errores = RecuperacionErrores()
            )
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
        val st = _perfilState.value
        val actual = _usuarioActual.value
        val correoOriginal = (actual?.correo ?: _uiState.value.correo).trim().lowercase()

        val nombreLimpio = st.nombre.trim()
        val correoLimpio = st.correo.trim().lowercase()
        val telefonoLimpio = st.telefono.trim()
        val empresaLimpia = st.empresa.trim().ifBlank { null }

        val errNombre = if (nombreLimpio.length < 3) "El nombre debe tener al menos 3 caracteres" else null
        val errCorreo = when {
            correoLimpio.isBlank() -> "El correo no puede estar vacío"
            !esCorreoValido(correoLimpio) -> "Formato de correo electrónico inválido"
            cuentasLocales.any {
                it.correo.equals(correoLimpio, ignoreCase = true) &&
                        !it.correo.equals(correoOriginal, ignoreCase = true) &&
                        it.id != actual?.id
            } -> "Otro usuario ya utiliza este correo"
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

        val idxExistente = cuentasLocales.indexOfFirst {
            (actual != null && it.id == actual.id) ||
                    it.correo.equals(correoOriginal, ignoreCase = true)
        }

        if (quiereCambiarClave) {
            val claveActualValida = if (idxExistente >= 0 && !cuentasLocales[idxExistente].esGoogle) {
                val c = cuentasLocales[idxExistente]
                hashearClave(st.claveActual.trim(), c.salt) == c.claveHash
            } else {
                val demo = inferirCuentaDemoPorDominio(correoOriginal)
                demo != null && st.claveActual.trim() == demo.second
            }

            errClaveActual = when {
                st.claveActual.isBlank() -> "Ingresa tu contraseña actual"
                !claveActualValida -> "La contraseña actual no es correcta"
                else -> null
            }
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

        val idFinal = actual?.id ?: "USER-${correoLimpio.substringBefore("@").uppercase()}"
        val rolCuentaOriginal = when {
            idxExistente >= 0 -> cuentasLocales[idxExistente].rol
            else -> (actual?.rol ?: inferirCuentaDemoPorDominio(correoOriginal)?.first ?: RolUsuario.CLIENTE).name
        }

        val (saltFinal, hashFinal) = when {
            quiereCambiarClave -> {
                val s = generarSalt()
                s to hashearClave(st.nuevaClave.trim(), s)
            }
            idxExistente >= 0 -> cuentasLocales[idxExistente].salt to cuentasLocales[idxExistente].claveHash
            else -> {
                val s = generarSalt()
                val claveBase = inferirCuentaDemoPorDominio(correoOriginal)?.second ?: "cliente123"
                s to hashearClave(claveBase, s)
            }
        }

        val cuentaActualizada = CuentaLocal(
            id = idFinal,
            nombre = nombreLimpio,
            correo = correoLimpio,
            rol = rolCuentaOriginal,
            telefono = telefonoLimpio.ifBlank { null },
            empresa = empresaLimpia,
            claveHash = hashFinal,
            salt = saltFinal,
            esGoogle = _esSesionGoogle.value
        )

        if (idxExistente >= 0) {
            cuentasLocales[idxExistente] = cuentaActualizada
        } else {
            cuentasLocales.add(cuentaActualizada)
        }
        persistirCuentasAsync()

        val usuarioActualizado = cuentaAUsuario(cuentaActualizada)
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
        viewModelScope.launch {
            preferenciasActivas?.guardarSesionCompleta(usuarioActualizado)
        }
        onExito(usuarioActualizado.nombre)
    }

    fun cerrarSesion() {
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