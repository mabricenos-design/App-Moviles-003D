package com.example.macmovilcare.navigation

import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.example.macmovilcare.data.auth.GoogleAuthHelper
import com.example.macmovilcare.data.auth.GoogleAuthResult
import com.example.macmovilcare.ui.components.EditarPerfilDialog
import com.example.macmovilcare.ui.screens.CrearSolicitudScreen
import com.example.macmovilcare.ui.screens.DetalleOrdenScreen
import com.example.macmovilcare.ui.screens.HomeScreen
import com.example.macmovilcare.ui.screens.LoginScreen
import com.example.macmovilcare.ui.screens.RecuperarClaveScreen
import com.example.macmovilcare.ui.screens.RegistroScreen
import com.example.macmovilcare.ui.theme.MCmovilCareTheme
import com.example.macmovilcare.viewmodel.AuthViewModel
import com.example.macmovilcare.viewmodel.ConfiguracionViewModel
import com.example.macmovilcare.viewmodel.OrdenesViewModel
import com.example.macmovilcare.viewmodel.SolicitudViewModel
import kotlinx.coroutines.launch

@Composable
fun AppNavigation(
    esPantallaAncha: Boolean = false,
    authViewModel: AuthViewModel = viewModel(),
    ordenesViewModel: OrdenesViewModel = viewModel(),
    solicitudViewModel: SolicitudViewModel = viewModel(),
    configViewModel: ConfiguracionViewModel = viewModel()
) {
    val navController = rememberNavController()
    val context = LocalContext.current
    val scope = rememberCoroutineScope()

    LaunchedEffect(Unit) {
        authViewModel.inicializarPreferencias(context)
    }

    val configActual by configViewModel.config.collectAsState()

    val loginState by authViewModel.uiState.collectAsState()
    val registroState by authViewModel.registroState.collectAsState()
    val recuperacionState by authViewModel.recuperacionState.collectAsState()
    val perfilState by authViewModel.perfilState.collectAsState()
    val rolActivo by authViewModel.rolActivo.collectAsState()
    val usuarioActual by authViewModel.usuarioActual.collectAsState()
    val esSesionGoogle by authViewModel.esSesionGoogle.collectAsState()
    val tokenSesion by authViewModel.tokenSesion.collectAsState()

    val ordenes by ordenesViewModel.ordenes.collectAsState()
    val mensajeNotificacion by ordenesViewModel.notificacionTecnico.collectAsState()
    val valorDolar by ordenesViewModel.valorDolar.collectAsState()
    val urlsQrPorOrden by ordenesViewModel.urlsQrPorOrden.collectAsState()
    val resultadoEscaneoQr by ordenesViewModel.resultadoEscaneoQr.collectAsState()

    val solicitudState by solicitudViewModel.uiState.collectAsState()

    var nombreUsuarioActual by remember { mutableStateOf("Usuario") }
    var mostrarEditarPerfil by remember { mutableStateOf(false) }

    LaunchedEffect(usuarioActual?.nombre) {
        usuarioActual?.nombre?.let { nombreUsuarioActual = it }
    }

    LaunchedEffect(tokenSesion) {
        ordenesViewModel.actualizarToken(tokenSesion)
        if (!tokenSesion.isNullOrBlank()) {
            ordenesViewModel.sincronizarDesdeServidor()
        }
    }

    MCmovilCareTheme(config = configActual) {
        NavHost(
            navController = navController,
            startDestination = "login"
        ) {
            composable("login") {
                LoginScreen(
                    state = loginState,
                    onCorreoChange = { authViewModel.onCorreoChange(it) },
                    onClaveChange = { authViewModel.onClaveChange(it) },
                    onValidarLogin = {
                        authViewModel.validarYEntrar { _, nombreExtraido ->
                            ordenesViewModel.actualizarToken(authViewModel.tokenSesion.value)
                            nombreUsuarioActual = nombreExtraido
                            navController.navigate("home") {
                                popUpTo("login") { inclusive = true }
                            }
                        }
                    },
                    onLoginGoogleClick = {
                        authViewModel.setCargandoGoogle(true)
                        scope.launch {
                            when (val resultado = GoogleAuthHelper.iniciarSesion(context)) {
                                is GoogleAuthResult.Exito -> {
                                    authViewModel.completarLoginGoogle(
                                        correo = resultado.correo,
                                        nombre = resultado.nombre,
                                        idToken = resultado.idToken
                                    ) { _, nombreExtraido ->
                                        ordenesViewModel.actualizarToken(authViewModel.tokenSesion.value)
                                        nombreUsuarioActual = nombreExtraido
                                        navController.navigate("home") {
                                            popUpTo("login") { inclusive = true }
                                        }
                                    }
                                }
                                is GoogleAuthResult.Cancelado -> {
                                    authViewModel.setCargandoGoogle(false)
                                }
                                is GoogleAuthResult.Error -> {
                                    authViewModel.setErrorGoogle(resultado.mensaje)
                                }
                            }
                        }
                    },
                    onIrARegistro = {
                        authViewModel.limpiarRegistro()
                        navController.navigate("registro")
                    },
                    onIrARecuperarClave = {
                        authViewModel.limpiarRecuperacion()
                        navController.navigate("recuperar_clave")
                    }
                )
            }

            composable("registro") {
                RegistroScreen(
                    state = registroState,
                    onNombreChange = { authViewModel.onRegistroNombreChange(it) },
                    onCorreoChange = { authViewModel.onRegistroCorreoChange(it) },
                    onTelefonoChange = { authViewModel.onRegistroTelefonoChange(it) },
                    onEmpresaChange = { authViewModel.onRegistroEmpresaChange(it) },
                    onRolChange = { authViewModel.onRegistroRolChange(it) },
                    onClaveChange = { authViewModel.onRegistroClaveChange(it) },
                    onConfirmarClaveChange = { authViewModel.onRegistroConfirmarClaveChange(it) },
                    onRegistrar = {
                        authViewModel.registrarUsuario { _, nombreCreado ->
                            ordenesViewModel.actualizarToken(authViewModel.tokenSesion.value)
                            nombreUsuarioActual = nombreCreado
                            navController.navigate("home") {
                                popUpTo("login") { inclusive = true }
                            }
                        }
                    },
                    onVolver = { navController.popBackStack() }
                )
            }

            composable("recuperar_clave") {
                RecuperarClaveScreen(
                    state = recuperacionState,
                    onCorreoChange = { authViewModel.onRecuperacionCorreoChange(it) },
                    onCodigoChange = { authViewModel.onRecuperacionCodigoChange(it) },
                    onNuevaClaveChange = { authViewModel.onRecuperacionNuevaClaveChange(it) },
                    onConfirmarClaveChange = { authViewModel.onRecuperacionConfirmarClaveChange(it) },
                    onSolicitarCodigo = { authViewModel.solicitarCodigoRecuperacion() },
                    onConfirmarCambio = { authViewModel.confirmarRecuperacionClave() },
                    onVolverALogin = { navController.popBackStack() }
                )
            }

            composable("home") {
                HomeScreen(
                    ordenes = ordenes,
                    rolUsuario = rolActivo,
                    nombreUsuario = nombreUsuarioActual,
                    esPantallaAncha = esPantallaAncha,
                    mensajeNotificacion = mensajeNotificacion,
                    resultadoEscaneoQr = resultadoEscaneoQr,
                    configActual = configActual,
                    onCambiarRol = { nuevoRol -> authViewModel.cambiarRolActivo(nuevoRol) },
                    onEditarPerfilClick = {
                        authViewModel.prepararEdicionPerfil()
                        mostrarEditarPerfil = true
                    },
                    onCambiarIdioma = { configViewModel.cambiarIdioma(it) },
                    onCambiarTema = { configViewModel.cambiarTema(it) },
                    onCambiarEscalaTexto = { configViewModel.cambiarEscalaTexto(it) },
                    onToggleTextoNegrita = { configViewModel.toggleTextoNegrita(it) },
                    onToggleAltoContraste = { configViewModel.toggleAltoContraste(it) },
                    onCambiarFiltroDaltonismo = { configViewModel.cambiarFiltroDaltonismo(it) },
                    onToggleIndicadoresReforzados = { configViewModel.toggleIndicadoresReforzados(it) },
                    onToggleReducirMovimiento = { configViewModel.toggleReducirMovimiento(it) },
                    onRestaurarConfigDefecto = { configViewModel.restablecerValoresPorDefecto() },
                    onDescartarNotificacion = { ordenesViewModel.limpiarNotificacion() },
                    onQrEscaneadoPorTecnico = { qrLeido ->
                        ordenesViewModel.procesarQrEscaneadoPorTecnico(qrLeido)
                    },
                    onLimpiarResultadoQr = {
                        ordenesViewModel.limpiarResultadoEscaneoQr()
                    },
                    onOrdenClick = { ordenId ->
                        ordenesViewModel.seleccionarOrden(ordenId)
                        navController.navigate("detalle/$ordenId")
                    },
                    onNuevaSolicitudClick = {
                        solicitudViewModel.limpiarFormulario()
                        navController.navigate("crear_solicitud")
                    },
                    onEliminarOrden = { ordenId ->
                        ordenesViewModel.eliminarOrden(ordenId)
                    },
                    onCerrarSesion = {
                        val eraGoogle = esSesionGoogle
                        mostrarEditarPerfil = false
                        ordenesViewModel.actualizarToken(null)
                        authViewModel.cerrarSesion()
                        if (eraGoogle) {
                            scope.launch {
                                GoogleAuthHelper.cerrarSesion(context)
                            }
                        }
                        navController.navigate("login") {
                            popUpTo("home") { inclusive = true }
                        }
                    }
                )
            }

            composable("crear_solicitud") {
                CrearSolicitudScreen(
                    state = solicitudState,
                    onEquipoIdChange = { solicitudViewModel.onEquipoIdChange(it) },
                    onDescripcionChange = { solicitudViewModel.onDescripcionChange(it) },
                    onEnviarSolicitud = {
                        solicitudViewModel.enviarSolicitud(
                            token = tokenSesion.orEmpty(),
                            clienteId = usuarioActual?.id ?: "CLI-01"
                        ) { equipoId, descripcion ->
                            ordenesViewModel.dispararNotificacionNuevaSolicitud(equipoId, descripcion)
                            navController.popBackStack()
                        }
                    },
                    onVolver = {
                        navController.popBackStack()
                    }
                )
            }

            composable(
                route = "detalle/{ordenId}",
                arguments = listOf(navArgument("ordenId") { type = NavType.StringType })
            ) { backStackEntry ->
                val ordenId = backStackEntry.arguments?.getString("ordenId")
                val ordenSeleccionada = ordenes.find { it.id == ordenId }

                DetalleOrdenScreen(
                    orden = ordenSeleccionada,
                    rolUsuario = rolActivo,
                    valorDolar = valorDolar,
                    urlQrRetiro = ordenId?.let { urlsQrPorOrden[it] },
                    onAprobarCotizacion = {
                        ordenId?.let { ordenesViewModel.responderCotizacion(it, true) }
                    },
                    onRechazarCotizacion = {
                        ordenId?.let { ordenesViewModel.responderCotizacion(it, false) }
                    },
                    onResponderComoTecnico = { id, comentarios, monto, detalle, uriFoto ->
                        ordenesViewModel.responderSolicitudComoTecnico(
                            ordenId = id,
                            diagnostico = comentarios,
                            monto = monto,
                            detalles = detalle,
                            uriFoto = uriFoto
                        )
                    },
                    onCambiarEstadoAdmin = { id, nuevoEstado ->
                        ordenesViewModel.cambiarEstadoOrdenAdmin(id, nuevoEstado)
                    },
                    onEliminarOrdenAdmin = { id ->
                        ordenesViewModel.eliminarOrden(id)
                    },
                    onVolver = {
                        navController.popBackStack()
                    }
                )
            }
        }

        if (mostrarEditarPerfil) {
            EditarPerfilDialog(
                state = perfilState,
                config = configActual,
                onNombreChange = { authViewModel.onPerfilNombreChange(it) },
                onCorreoChange = { authViewModel.onPerfilCorreoChange(it) },
                onTelefonoChange = { authViewModel.onPerfilTelefonoChange(it) },
                onEmpresaChange = { authViewModel.onPerfilEmpresaChange(it) },
                onClaveActualChange = { authViewModel.onPerfilClaveActualChange(it) },
                onNuevaClaveChange = { authViewModel.onPerfilNuevaClaveChange(it) },
                onConfirmarClaveChange = { authViewModel.onPerfilConfirmarClaveChange(it) },
                onGuardar = {
                    authViewModel.guardarCambiosPerfil { nuevoNombre ->
                        nombreUsuarioActual = nuevoNombre
                    }
                },
                onCerrar = {
                    authViewModel.limpiarEstadoPerfil()
                    mostrarEditarPerfil = false
                }
            )
        }
    }
}