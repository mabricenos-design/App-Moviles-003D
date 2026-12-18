package com.example.macmovilcare.ui.screens

import android.Manifest
import android.content.Context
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
import androidx.compose.foundation.shape.CircleShape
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
import androidx.compose.ui.graphics.luminance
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
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.io.FileOutputStream
import java.text.NumberFormat
import java.util.Locale

@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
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
    val scope = rememberCoroutineScope()
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val esIngles = config.idioma == IdiomaApp.EN
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
    val esAltoContrasteOscuro = config.altoContraste && !colors.esModoClaro
    val textoSobreAcento = if (colors.azulVariante.luminance() > 0.5f) Color.Black else Color.White
    val fondoGradienteBoton = if (esAltoContrasteOscuro) {
        Modifier.background(colors.azulVariante)
    } else {
        Modifier.background(
            brush = Brush.horizontalGradient(
                colors = listOf(colors.azulVariante, colors.topBarFin)
            )
        )
    }
    val textoSobreGradiente = if (esAltoContrasteOscuro) textoSobreAcento else Color.White

    var respuestaTecnica by remember(orden?.id) { mutableStateOf("") }
    var montoTexto by remember(orden?.id) { mutableStateOf("") }
    var detalleCotizacionTexto by remember(orden?.id) { mutableStateOf("") }

    var fotoBitmap by remember(orden?.id) { mutableStateOf<Bitmap?>(null) }
    var fotoUri by remember(orden?.id) { mutableStateOf<Uri?>(null) }
    var guardandoFoto by remember(orden?.id) { mutableStateOf(false) }

    var errorGeneral by remember(orden?.id) { mutableStateOf<String?>(null) }
    var mensajeExitoTecnico by remember(orden?.id) { mutableStateOf<String?>(null) }
    var reintentoQr by remember(orden?.id, urlQrRetiro) { mutableIntStateOf(0) }
    var errorCargaQr by remember(orden?.id, urlQrRetiro, reintentoQr) { mutableStateOf(false) }

    val formatoMoneda = remember {
        NumberFormat.getIntegerInstance(Locale.forLanguageTag("es-CL"))
    }

    val cameraLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.TakePicturePreview()
    ) { bitmap: Bitmap? ->
        if (bitmap != null) {
            fotoBitmap = bitmap
            fotoUri = null
            errorGeneral = null
        }
    }

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { concedido: Boolean ->
        if (concedido) {
            try {
                cameraLauncher.launch(null)
            } catch (_: Exception) {
                errorGeneral = if (esIngles) {
                    "Could not start the camera on this device."
                } else {
                    "No se pudo iniciar la cámara en este equipo."
                }
            }
        } else {
            errorGeneral = if (esIngles) {
                "Camera permission is required to take photos."
            } else {
                "Debes autorizar el permiso de la cámara para tomar fotos."
            }
        }
    }

    val galleryLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri: Uri? ->
        if (uri != null) {
            fotoUri = uri
            fotoBitmap = null
            errorGeneral = null
        }
    }

    fun abrirCamaraConPermiso() {
        val permiso = Manifest.permission.CAMERA
        val tienePermiso = ContextCompat.checkSelfPermission(context, permiso) == PackageManager.PERMISSION_GRANTED
        if (tienePermiso) {
            try {
                cameraLauncher.launch(null)
            } catch (_: Exception) {
                errorGeneral = if (esIngles) {
                    "Could not open the camera."
                } else {
                    "No se pudo abrir la cámara."
                }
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

                // Confirmación persistente tras enviar la cotización (visible aunque cambie el estado)
                if (rolUsuario == RolUsuario.TECNICO && mensajeExitoTecnico != null) {
                    Surface(
                        shape = RoundedCornerShape(14.dp),
                        color = colors.estadoVerdeFondo,
                        border = BorderStroke(
                            width = if (config.altoContraste) 1.5.dp else 1.dp,
                            color = colors.estadoVerde
                        ),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Row(
                            modifier = Modifier.padding(14.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.CheckCircle,
                                contentDescription = null,
                                tint = colors.estadoVerde,
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(modifier = Modifier.width(10.dp))
                            Text(
                                text = mensajeExitoTecnico.orEmpty(),
                                color = colors.textoOscuro,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold
                            )
                        }
                    }
                }

                // TARJETA QR EN TIEMPO REAL (exclusiva del CLIENTE)
                if (rolUsuario == RolUsuario.CLIENTE && urlQrRetiro != null && (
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
                                if (errorCargaQr) {
                                    Column(
                                        modifier = Modifier
                                            .fillMaxSize()
                                            .padding(14.dp),
                                        verticalArrangement = Arrangement.Center,
                                        horizontalAlignment = Alignment.CenterHorizontally
                                    ) {
                                        Icon(
                                            imageVector = Icons.Rounded.CloudOff,
                                            contentDescription = null,
                                            tint = Color(0xFF475569),
                                            modifier = Modifier.size(34.dp)
                                        )
                                        Spacer(modifier = Modifier.height(6.dp))
                                        Text(
                                            text = if (esIngles) {
                                                "Could not load QR code. Check connection."
                                            } else {
                                                "No se pudo cargar el QR. Revisa tu conexión."
                                            },
                                            fontSize = 11.sp,
                                            color = Color(0xFF334155),
                                            textAlign = TextAlign.Center
                                        )
                                        TextButton(onClick = { reintentoQr++ }) {
                                            Text(
                                                text = if (esIngles) "Retry" else "Reintentar",
                                                fontSize = 12.sp,
                                                fontWeight = FontWeight.Bold,
                                                color = Color(0xFF0F766E)
                                            )
                                        }
                                    }
                                } else {
                                    key(reintentoQr) {
                                        AsyncImage(
                                            model = urlQrRetiro,
                                            contentDescription = "QR #${orden.id}",
                                            contentScale = ContentScale.Fit,
                                            onError = { errorCargaQr = true },
                                            modifier = Modifier
                                                .fillMaxSize()
                                                .padding(10.dp)
                                        )
                                    }
                                }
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
                                leadingIcon = {
                                    Icon(
                                        Icons.Rounded.AttachMoney,
                                        contentDescription = null,
                                        tint = AzulVariante,
                                        modifier = Modifier.size(20.dp)
                                    )
                                },
                                singleLine = true,
                                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                                shape = RoundedCornerShape(12.dp),
                                colors = OutlinedTextFieldDefaults.colors(
                                    focusedBorderColor = AzulVariante,
                                    unfocusedBorderColor = GrisBorde,
                                    focusedLabelColor = AzulVariante,
                                    unfocusedLabelColor = TextoSecundario,
                                    focusedContainerColor = colors.inputFondo,
                                    unfocusedContainerColor = colors.inputFondo,
                                    errorContainerColor = colors.inputFondo,
                                    cursorColor = AzulVariante
                                ),
                                modifier = Modifier.fillMaxWidth()
                            )

                            val montoNumPreview = parsearMontoClp(montoTexto) ?: 0.0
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
                                    enabled = !guardandoFoto,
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
                                    enabled = !guardandoFoto,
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
                                Box(modifier = Modifier.fillMaxWidth()) {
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
                                    BotonQuitarFoto(
                                        descripcion = if (esIngles) "Remove photo" else "Quitar foto",
                                        onClick = {
                                            fotoBitmap = null
                                            errorGeneral = null
                                        },
                                        modifier = Modifier
                                            .align(Alignment.TopEnd)
                                            .padding(8.dp)
                                    )
                                }
                            }

                            fotoUri?.let { uri ->
                                Spacer(modifier = Modifier.height(10.dp))
                                EvidenciaImagen(
                                    model = uri,
                                    descripcion = strings.evidenciaFotografica,
                                    esIngles = esIngles,
                                    onQuitar = {
                                        fotoUri = null
                                        errorGeneral = null
                                    }
                                )
                                Spacer(modifier = Modifier.height(4.dp))
                                Text(
                                    text = "${strings.archivoAdjunto} ${uri.lastPathSegment ?: uri.toString()}",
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
                                    val montoNum = parsearMontoClp(montoTexto)
                                    if (respuestaTecnica.isBlank() || detalleCotizacionTexto.isBlank() || montoNum == null) {
                                        errorGeneral = strings.errorCamposCotizacion
                                        return@Button
                                    }

                                    scope.launch {
                                        guardandoFoto = true
                                        val bmpActual = fotoBitmap
                                        val uriActual = fotoUri
                                        val hayFoto = bmpActual != null || uriActual != null
                                        val fotoReferencia = if (hayFoto) {
                                            withContext(Dispatchers.IO) {
                                                guardarEvidenciaEnArchivos(context, orden.id, bmpActual, uriActual)
                                            }
                                        } else {
                                            null
                                        }
                                        guardandoFoto = false

                                        if (hayFoto && fotoReferencia == null) {
                                            errorGeneral = if (esIngles) {
                                                "Could not save the selected photo. Try again or remove it."
                                            } else {
                                                "No se pudo guardar la foto seleccionada. Intenta nuevamente o quítala."
                                            }
                                            return@launch
                                        }

                                        onResponderComoTecnico(
                                            orden.id,
                                            respuestaTecnica,
                                            montoNum,
                                            detalleCotizacionTexto,
                                            fotoReferencia
                                        )
                                        fotoBitmap = null
                                        fotoUri = null
                                        mensajeExitoTecnico = strings.exitoCotizacionEnviada
                                    }
                                },
                                enabled = !guardandoFoto,
                                shape = RoundedCornerShape(12.dp),
                                contentPadding = PaddingValues(0.dp),
                                colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .defaultMinSize(minHeight = 46.dp)
                                    .clip(RoundedCornerShape(12.dp))
                                    .then(fondoGradienteBoton)
                            ) {
                                if (guardandoFoto) {
                                    CircularProgressIndicator(
                                        color = textoSobreGradiente,
                                        strokeWidth = 2.dp,
                                        modifier = Modifier.size(20.dp)
                                    )
                                } else {
                                    Text(
                                        strings.btnEnviarCotizacion,
                                        fontSize = 14.sp,
                                        fontWeight = FontWeight.Bold,
                                        color = textoSobreGradiente
                                    )
                                }
                            }
                        }
                    }
                }

                // Vista Técnico: Avanzar estado tras aprobación del cliente
                if (rolUsuario == RolUsuario.TECNICO && (
                            orden.estado == EstadoOrden.APROBADO ||
                                    orden.estado == EstadoOrden.EN_REPARACION
                            )
                ) {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, AzulVariante.copy(alpha = 0.7f)),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(
                            modifier = Modifier.padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(
                                    imageVector = Icons.Rounded.Engineering,
                                    contentDescription = null,
                                    tint = AzulVariante,
                                    modifier = Modifier.size(20.dp)
                                )
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    text = if (esIngles) "Repair Progress" else "Avance de Reparación",
                                    fontSize = 15.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                            }
                            Text(
                                text = if (esIngles) {
                                    "Update the workshop progress so the client knows when to pick up the device."
                                } else {
                                    "Actualiza el avance del taller para avisar al cliente cuándo puede retirar el equipo."
                                },
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario
                            )

                            if (orden.estado == EstadoOrden.APROBADO) {
                                Button(
                                    onClick = { onCambiarEstadoAdmin(orden.id, EstadoOrden.EN_REPARACION) },
                                    shape = RoundedCornerShape(10.dp),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = AzulVariante,
                                        contentColor = textoSobreAcento
                                    ),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 42.dp)
                                ) {
                                    Icon(Icons.Rounded.PlayArrow, contentDescription = null, modifier = Modifier.size(18.dp))
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(
                                        text = if (esIngles) "Start Repair" else "Iniciar Reparación",
                                        fontSize = 13.sp,
                                        fontWeight = FontWeight.Bold
                                    )
                                }

                                OutlinedButton(
                                    onClick = { onCambiarEstadoAdmin(orden.id, EstadoOrden.LISTO_PARA_ENTREGA) },
                                    shape = RoundedCornerShape(10.dp),
                                    border = BorderStroke(1.dp, GrisBorde),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 42.dp)
                                ) {
                                    Icon(Icons.Rounded.TaskAlt, contentDescription = null, modifier = Modifier.size(17.dp), tint = TextoOscuro)
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(
                                        text = if (esIngles) "Mark Ready for Pickup" else "Marcar Listo para Entrega",
                                        fontSize = 13.sp,
                                        fontWeight = FontWeight.SemiBold,
                                        color = TextoOscuro
                                    )
                                }
                            } else {
                                Button(
                                    onClick = { onCambiarEstadoAdmin(orden.id, EstadoOrden.LISTO_PARA_ENTREGA) },
                                    shape = RoundedCornerShape(10.dp),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = AzulVariante,
                                        contentColor = textoSobreAcento
                                    ),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 42.dp)
                                ) {
                                    Icon(Icons.Rounded.TaskAlt, contentDescription = null, modifier = Modifier.size(18.dp))
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(
                                        text = if (esIngles) "Mark Ready for Pickup" else "Marcar Listo para Entrega",
                                        fontSize = 13.sp,
                                        fontWeight = FontWeight.Bold
                                    )
                                }
                            }
                        }
                    }
                }

                // Cotización y botones Aprobar / Rechazar del Cliente
                orden.cotizacion?.let { cotizacion ->
                    val montoFormateado = formatoMoneda.format(cotizacion.montoTotal)
                    val montoEnUsd = if (valorDolar > 0) cotizacion.montoTotal / valorDolar else 0.0
                    val estadoAutorizacionTraducido = when (cotizacion.estadoAutorizacion.uppercase(Locale.ROOT)) {
                        "PENDIENTE" -> if (esIngles) "PENDING" else "PENDIENTE"
                        "APROBADO" -> if (esIngles) "APPROVED" else "APROBADO"
                        "RECHAZADO" -> if (esIngles) "REJECTED" else "RECHAZADO"
                        else -> cotizacion.estadoAutorizacion
                    }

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
                                text = "${strings.autorizacionLabel} $estadoAutorizacionTraducido",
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
                                        colors = ButtonDefaults.buttonColors(
                                            containerColor = AzulVariante,
                                            contentColor = textoSobreAcento
                                        ),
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

                // Evidencias fotográficas adjuntas a la orden
                if (orden.evidencias.isNotEmpty()) {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(
                            modifier = Modifier.padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(12.dp)
                        ) {
                            Text(
                                text = strings.evidenciaFotografica,
                                fontSize = 15.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextoOscuro
                            )
                            orden.evidencias.forEach { ev ->
                                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                    EvidenciaImagen(
                                        model = ev.urlImagenOPathLocal,
                                        descripcion = ev.descripcion,
                                        esIngles = esIngles
                                    )
                                    Text(
                                        text = "${ev.descripcion} · ${ev.fechaRegistro}",
                                        fontSize = 12.sp,
                                        fontWeight = pesoNormal,
                                        color = TextoSecundario
                                    )
                                }
                            }
                        }
                    }
                }

                if (rolUsuario == RolUsuario.ADMINISTRADOR) {
                    var menuEstadosExpandido by remember(orden.id) { mutableStateOf(false) }
                    var confirmarBorradoDetalle by remember(orden.id) { mutableStateOf(false) }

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
                                        "${strings.estadoActualLabel} ${strings.nombreEstado(orden.estado, esIngles)}",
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
                                                    strings.nombreEstado(estadoOpcion, esIngles),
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

                if (rolUsuario == RolUsuario.RECEPCIONISTA) {
                    val estadosMesa = listOf(
                        EstadoOrden.INGRESADO,
                        EstadoOrden.EN_DIAGNOSTICO,
                        EstadoOrden.LISTO_PARA_ENTREGA,
                        EstadoOrden.ENTREGADO
                    )
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(
                            modifier = Modifier.padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(
                                    imageVector = Icons.Rounded.SupportAgent,
                                    contentDescription = null,
                                    tint = AzulVariante,
                                    modifier = Modifier.size(19.dp)
                                )
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    text = strings.controlRecepcionistaTitulo,
                                    fontWeight = FontWeight.Bold,
                                    fontSize = 15.sp,
                                    color = TextoOscuro
                                )
                            }
                            Text(
                                text = strings.controlRecepcionistaSubtitulo,
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario
                            )
                            FlowRow(
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                                verticalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                estadosMesa.forEach { estadoOpcion ->
                                    val activo = orden.estado == estadoOpcion
                                    FilterChip(
                                        selected = activo,
                                        onClick = { onCambiarEstadoAdmin(orden.id, estadoOpcion) },
                                        shape = RoundedCornerShape(50),
                                        colors = FilterChipDefaults.filterChipColors(
                                            containerColor = GrisFondo,
                                            labelColor = TextoSecundario,
                                            selectedContainerColor = AzulContenedor,
                                            selectedLabelColor = colors.acentoBrillante
                                        ),
                                        border = FilterChipDefaults.filterChipBorder(
                                            enabled = true,
                                            selected = activo,
                                            borderColor = GrisBorde,
                                            selectedBorderColor = AzulVariante
                                        ),
                                        label = {
                                            Text(
                                                text = strings.nombreEstado(estadoOpcion, esIngles),
                                                fontSize = 11.sp,
                                                fontWeight = if (activo || config.textoNegrita) FontWeight.Bold else FontWeight.Medium
                                            )
                                        }
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun EvidenciaImagen(
    model: Any,
    descripcion: String,
    esIngles: Boolean,
    onQuitar: (() -> Unit)? = null
) {
    val colors = LocalAppColors.current
    var errorCarga by remember(model) { mutableStateOf(false) }

    Box(modifier = Modifier.fillMaxWidth()) {
        if (errorCarga) {
            Surface(
                shape = RoundedCornerShape(12.dp),
                color = colors.inputFondo,
                border = BorderStroke(1.dp, colors.borde),
                modifier = Modifier
                    .fillMaxWidth()
                    .height(140.dp)
            ) {
                Column(
                    modifier = Modifier.fillMaxSize(),
                    verticalArrangement = Arrangement.Center,
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Icon(
                        imageVector = Icons.Rounded.BrokenImage,
                        contentDescription = null,
                        tint = colors.textoSecundario,
                        modifier = Modifier.size(30.dp)
                    )
                    Spacer(modifier = Modifier.height(6.dp))
                    Text(
                        text = if (esIngles) "Image unavailable" else "Imagen no disponible",
                        fontSize = 12.sp,
                        color = colors.textoSecundario
                    )
                }
            }
        } else {
            AsyncImage(
                model = model,
                contentDescription = descripcion,
                contentScale = ContentScale.Crop,
                onError = { errorCarga = true },
                modifier = Modifier
                    .fillMaxWidth()
                    .height(170.dp)
                    .clip(RoundedCornerShape(12.dp))
                    .border(1.dp, GrisBorde, RoundedCornerShape(12.dp))
            )
        }

        onQuitar?.let { quitar ->
            BotonQuitarFoto(
                descripcion = if (esIngles) "Remove photo" else "Quitar foto",
                onClick = quitar,
                modifier = Modifier
                    .align(Alignment.TopEnd)
                    .padding(8.dp)
            )
        }
    }
}

@Composable
private fun BotonQuitarFoto(
    descripcion: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Surface(
        shape = CircleShape,
        color = Color.Black.copy(alpha = 0.7f),
        modifier = modifier.size(30.dp)
    ) {
        IconButton(onClick = onClick) {
            Icon(
                imageVector = Icons.Rounded.Close,
                contentDescription = descripcion,
                tint = Color.White,
                modifier = Modifier.size(16.dp)
            )
        }
    }
}

private fun parsearMontoClp(texto: String): Double? {
    val limpio = texto
        .replace("$", "")
        .replace(Regex("\\s+"), "")
        .replace(".", "")
        .replace(",", "")
        .trim()
    if (limpio.isEmpty() || !limpio.all { it.isDigit() }) return null
    return limpio.toDoubleOrNull()?.takeIf { it > 0.0 }
}

private fun guardarEvidenciaEnArchivos(
    context: Context,
    ordenId: String,
    bitmap: Bitmap?,
    uri: Uri?
): String? {
    return try {
        val dir = File(context.filesDir, "evidencias").apply {
            if (!exists()) mkdirs()
        }
        val idSeguro = ordenId.replace(Regex("[^A-Za-z0-9_-]"), "_")
        val extension = when {
            bitmap != null -> "jpg"
            uri != null -> when (context.contentResolver.getType(uri)?.lowercase(Locale.ROOT)) {
                "image/png" -> "png"
                "image/webp" -> "webp"
                else -> "jpg"
            }
            else -> return null
        }
        val archivo = File(dir, "evidencia_${idSeguro}_${System.currentTimeMillis()}.$extension")

        when {
            bitmap != null -> {
                FileOutputStream(archivo).use { out ->
                    if (!bitmap.compress(Bitmap.CompressFormat.JPEG, 85, out)) {
                        return null
                    }
                }
            }
            uri != null -> {
                val input = context.contentResolver.openInputStream(uri) ?: return null
                input.use { stream ->
                    FileOutputStream(archivo).use { out ->
                        stream.copyTo(out)
                    }
                }
            }
        }

        if (!archivo.exists() || archivo.length() == 0L) {
            archivo.delete()
            null
        } else {
            Uri.fromFile(archivo).toString()
        }
    } catch (e: Exception) {
        e.printStackTrace()
        null
    }
}