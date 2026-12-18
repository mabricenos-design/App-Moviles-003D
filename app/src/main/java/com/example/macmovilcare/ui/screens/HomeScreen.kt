package com.example.macmovilcare.ui.screens

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ExitToApp
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.*
import com.example.macmovilcare.ui.components.EscanerQrDialog
import com.example.macmovilcare.ui.components.PanelConfiguracionDialog
import com.example.macmovilcare.ui.components.TarjetaOrden
import com.example.macmovilcare.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HomeScreen(
    ordenes: List<OrdenTrabajo>,
    rolUsuario: RolUsuario = RolUsuario.CLIENTE,
    nombreUsuario: String = "Usuario",
    esPantallaAncha: Boolean = false,
    mensajeNotificacion: String? = null,
    resultadoEscaneoQr: String? = null,
    configActual: ConfiguracionApp = ConfiguracionApp(),
    onCambiarRol: (RolUsuario) -> Unit = {},
    onEditarPerfilClick: () -> Unit = {},
    onCambiarIdioma: (IdiomaApp) -> Unit = {},
    onCambiarTema: (TemaApariencia) -> Unit = {},
    onCambiarEscalaTexto: (EscalaTexto) -> Unit = {},
    onToggleTextoNegrita: (Boolean) -> Unit = {},
    onToggleAltoContraste: (Boolean) -> Unit = {},
    onCambiarFiltroDaltonismo: (FiltroDaltonismo) -> Unit = {},
    onToggleIndicadoresReforzados: (Boolean) -> Unit = {},
    onToggleReducirMovimiento: (Boolean) -> Unit = {},
    onRestaurarConfigDefecto: () -> Unit = {},
    onDescartarNotificacion: () -> Unit = {},
    onQrEscaneadoPorTecnico: (String) -> Unit = {},
    onLimpiarResultadoQr: () -> Unit = {},
    onOrdenClick: (String) -> Unit,
    onNuevaSolicitudClick: () -> Unit,
    onEliminarOrden: (String) -> Unit = {},
    onCerrarSesion: () -> Unit
) {
    val colors = LocalAppColors.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (configActual.textoNegrita) FontWeight.Bold else FontWeight.Normal

    var ordenAEliminar by remember { mutableStateOf<OrdenTrabajo?>(null) }
    var filtroEstadoAdmin by remember { mutableStateOf<EstadoOrden?>(null) }
    var mostrarEscanerQr by remember { mutableStateOf(false) }
    var mostrarPanelPerfil by remember { mutableStateOf(false) }

    if (mostrarPanelPerfil) {
        PanelConfiguracionDialog(
            onEditarPerfilClick = {
                mostrarPanelPerfil = false
                onEditarPerfilClick()
            },
            nombreUsuario = nombreUsuario,
            rolUsuario = rolUsuario,
            config = configActual,
            onCambiarRol = onCambiarRol,
            onCambiarIdioma = onCambiarIdioma,
            onCambiarTema = onCambiarTema,
            onCambiarEscalaTexto = onCambiarEscalaTexto,
            onToggleTextoNegrita = onToggleTextoNegrita,
            onToggleAltoContraste = onToggleAltoContraste,
            onCambiarFiltroDaltonismo = onCambiarFiltroDaltonismo,
            onToggleIndicadoresReforzados = onToggleIndicadoresReforzados,
            onToggleReducirMovimiento = onToggleReducirMovimiento,
            onRestaurarDefecto = onRestaurarConfigDefecto,
            onCerrar = { mostrarPanelPerfil = false }
        )
    }

    if (mostrarEscanerQr) {
        EscanerQrDialog(
            onQrDetectado = { codigoLeido ->
                mostrarEscanerQr = false
                onQrEscaneadoPorTecnico(codigoLeido)
            },
            onCerrar = { mostrarEscanerQr = false }
        )
    }

    resultadoEscaneoQr?.let { mensajeResultado ->
        AlertDialog(
            onDismissRequest = onLimpiarResultadoQr,
            containerColor = GrisSuperficie,
            shape = RoundedCornerShape(18.dp),
            title = {
                Text(
                    text = strings.validacionRetiroTitulo,
                    fontSize = 17.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextoOscuro
                )
            },
            text = {
                Text(
                    text = mensajeResultado,
                    fontSize = 13.sp,
                    fontWeight = pesoNormal,
                    color = if (mensajeResultado.startsWith("Error")) EstadoRojo else colors.acentoBrillante
                )
            },
            confirmButton = {
                Button(
                    onClick = onLimpiarResultadoQr,
                    colors = ButtonDefaults.buttonColors(containerColor = AzulVariante)
                ) {
                    Text(strings.aceptar, fontWeight = FontWeight.Bold)
                }
            }
        )
    }

    ordenAEliminar?.let { orden ->
        AlertDialog(
            onDismissRequest = { ordenAEliminar = null },
            containerColor = GrisSuperficie,
            shape = RoundedCornerShape(18.dp),
            title = {
                Text(
                    "${strings.eliminarOrdenTitulo} #${orden.id}",
                    fontSize = 17.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextoOscuro
                )
            },
            text = {
                Text(
                    "${strings.eliminarOrdenMensaje} (${strings.nombreEstado(orden.estado, configActual.idioma == IdiomaApp.EN)})",
                    fontSize = 13.sp,
                    fontWeight = pesoNormal,
                    color = TextoSecundario
                )
            },
            confirmButton = {
                Button(
                    onClick = {
                        onEliminarOrden(orden.id)
                        ordenAEliminar = null
                    },
                    shape = RoundedCornerShape(10.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.error)
                ) {
                    Text(strings.eliminar, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                }
            },
            dismissButton = {
                TextButton(onClick = { ordenAEliminar = null }) {
                    Text(strings.cancelar, fontSize = 13.sp, color = TextoSecundario)
                }
            }
        )
    }

    val ordenesFiltradas = when (rolUsuario) {
        RolUsuario.RECEPCIONISTA -> ordenes
        RolUsuario.CLIENTE -> ordenes
        RolUsuario.TECNICO -> ordenes.filter {
            it.estado == EstadoOrden.INGRESADO ||
                    it.estado == EstadoOrden.EN_DIAGNOSTICO ||
                    it.estado == EstadoOrden.EN_REPARACION ||
                    it.estado == EstadoOrden.COTIZADO_PENDIENTE ||
                    it.estado == EstadoOrden.APROBADO ||
                    it.estado == EstadoOrden.LISTO_PARA_ENTREGA
        }
        RolUsuario.ADMINISTRADOR -> {
            if (filtroEstadoAdmin == null) ordenes else ordenes.filter { it.estado == filtroEstadoAdmin }
        }
    }

    val pendientesCliente = ordenesFiltradas.filter { it.estado == EstadoOrden.COTIZADO_PENDIENTE }
    val otrasOrdenesCliente = ordenesFiltradas.filter { it.estado != EstadoOrden.COTIZADO_PENDIENTE }

    val (tituloPantalla, subtituloRol) = when (rolUsuario) {
        RolUsuario.CLIENTE -> strings.tituloCliente to strings.subtituloCliente
        RolUsuario.TECNICO -> strings.tituloTecnico to strings.subtituloTecnico
        RolUsuario.ADMINISTRADOR -> strings.tituloAdmin to strings.subtituloAdmin
        RolUsuario.RECEPCIONISTA -> strings.tituloRecepcionista to strings.subtituloRecepcionista
    }

    Scaffold(
        containerColor = GrisFondo,
        topBar = {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(
                        brush = Brush.horizontalGradient(
                            colors = listOf(colors.topBarInicio, colors.topBarFin)
                        )
                    )
            ) {
                TopAppBar(
                    colors = TopAppBarDefaults.topAppBarColors(
                        containerColor = Color.Transparent
                    ),
                    title = {
                        Column {
                            Text(
                                text = tituloPantalla,
                                fontSize = 18.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.topBarTexto,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                            Text(
                                text = subtituloRol,
                                fontSize = 11.sp,
                                fontWeight = pesoNormal,
                                color = colors.topBarSubtitulo,
                                maxLines = 1
                            )
                        }
                    },
                    actions = {
                        // Chip compacto de usuario (también abre el panel de configuración)
                        Surface(
                            shape = RoundedCornerShape(50),
                            color = colors.chipPerfilFondo,
                            border = BorderStroke(
                                width = if (configActual.altoContraste) 1.5.dp else 1.dp,
                                color = colors.topBarTexto.copy(alpha = 0.7f)
                            ),
                            modifier = Modifier
                                .padding(end = 2.dp)
                                .clip(RoundedCornerShape(50))
                                .clickable { mostrarPanelPerfil = true }
                        ) {
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                modifier = Modifier.padding(horizontal = 9.dp, vertical = 6.dp)
                            ) {
                                Icon(
                                    imageVector = Icons.Rounded.Person,
                                    contentDescription = strings.configurarPerfilHint,
                                    tint = colors.topBarTexto,
                                    modifier = Modifier.size(15.dp)
                                )
                                Spacer(modifier = Modifier.width(4.dp))
                                Text(
                                    text = nombreUsuario,
                                    fontSize = 11.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = colors.topBarTexto,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                    modifier = Modifier.widthIn(max = 95.dp)
                                )
                            }
                        }

                        // Tuerca de configuración (selección de rol, idioma, apariencia y accesibilidad)
                        IconButton(onClick = { mostrarPanelPerfil = true }) {
                            Icon(
                                imageVector = Icons.Rounded.Settings,
                                contentDescription = strings.configurarPerfilHint,
                                tint = colors.topBarTexto,
                                modifier = Modifier.size(22.dp)
                            )
                        }

                        IconButton(onClick = onCerrarSesion) {
                            Icon(
                                imageVector = Icons.AutoMirrored.Rounded.ExitToApp,
                                contentDescription = strings.cerrarSesion,
                                tint = colors.topBarTexto,
                                modifier = Modifier.size(21.dp)
                            )
                        }
                    }
                )
            }
        },
        floatingActionButton = {
            when (rolUsuario) {
                RolUsuario.CLIENTE -> {
                    ExtendedFloatingActionButton(
                        onClick = onNuevaSolicitudClick,
                        shape = RoundedCornerShape(14.dp),
                        containerColor = AzulVariante,
                        contentColor = Color.White,
                        modifier = Modifier.defaultMinSize(minHeight = 46.dp),
                        icon = { Icon(Icons.Rounded.Add, contentDescription = null, modifier = Modifier.size(19.dp)) },
                        text = { Text(strings.fabNuevaSolicitud, fontSize = 13.sp, fontWeight = FontWeight.Bold) }
                    )
                }
                RolUsuario.TECNICO -> {
                    ExtendedFloatingActionButton(
                        onClick = { mostrarEscanerQr = true },
                        shape = RoundedCornerShape(14.dp),
                        containerColor = AzulVariante,
                        contentColor = Color.White,
                        modifier = Modifier.defaultMinSize(minHeight = 46.dp),
                        icon = { Icon(Icons.Rounded.QrCodeScanner, contentDescription = null, modifier = Modifier.size(19.dp)) },
                        text = { Text(strings.fabEscanearQr, fontSize = 13.sp, fontWeight = FontWeight.Bold) }
                    )
                }
                RolUsuario.RECEPCIONISTA -> {
                    Column(
                        horizontalAlignment = Alignment.End,
                        verticalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        ExtendedFloatingActionButton(
                            onClick = onNuevaSolicitudClick,
                            shape = RoundedCornerShape(14.dp),
                            containerColor = AzulContenedor,
                            contentColor = colors.acentoBrillante,
                            modifier = Modifier.defaultMinSize(minHeight = 44.dp),
                            icon = { Icon(Icons.Rounded.Add, contentDescription = null, modifier = Modifier.size(18.dp)) },
                            text = { Text(strings.fabNuevaSolicitud, fontSize = 13.sp, fontWeight = FontWeight.Bold) }
                        )
                        ExtendedFloatingActionButton(
                            onClick = { mostrarEscanerQr = true },
                            shape = RoundedCornerShape(14.dp),
                            containerColor = AzulVariante,
                            contentColor = Color.White,
                            modifier = Modifier.defaultMinSize(minHeight = 46.dp),
                            icon = { Icon(Icons.Rounded.QrCodeScanner, contentDescription = null, modifier = Modifier.size(19.dp)) },
                            text = { Text(strings.fabEscanearQr, fontSize = 13.sp, fontWeight = FontWeight.Bold) }
                        )
                    }
                }
                RolUsuario.ADMINISTRADOR -> {}
            }
        }
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
        ) {
            if (rolUsuario == RolUsuario.ADMINISTRADOR) {
                val total = ordenes.size
                val pendientes = ordenes.count {
                    it.estado == EstadoOrden.INGRESADO ||
                            it.estado == EstadoOrden.EN_DIAGNOSTICO ||
                            it.estado == EstadoOrden.COTIZADO_PENDIENTE
                }
                val enTaller = ordenes.count {
                    it.estado == EstadoOrden.APROBADO ||
                            it.estado == EstadoOrden.EN_REPARACION
                }
                val finalizados = ordenes.count {
                    it.estado == EstadoOrden.LISTO_PARA_ENTREGA ||
                            it.estado == EstadoOrden.ENTREGADO ||
                            it.estado == EstadoOrden.RECHAZADO
                }

                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 10.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    KpiCard(
                        titulo = strings.kpiTotal,
                        valor = "$total",
                        color = EstadoAzul,
                        icono = Icons.Rounded.Assignment,
                        simboloForma = "●",
                        reforzado = configActual.indicadoresReforzados,
                        altoContraste = configActual.altoContraste,
                        modifier = Modifier.weight(1f)
                    )
                    KpiCard(
                        titulo = strings.kpiPendientes,
                        valor = "$pendientes",
                        color = EstadoRojo,
                        icono = Icons.Rounded.WarningAmber,
                        simboloForma = "▲",
                        reforzado = configActual.indicadoresReforzados,
                        altoContraste = configActual.altoContraste,
                        modifier = Modifier.weight(1f)
                    )
                    KpiCard(
                        titulo = strings.kpiEnTaller,
                        valor = "$enTaller",
                        color = EstadoAzul,
                        icono = Icons.Rounded.Build,
                        simboloForma = "⚙",
                        reforzado = configActual.indicadoresReforzados,
                        altoContraste = configActual.altoContraste,
                        modifier = Modifier.weight(1f)
                    )
                    KpiCard(
                        titulo = strings.kpiListos,
                        valor = "$finalizados",
                        color = EstadoVerde,
                        icono = Icons.Rounded.CheckCircle,
                        simboloForma = "✓",
                        reforzado = configActual.indicadoresReforzados,
                        altoContraste = configActual.altoContraste,
                        modifier = Modifier.weight(1f)
                    )
                }

                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState())
                        .padding(horizontal = 16.dp, vertical = 2.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    FilterChip(
                        selected = filtroEstadoAdmin == null,
                        onClick = { filtroEstadoAdmin = null },
                        shape = RoundedCornerShape(50),
                        colors = FilterChipDefaults.filterChipColors(
                            containerColor = GrisSuperficie,
                            labelColor = TextoSecundario,
                            selectedContainerColor = AzulContenedor,
                            selectedLabelColor = colors.acentoBrillante
                        ),
                        border = FilterChipDefaults.filterChipBorder(
                            enabled = true,
                            selected = filtroEstadoAdmin == null,
                            borderColor = GrisBorde,
                            selectedBorderColor = AzulVariante
                        ),
                        label = {
                            Text(
                                "${strings.filtroTodos} (${ordenes.size})",
                                fontSize = 12.sp,
                                fontWeight = if (configActual.textoNegrita) FontWeight.Bold else FontWeight.Medium
                            )
                        }
                    )
                    EstadoOrden.values().forEach { estadoOpcion ->
                        val cantidad = ordenes.count { it.estado == estadoOpcion }
                        if (cantidad > 0) {
                            val seleccionado = filtroEstadoAdmin == estadoOpcion
                            val nombreEstado = strings.nombreEstado(
                                estadoOpcion,
                                configActual.idioma == IdiomaApp.EN
                            )
                            FilterChip(
                                selected = seleccionado,
                                onClick = {
                                    filtroEstadoAdmin = if (seleccionado) null else estadoOpcion
                                },
                                shape = RoundedCornerShape(50),
                                colors = FilterChipDefaults.filterChipColors(
                                    containerColor = GrisSuperficie,
                                    labelColor = TextoSecundario,
                                    selectedContainerColor = AzulContenedor,
                                    selectedLabelColor = colors.acentoBrillante
                                ),
                                border = FilterChipDefaults.filterChipBorder(
                                    enabled = true,
                                    selected = seleccionado,
                                    borderColor = GrisBorde,
                                    selectedBorderColor = AzulVariante
                                ),
                                label = {
                                    Text(
                                        "$nombreEstado ($cantidad)",
                                        fontSize = 12.sp,
                                        fontWeight = if (configActual.textoNegrita) FontWeight.Bold else FontWeight.Medium
                                    )
                                }
                            )
                        }
                    }
                }
            }

            // Banner de notificación para el Técnico (respeta Reducir Movimiento)
            val mostrarBanner = rolUsuario == RolUsuario.TECNICO && mensajeNotificacion != null
            if (configActual.reducirMovimiento) {
                if (mostrarBanner) {
                    mensajeNotificacion?.let { textoNotif ->
                        BannerNotificacionTecnico(
                            textoNotif = textoNotif,
                            altoContraste = configActual.altoContraste,
                            textoNegrita = configActual.textoNegrita,
                            onDescartar = onDescartarNotificacion
                        )
                    }
                }
            } else {
                AnimatedVisibility(
                    visible = mostrarBanner,
                    enter = fadeIn() + expandVertically(),
                    exit = fadeOut() + shrinkVertically()
                ) {
                    mensajeNotificacion?.let { textoNotif ->
                        BannerNotificacionTecnico(
                            textoNotif = textoNotif,
                            altoContraste = configActual.altoContraste,
                            textoNegrita = configActual.textoNegrita,
                            onDescartar = onDescartarNotificacion
                        )
                    }
                }
            }

            if (ordenesFiltradas.isEmpty()) {
                Box(
                    modifier = Modifier.fillMaxSize(),
                    contentAlignment = Alignment.Center
                ) {
                    Text(
                        text = strings.sinOrdenesEnVista,
                        fontSize = 13.sp,
                        fontWeight = pesoNormal,
                        color = TextoSecundario
                    )
                }
            } else {
                LazyColumn(
                    contentPadding = PaddingValues(
                        bottom = if (rolUsuario == RolUsuario.RECEPCIONISTA) 136.dp else 86.dp,
                        top = 6.dp
                    ),
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(horizontal = 16.dp)
                ) {
                    if (rolUsuario == RolUsuario.CLIENTE && pendientesCliente.isNotEmpty()) {
                        item {
                            Card(
                                colors = CardDefaults.cardColors(
                                    containerColor = EstadoRojoFondo.copy(alpha = 0.85f)
                                ),
                                border = BorderStroke(
                                    width = if (configActual.altoContraste) 1.5.dp else 1.dp,
                                    color = EstadoRojo.copy(alpha = 0.65f)
                                ),
                                shape = RoundedCornerShape(14.dp),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(vertical = 6.dp)
                            ) {
                                Row(
                                    modifier = Modifier.padding(12.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        imageVector = Icons.Rounded.WarningAmber,
                                        contentDescription = null,
                                        tint = EstadoRojo,
                                        modifier = Modifier.size(22.dp)
                                    )
                                    Spacer(modifier = Modifier.width(10.dp))
                                    Column {
                                        val prefijoAlerta = if (configActual.indicadoresReforzados) "▲ " else ""
                                        Text(
                                            text = "$prefijoAlerta${strings.alertaCotizacionesTitulo} (${pendientesCliente.size})",
                                            fontSize = 13.sp,
                                            fontWeight = FontWeight.Bold,
                                            color = EstadoRojo
                                        )
                                        Text(
                                            text = strings.alertaCotizacionesSubtitulo,
                                            fontSize = 12.sp,
                                            fontWeight = pesoNormal,
                                            color = TextoOscuro
                                        )
                                    }
                                }
                            }
                        }

                        items(pendientesCliente, key = { it.id }) { orden ->
                            TarjetaOrden(
                                orden = orden,
                                nombreEquipo = "${strings.equipoLabel} #${orden.equipoId} · ${strings.requiereAprobacion}",
                                onClick = { onOrdenClick(orden.id) }
                            )
                        }

                        item {
                            Spacer(modifier = Modifier.height(12.dp))
                            Text(
                                text = strings.historialOrdenes,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextoSecundario
                            )
                            Spacer(modifier = Modifier.height(4.dp))
                        }

                        items(otrasOrdenesCliente, key = { it.id }) { orden ->
                            TarjetaOrden(
                                orden = orden,
                                nombreEquipo = "${strings.equipoLabel} #${orden.equipoId}",
                                onClick = { onOrdenClick(orden.id) }
                            )
                        }
                    } else {
                        items(ordenesFiltradas, key = { it.id }) { orden ->
                            TarjetaOrden(
                                orden = orden,
                                nombreEquipo = if (orden.estado == EstadoOrden.INGRESADO && rolUsuario == RolUsuario.TECNICO) {
                                    "${strings.nuevaSolicitudTag} · ${strings.equipoLabel} #${orden.equipoId}"
                                } else {
                                    "${strings.equipoLabel} #${orden.equipoId}"
                                },
                                onClick = { onOrdenClick(orden.id) },
                                onEliminarClick = if (rolUsuario == RolUsuario.ADMINISTRADOR) {
                                    { ordenAEliminar = orden }
                                } else null
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun BannerNotificacionTecnico(
    textoNotif: String,
    altoContraste: Boolean,
    textoNegrita: Boolean,
    onDescartar: () -> Unit
) {
    val strings = LocalAppStrings.current
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp),
        colors = CardDefaults.cardColors(containerColor = AzulContenedor),
        border = BorderStroke(
            width = if (altoContraste) 1.5.dp else 1.dp,
            color = AzulVariante.copy(alpha = 0.7f)
        ),
        shape = RoundedCornerShape(14.dp)
    ) {
        Row(
            modifier = Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Icon(
                imageVector = Icons.Rounded.NotificationsActive,
                contentDescription = null,
                tint = AzulVariante,
                modifier = Modifier.size(20.dp)
            )
            Spacer(modifier = Modifier.width(10.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    strings.bannerNuevaSolicitudTitulo,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextoOscuro
                )
                Text(
                    textoNotif,
                    fontSize = 12.sp,
                    fontWeight = if (textoNegrita) FontWeight.Bold else FontWeight.Normal,
                    color = TextoSecundario
                )
            }
            TextButton(onClick = onDescartar) {
                Text(
                    strings.bannerListoBtn,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold,
                    color = AzulVariante
                )
            }
        }
    }
}

@Composable
private fun KpiCard(
    titulo: String,
    valor: String,
    color: Color,
    icono: ImageVector,
    simboloForma: String,
    reforzado: Boolean,
    altoContraste: Boolean,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier,
        shape = RoundedCornerShape(12.dp),
        border = BorderStroke(if (altoContraste) 1.5.dp else 1.dp, GrisBorde),
        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
    ) {
        Column(
            modifier = Modifier.padding(vertical = 10.dp, horizontal = 8.dp),
            horizontalAlignment = Alignment.Start
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                if (reforzado) {
                    Icon(
                        imageVector = icono,
                        contentDescription = null,
                        tint = color,
                        modifier = Modifier.size(16.dp)
                    )
                    Spacer(modifier = Modifier.width(4.dp))
                }
                Text(
                    text = if (reforzado) "$simboloForma $valor" else valor,
                    fontSize = 17.sp,
                    fontWeight = FontWeight.Bold,
                    color = color
                )
            }
            Text(
                text = titulo,
                fontSize = 11.sp,
                lineHeight = 13.sp,
                fontWeight = FontWeight.SemiBold,
                color = TextoSecundario,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis
            )
        }
    }
}