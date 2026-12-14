package com.example.macmovilcare.ui.screens

import android.Manifest
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.automirrored.rounded.ReceiptLong
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import coil.compose.AsyncImage
import com.example.macmovilcare.model.EstadoOrden
import com.example.macmovilcare.model.IdiomaApp
import com.example.macmovilcare.model.OrdenTrabajo
import com.example.macmovilcare.model.RolUsuario
import com.example.macmovilcare.ui.components.CampoTextoCustom
import com.example.macmovilcare.ui.components.EstadoBadge
import com.example.macmovilcare.ui.theme.*
import java.text.NumberFormat
import java.util.Locale

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun DetalleOrdenScreen(
    orden: OrdenTrabajo?,
    rolUsuario: RolUsuario = RolUsuario.CLIENTE,
    valorDolar: Double = 950.0,
    urlQrRetiro: String? = null,
    onAprobarCotizacion: () -> Unit,
    onRechazarCotizacion: () -> Unit,
    onResponderComoTecnico: (ordenId: String, comentarios: String, monto: Double, detalleCotizacion: String, uriFoto: String?) -> Unit,
    onCambiarEstadoAdmin: (ordenId: String, nuevoEstado: EstadoOrden) -> Unit = { _, _ -> },
    onEliminarOrdenAdmin: (ordenId: String) -> Unit = {},
    onVolver: () -> Unit
) {
    val context = LocalContext.current
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal

    var respuestaTecnica by remember { mutableStateOf("") }
    var montoTexto by remember { mutableStateOf("") }
    var detalleCotizacionTexto by remember { mutableStateOf("") }

    var fotoBitmap by remember { mutableStateOf<Bitmap?>(null) }
    var fotoUri by remember { mutableStateOf<Uri?>(null) }

    var errorGeneral by remember { mutableStateOf<String?>(null) }
    var mensajeExitoTecnico by remember { mutableStateOf<String?>(null) }

    val formatoMoneda = remember { NumberFormat.getIntegerInstance(Locale("es", "CL")) }

    val cameraLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.TakePicturePreview()
    ) { bitmap: Bitmap? ->
        if (bitmap != null) {
            fotoBitmap = bitmap
            fotoUri = null
        }
    }

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { concedido: Boolean ->
        if (concedido) {
            try {
                cameraLauncher.launch(null)
            } catch (e: Exception) {
                errorGeneral = "No se pudo iniciar la cámara en este equipo."
            }
        } else {
            errorGeneral = "Debes autorizar el permiso de la cámara para tomar fotos."
        }
    }

    val galleryLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri: Uri? ->
        if (uri != null) {
            fotoUri = uri
            fotoBitmap = null
        }
    }

    fun abrirCamaraConPermiso() {
        val permiso = Manifest.permission.CAMERA
        val tienePermiso = ContextCompat.checkSelfPermission(context, permiso) == PackageManager.PERMISSION_GRANTED
        if (tienePermiso) {
            try {
                cameraLauncher.launch(null)
            } catch (e: Exception) {
                errorGeneral = "No se pudo abrir la cámara."
            }
        } else {
            permissionLauncher.launch(permiso)
        }
    }

    Scaffold(
        containerColor = GrisFondo,
        topBar = {
            TopAppBar(
                colors = TopAppBarDefaults.topAppBarColors(containerColor = colors.topBarInicio),
                title = {
                    Text(
                        text = if (orden != null) "${strings.ordenLabel} #${orden.id}" else strings.detalleOrdenDefault,
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        color = colors.topBarTexto
                    )
                },
                navigationIcon = {
                    IconButton(onClick = onVolver) {
                        Icon(
                            Icons.AutoMirrored.Rounded.ArrowBack,
                            contentDescription = strings.volver,
                            tint = colors.topBarTexto
                        )
                    }
                }
            )
        }
    ) { innerPadding ->
        if (orden == null) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(innerPadding),
                contentAlignment = Alignment.Center
            ) {
                CircularProgressIndicator(color = AzulVariante)
            }
        } else {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(innerPadding)
                    .padding(16.dp)
                    .verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                // Tarjeta principal de la Orden
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(16.dp),
                    border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                    colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                ) {
                    Column(modifier = Modifier.padding(16.dp)) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = "${strings.equipoLabel} #${orden.equipoId}",
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                                Text(
                                    text = "${strings.ingresoLabel} ${orden.fechaIngreso}",
                                    fontSize = 12.sp,
                                    fontWeight = pesoNormal,
                                    color = TextoSecundario
                                )
                            }
                            Spacer(modifier = Modifier.width(8.dp))
                            EstadoBadge(estado = orden.estado)
                        }

                        Spacer(modifier = Modifier.height(12.dp))
                        HorizontalDivider(color = GrisBorde.copy(alpha = 0.6f))
                        Spacer(modifier = Modifier.height(10.dp))

                        Text(
                            text = strings.diagnosticoYComentarios,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold,
                            color = TextoSecundario
                        )
                        Spacer(modifier = Modifier.height(4.dp))
                        Text(
                            text = orden.diagnostico ?: strings.pendienteRevisionTecnica,
                            fontSize = 14.sp,
                            fontWeight = pesoNormal,
                            color = TextoOscuro
                        )
                    }
                }

                // TARJETA QR EN TIEMPO REAL PARA EL CLIENTE
                if (urlQrRetiro != null && (
                            orden.estado == EstadoOrden.APROBADO ||
                                    orden.estado == EstadoOrden.EN_REPARACION ||
                                    orden.estado == EstadoOrden.LISTO_PARA_ENTREGA ||
                                    orden.estado == EstadoOrden.ENTREGADO
                            )
                ) {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(1.5.dp, AzulVariante),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(18.dp),
                            horizontalAlignment = Alignment.CenterHorizontally
                        ) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(
                                    imageVector = Icons.Rounded.QrCode2,
                                    contentDescription = null,
                                    tint = colors.acentoBrillante,
                                    modifier = Modifier.size(22.dp)
                                )
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    text = strings.paseDigitalQrTitulo,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = colors.acentoBrillante
                                )
                            }

                            Spacer(modifier = Modifier.height(6.dp))

                            Text(
                                text = if (orden.estado == EstadoOrden.ENTREGADO) {
                                    strings.qrRetiradoExito
                                } else {
                                    strings.qrPresentarEnTaller
                                },
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario,
                                textAlign = TextAlign.Center
                            )

                            Spacer(modifier = Modifier.height(14.dp))

                            Surface(
                                shape = RoundedCornerShape(14.dp),
                                color = Color.White,
                                border = BorderStroke(1.dp, GrisBorde),
                                modifier = Modifier.size(200.dp)
                            ) {
                                AsyncImage(
                                    model = urlQrRetiro,
                                    contentDescription = "QR #${orden.id}",
                                    contentScale = ContentScale.Fit,
                                    modifier = Modifier
                                        .fillMaxSize()
                                        .padding(10.dp)
                                )
                            }

                            Spacer(modifier = Modifier.height(10.dp))

                            Text(
                                text = "${strings.ordenLabel.uppercase()} #${orden.id} · ${strings.qrSincronizadoNube}",
                                fontSize = 11.sp,
                                fontWeight = FontWeight.Bold,
                                color = AzulVariante
                            )
                        }
                    }
                }

                // Vista Técnico: Elaborar Cotización
                if (rolUsuario == RolUsuario.TECNICO && (orden.estado == EstadoOrden.INGRESADO || orden.estado == EstadoOrden.EN_DIAGNOSTICO)) {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(1.dp, AzulVariante.copy(alpha = 0.65f)),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(modifier = Modifier.padding(16.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(Icons.Rounded.Build, contentDescription = null, tint = AzulVariante, modifier = Modifier.size(19.dp))
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    strings.elaborarCotizacionTitulo,
                                    fontSize = 15.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                            }
                            Text(
                                strings.elaborarCotizacionSubtitulo,
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario
                            )

                            Spacer(modifier = Modifier.height(12.dp))

                            CampoTextoCustom(
                                valor = respuestaTecnica,
                                onValueChange = {
                                    respuestaTecnica = it
                                    errorGeneral = null
                                },
                                label = strings.labelDiagnosticoTecnico,
                                singleLine = false,
                                minLines = 2
                            )

                            Spacer(modifier = Modifier.height(10.dp))

                            OutlinedTextField(
                                value = montoTexto,
                                onValueChange = {
                                    montoTexto = it
                                    errorGeneral = null
                                },
                                label = { Text(strings.labelMontoCotizacion, fontSize = 13.sp) },
                                textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                                placeholder = { Text("Ej: 89000", fontSize = 13.sp) },
                                leadingIcon = { Icon(Icons.Rounded.AttachMoney, contentDescription = null, tint = AzulVariante, modifier = Modifier.size(20.dp)) },
                                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                                shape = RoundedCornerShape(12.dp),
                                colors = OutlinedTextFieldDefaults.colors(
                                    focusedBorderColor = AzulVariante,
                                    unfocusedBorderColor = GrisBorde,
                                    focusedLabelColor = AzulVariante,
                                    unfocusedLabelColor = TextoSecundario,
                                    focusedContainerColor = colors.inputFondo,
                                    unfocusedContainerColor = colors.inputFondo
                                ),
                                modifier = Modifier.fillMaxWidth()
                            )

                            val montoNumPreview = montoTexto.replace(".", "").replace(",", "").toDoubleOrNull() ?: 0.0
                            val enDolaresPreview = if (valorDolar > 0) montoNumPreview / valorDolar else 0.0
                            Spacer(modifier = Modifier.height(6.dp))
                            Surface(
                                shape = RoundedCornerShape(9.dp),
                                color = AzulContenedor,
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Text(
                                    text = "${strings.dolarHoy} $${valorDolar.toInt()} CLP  ·  ${strings.equivalenteUsd} US$ ${String.format(Locale.US, "%.2f", enDolaresPreview)}",
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = colors.acentoBrillante,
                                    modifier = Modifier.padding(horizontal = 12.dp, vertical = 7.dp)
                                )
                            }

                            Spacer(modifier = Modifier.height(10.dp))

                            CampoTextoCustom(
                                valor = detalleCotizacionTexto,
                                onValueChange = {
                                    detalleCotizacionTexto = it
                                    errorGeneral = null
                                },
                                label = strings.labelDetalleRepuestos,
                                singleLine = false,
                                minLines = 2
                            )

                            Spacer(modifier = Modifier.height(12.dp))

                            Text(
                                strings.evidenciaFotografica,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextoSecundario
                            )
                            Spacer(modifier = Modifier.height(6.dp))

                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                OutlinedButton(
                                    onClick = { abrirCamaraConPermiso() },
                                    shape = RoundedCornerShape(10.dp),
                                    border = BorderStroke(1.dp, GrisBorde),
                                    colors = ButtonDefaults.outlinedButtonColors(containerColor = colors.inputFondo),
                                    modifier = Modifier
                                        .weight(1f)
                                        .defaultMinSize(minHeight = 40.dp)
                                ) {
                                    Icon(Icons.Rounded.CameraAlt, contentDescription = null, modifier = Modifier.size(16.dp), tint = TextoOscuro)
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(strings.btnCamara, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = TextoOscuro)
                                }

                                OutlinedButton(
                                    onClick = { galleryLauncher.launch("image/*") },
                                    shape = RoundedCornerShape(10.dp),
                                    border = BorderStroke(1.dp, GrisBorde),
                                    colors = ButtonDefaults.outlinedButtonColors(containerColor = colors.inputFondo),
                                    modifier = Modifier
                                        .weight(1f)
                                        .defaultMinSize(minHeight = 40.dp)
                                ) {
                                    Icon(Icons.Rounded.PhotoLibrary, contentDescription = null, modifier = Modifier.size(16.dp), tint = TextoOscuro)
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(strings.btnGaleria, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = TextoOscuro)
                                }
                            }

                            fotoBitmap?.let { bmp ->
                                Spacer(modifier = Modifier.height(10.dp))
                                Image(
                                    bitmap = bmp.asImageBitmap(),
                                    contentDescription = strings.evidenciaFotografica,
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .height(170.dp)
                                        .clip(RoundedCornerShape(12.dp))
                                        .border(1.dp, GrisBorde, RoundedCornerShape(12.dp)),
                                    contentScale = ContentScale.Crop
                                )
                            }

                            fotoUri?.let { uri ->
                                Spacer(modifier = Modifier.height(6.dp))
                                Text(
                                    text = "${strings.archivoAdjunto} ${uri.lastPathSegment}",
                                    fontSize = 12.sp,
                                    color = AzulVariante
                                )
                            }

                            errorGeneral?.let {
                                Spacer(modifier = Modifier.height(6.dp))
                                Text(it, color = MaterialTheme.colorScheme.error, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                            }

                            Spacer(modifier = Modifier.height(16.dp))

                            Button(
                                onClick = {
                                    val montoLimpio = montoTexto
                                        .replace(".", "")
                                        .replace(",", "")
                                        .replace("$", "")
                                        .trim()
                                    val montoNum = montoLimpio.toDoubleOrNull()

                                    if (respuestaTecnica.isBlank() || detalleCotizacionTexto.isBlank() || montoNum == null || montoNum <= 0) {
                                        errorGeneral = strings.errorCamposCotizacion
                                    } else {
                                        val fotoReferencia = when {
                                            fotoBitmap != null -> "camara_captura_${System.currentTimeMillis()}.jpg"
                                            fotoUri != null -> fotoUri.toString()
                                            else -> null
                                        }

                                        onResponderComoTecnico(
                                            orden.id,
                                            respuestaTecnica,
                                            montoNum,
                                            detalleCotizacionTexto,
                                            fotoReferencia
                                        )
                                        mensajeExitoTecnico = strings.exitoCotizacionEnviada
                                    }
                                },
                                shape = RoundedCornerShape(12.dp),
                                contentPadding = PaddingValues(0.dp),
                                colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .defaultMinSize(minHeight = 46.dp)
                                    .clip(RoundedCornerShape(12.dp))
                                    .background(
                                        brush = Brush.horizontalGradient(
                                            colors = listOf(colors.azulVariante, colors.topBarFin)
                                        )
                                    )
                            ) {
                                Text(strings.btnEnviarCotizacion, fontSize = 14.sp, fontWeight = FontWeight.Bold, color = Color.White)
                            }

                            mensajeExitoTecnico?.let {
                                Spacer(modifier = Modifier.height(6.dp))
                                Text(it, color = colors.acentoBrillante, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                            }
                        }
                    }
                }

                // Cotización y botones Aprobar / Rechazar del Cliente
                orden.cotizacion?.let { cotizacion ->
                    val montoFormateado = formatoMoneda.format(cotizacion.montoTotal)
                    val montoEnUsd = if (valorDolar > 0) cotizacion.montoTotal / valorDolar else 0.0

                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(modifier = Modifier.padding(16.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(Icons.AutoMirrored.Rounded.ReceiptLong, contentDescription = null, tint = AzulVariante, modifier = Modifier.size(19.dp))
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    strings.presupuestoReparacionTitulo,
                                    fontSize = 15.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                            }

                            Spacer(modifier = Modifier.height(10.dp))

                            Text(
                                text = "$$montoFormateado CLP",
                                fontSize = 20.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.acentoBrillante
                            )
                            Text(
                                text = "${strings.referenciaUsd} US$ ${String.format(Locale.US, "%.2f", montoEnUsd)} (${strings.dolarHoy} $${valorDolar.toInt()} CLP)",
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario
                            )

                            Spacer(modifier = Modifier.height(8.dp))
                            Text(
                                text = cotizacion.detalleServicios,
                                fontSize = 14.sp,
                                fontWeight = pesoNormal,
                                color = TextoOscuro
                            )

                            Spacer(modifier = Modifier.height(8.dp))
                            Text(
                                text = "${strings.autorizacionLabel} ${cotizacion.estadoAutorizacion}",
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextoSecundario
                            )

                            if (rolUsuario == RolUsuario.CLIENTE && cotizacion.estadoAutorizacion == "PENDIENTE") {
                                Spacer(modifier = Modifier.height(12.dp))
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                                ) {
                                    Button(
                                        onClick = onAprobarCotizacion,
                                        shape = RoundedCornerShape(10.dp),
                                        colors = ButtonDefaults.buttonColors(containerColor = AzulVariante),
                                        modifier = Modifier
                                            .weight(1.2f)
                                            .defaultMinSize(minHeight = 42.dp)
                                    ) {
                                        Icon(Icons.Rounded.CheckCircle, contentDescription = null, modifier = Modifier.size(16.dp))
                                        Spacer(modifier = Modifier.width(6.dp))
                                        Text(strings.btnAprobarYGenerarQr, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                                    }
                                    OutlinedButton(
                                        onClick = onRechazarCotizacion,
                                        shape = RoundedCornerShape(10.dp),
                                        border = BorderStroke(1.dp, GrisBorde),
                                        modifier = Modifier
                                            .weight(0.8f)
                                            .defaultMinSize(minHeight = 42.dp)
                                    ) {
                                        Text(strings.btnRechazar, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = TextoOscuro)
                                    }
                                }
                            } else if (rolUsuario != RolUsuario.CLIENTE) {
                                Spacer(modifier = Modifier.height(6.dp))
                                Text(
                                    text = strings.soloClientePuedeAutorizar,
                                    fontSize = 12.sp,
                                    fontWeight = pesoNormal,
                                    color = TextoSecundario
                                )
                            }
                        }
                    }
                }

                if (rolUsuario == RolUsuario.ADMINISTRADOR) {
                    var menuEstadosExpandido by remember { mutableStateOf(false) }
                    var confirmarBorradoDetalle by remember { mutableStateOf(false) }

                    if (confirmarBorradoDetalle) {
                        AlertDialog(
                            onDismissRequest = { confirmarBorradoDetalle = false },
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
                                    strings.confirmarEliminarDetalleMsg,
                                    fontSize = 13.sp,
                                    fontWeight = pesoNormal,
                                    color = TextoSecundario
                                )
                            },
                            confirmButton = {
                                Button(
                                    onClick = {
                                        confirmarBorradoDetalle = false
                                        onEliminarOrdenAdmin(orden.id)
                                        onVolver()
                                    },
                                    shape = RoundedCornerShape(10.dp),
                                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.error)
                                ) {
                                    Text(strings.btnSiEliminar, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                                }
                            },
                            dismissButton = {
                                TextButton(onClick = { confirmarBorradoDetalle = false }) {
                                    Text(strings.cancelar, fontSize = 13.sp, color = TextoSecundario)
                                }
                            }
                        )
                    }

                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(modifier = Modifier.padding(16.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(Icons.Rounded.AdminPanelSettings, contentDescription = null, tint = AzulVariante, modifier = Modifier.size(19.dp))
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    strings.controlAdminTitulo,
                                    fontSize = 15.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                            }
                            Text(
                                text = strings.controlAdminSubtitulo,
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario
                            )

                            Spacer(modifier = Modifier.height(12.dp))

                            Box(modifier = Modifier.fillMaxWidth()) {
                                OutlinedButton(
                                    onClick = { menuEstadosExpandido = true },
                                    shape = RoundedCornerShape(10.dp),
                                    border = BorderStroke(1.dp, AzulVariante.copy(alpha = 0.7f)),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 42.dp)
                                ) {
                                    Text(
                                        "${strings.estadoActualLabel} ${strings.nombreEstado(orden.estado, config.idioma == IdiomaApp.EN)}",
                                        fontSize = 13.sp,
                                        fontWeight = FontWeight.Bold,
                                        color = colors.acentoBrillante
                                    )
                                }

                                DropdownMenu(
                                    expanded = menuEstadosExpandido,
                                    onDismissRequest = { menuEstadosExpandido = false }
                                ) {
                                    EstadoOrden.values().forEach { estadoOpcion ->
                                        DropdownMenuItem(
                                            text = {
                                                Text(
                                                    strings.nombreEstado(estadoOpcion, config.idioma == IdiomaApp.EN),
                                                    fontSize = 13.sp
                                                )
                                            },
                                            onClick = {
                                                menuEstadosExpandido = false
                                                onCambiarEstadoAdmin(orden.id, estadoOpcion)
                                            }
                                        )
                                    }
                                }
                            }

                            Spacer(modifier = Modifier.height(8.dp))

                            OutlinedButton(
                                onClick = { confirmarBorradoDetalle = true },
                                shape = RoundedCornerShape(10.dp),
                                border = BorderStroke(1.dp, MaterialTheme.colorScheme.error.copy(alpha = 0.7f)),
                                colors = ButtonDefaults.outlinedButtonColors(contentColor = MaterialTheme.colorScheme.error),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .defaultMinSize(minHeight = 42.dp)
                            ) {
                                Icon(Icons.Rounded.DeleteOutline, contentDescription = null, modifier = Modifier.size(17.dp))
                                Spacer(modifier = Modifier.width(6.dp))
                                Text(strings.btnEliminarOrdenYEstado, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                            }
                        }
                    }
                }
            }
        }
    }
}