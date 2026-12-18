package com.example.macmovilcare.ui.screens

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.RecuperacionUiState
import com.example.macmovilcare.ui.theme.*

@Composable
fun RecuperarClaveScreen(
    state: RecuperacionUiState,
    onCorreoChange: (String) -> Unit,
    onCodigoChange: (String) -> Unit,
    onNuevaClaveChange: (String) -> Unit,
    onConfirmarClaveChange: (String) -> Unit,
    onSolicitarCodigo: () -> Unit,
    onConfirmarCambio: () -> Unit,
    onVolverALogin: () -> Unit
) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
    val textoSobreAcento = if (colors.azulVariante.luminance() > 0.5f) Color.Black else Color.White

    val coloresCampo = OutlinedTextFieldDefaults.colors(
        focusedBorderColor = AzulVariante,
        unfocusedBorderColor = GrisBorde,
        focusedLabelColor = AzulVariante,
        unfocusedLabelColor = TextoSecundario,
        focusedContainerColor = colors.inputFondo,
        unfocusedContainerColor = colors.inputFondo,
        errorContainerColor = colors.inputFondo,
        cursorColor = AzulVariante
    )

    var claveVisible by remember { mutableStateOf(false) }
    var confirmarVisible by remember { mutableStateOf(false) }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(GrisFondo)
    ) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(180.dp)
                .clip(RoundedCornerShape(bottomStart = 28.dp, bottomEnd = 28.dp))
                .background(
                    brush = Brush.verticalGradient(
                        colors = listOf(colors.topBarInicio, colors.topBarFin)
                    )
                )
        )

        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 20.dp, vertical = 20.dp)
        ) {
            IconButton(onClick = onVolverALogin) {
                Icon(
                    imageVector = Icons.AutoMirrored.Rounded.ArrowBack,
                    contentDescription = strings.volver,
                    tint = colors.topBarTexto
                )
            }

            Text(
                text = strings.recuperarTitulo,
                color = colors.topBarTexto,
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.padding(horizontal = 8.dp)
            )
            Text(
                text = strings.recuperarSubtitulo,
                color = colors.topBarSubtitulo,
                fontSize = 13.sp,
                fontWeight = pesoNormal,
                modifier = Modifier.padding(horizontal = 8.dp)
            )

            Spacer(modifier = Modifier.height(22.dp))

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(22.dp),
                border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
            ) {
                AnimatedContent(
                    targetState = when {
                        state.completado -> 3
                        state.paso == 2 -> 2
                        else -> 1
                    },
                    transitionSpec = { fadeIn() togetherWith fadeOut() },
                    label = "recuperacion_pasos"
                ) { etapa ->
                    Column(
                        modifier = Modifier.padding(22.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        when (etapa) {
                            1 -> {
                                Text(
                                    text = strings.recuperarPaso1Titulo,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                                Text(
                                    text = strings.recuperarPaso1Desc,
                                    fontSize = 12.sp,
                                    fontWeight = pesoNormal,
                                    color = TextoSecundario
                                )

                                OutlinedTextField(
                                    value = state.correo,
                                    onValueChange = onCorreoChange,
                                    label = { Text(strings.campoCorreo, fontSize = 13.sp) },
                                    isError = state.errores.correo != null,
                                    supportingText = state.errores.correo?.let { msg ->
                                        {
                                            Row(verticalAlignment = Alignment.CenterVertically) {
                                                Icon(
                                                    imageVector = Icons.Rounded.ErrorOutline,
                                                    contentDescription = null,
                                                    tint = MaterialTheme.colorScheme.error,
                                                    modifier = Modifier.size(14.dp)
                                                )
                                                Spacer(modifier = Modifier.width(4.dp))
                                                Text(msg, fontSize = 11.sp)
                                            }
                                        }
                                    },
                                    leadingIcon = {
                                        Icon(
                                            imageVector = Icons.Rounded.Email,
                                            contentDescription = null,
                                            tint = if (state.errores.correo != null) MaterialTheme.colorScheme.error else AzulVariante
                                        )
                                    },
                                    singleLine = true,
                                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email),
                                    textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                                    shape = RoundedCornerShape(12.dp),
                                    colors = coloresCampo,
                                    modifier = Modifier.fillMaxWidth()
                                )

                                Button(
                                    onClick = onSolicitarCodigo,
                                    shape = RoundedCornerShape(14.dp),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = AzulVariante,
                                        contentColor = textoSobreAcento
                                    ),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 48.dp)
                                ) {
                                    Icon(Icons.Rounded.LockReset, contentDescription = null)
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Text(strings.recuperarBtnEnviarCodigo, fontWeight = FontWeight.SemiBold)
                                }
                            }

                            2 -> {
                                Text(
                                    text = strings.recuperarPaso2Titulo,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )

                                state.mensajeInfo?.let { info ->
                                    Surface(
                                        shape = RoundedCornerShape(10.dp),
                                        color = colors.azulContenedor,
                                        border = BorderStroke(
                                            width = if (config.altoContraste) 1.5.dp else 1.dp,
                                            color = colors.azulVariante.copy(alpha = 0.7f)
                                        ),
                                        modifier = Modifier.fillMaxWidth()
                                    ) {
                                        Row(
                                            modifier = Modifier.padding(12.dp),
                                            verticalAlignment = Alignment.CenterVertically
                                        ) {
                                            Icon(
                                                Icons.Rounded.Info,
                                                contentDescription = null,
                                                tint = colors.acentoBrillante,
                                                modifier = Modifier.size(18.dp)
                                            )
                                            Spacer(modifier = Modifier.width(8.dp))
                                            Text(
                                                info,
                                                fontSize = 12.sp,
                                                color = colors.textoOscuro,
                                                fontWeight = FontWeight.Medium
                                            )
                                        }
                                    }
                                }

                                OutlinedTextField(
                                    value = state.codigoIngresado,
                                    onValueChange = onCodigoChange,
                                    label = { Text(strings.recuperarCodigoLabel, fontSize = 13.sp) },
                                    isError = state.errores.codigo != null,
                                    supportingText = state.errores.codigo?.let { msg ->
                                        {
                                            Row(verticalAlignment = Alignment.CenterVertically) {
                                                Icon(Icons.Rounded.ErrorOutline, contentDescription = null, tint = MaterialTheme.colorScheme.error, modifier = Modifier.size(14.dp))
                                                Spacer(modifier = Modifier.width(4.dp))
                                                Text(msg, fontSize = 11.sp)
                                            }
                                        }
                                    },
                                    leadingIcon = { Icon(Icons.Rounded.VpnKey, contentDescription = null, tint = AzulVariante) },
                                    singleLine = true,
                                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                                    textStyle = TextStyle(fontSize = 15.sp, color = TextoOscuro, fontWeight = pesoNormal),
                                    shape = RoundedCornerShape(12.dp),
                                    colors = coloresCampo,
                                    modifier = Modifier.fillMaxWidth()
                                )

                                OutlinedTextField(
                                    value = state.nuevaClave,
                                    onValueChange = onNuevaClaveChange,
                                    label = { Text(strings.campoNuevaClave, fontSize = 13.sp) },
                                    isError = state.errores.nuevaClave != null,
                                    supportingText = state.errores.nuevaClave?.let { msg ->
                                        {
                                            Row(verticalAlignment = Alignment.CenterVertically) {
                                                Icon(Icons.Rounded.ErrorOutline, contentDescription = null, tint = MaterialTheme.colorScheme.error, modifier = Modifier.size(14.dp))
                                                Spacer(modifier = Modifier.width(4.dp))
                                                Text(msg, fontSize = 11.sp)
                                            }
                                        }
                                    },
                                    leadingIcon = { Icon(Icons.Rounded.Lock, contentDescription = null, tint = AzulVariante) },
                                    trailingIcon = {
                                        IconButton(onClick = { claveVisible = !claveVisible }) {
                                            Icon(
                                                imageVector = if (claveVisible) Icons.Rounded.VisibilityOff else Icons.Rounded.Visibility,
                                                contentDescription = strings.mostrarClaveDesc,
                                                tint = AzulVariante
                                            )
                                        }
                                    },
                                    singleLine = true,
                                    visualTransformation = if (claveVisible) VisualTransformation.None else PasswordVisualTransformation(),
                                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                                    textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                                    shape = RoundedCornerShape(12.dp),
                                    colors = coloresCampo,
                                    modifier = Modifier.fillMaxWidth()
                                )

                                OutlinedTextField(
                                    value = state.confirmarNuevaClave,
                                    onValueChange = onConfirmarClaveChange,
                                    label = { Text(strings.campoConfirmarNuevaClave, fontSize = 13.sp) },
                                    isError = state.errores.confirmarNuevaClave != null,
                                    supportingText = state.errores.confirmarNuevaClave?.let { msg ->
                                        {
                                            Row(verticalAlignment = Alignment.CenterVertically) {
                                                Icon(Icons.Rounded.ErrorOutline, contentDescription = null, tint = MaterialTheme.colorScheme.error, modifier = Modifier.size(14.dp))
                                                Spacer(modifier = Modifier.width(4.dp))
                                                Text(msg, fontSize = 11.sp)
                                            }
                                        }
                                    },
                                    leadingIcon = { Icon(Icons.Rounded.Lock, contentDescription = null, tint = AzulVariante) },
                                    trailingIcon = {
                                        IconButton(onClick = { confirmarVisible = !confirmarVisible }) {
                                            Icon(
                                                imageVector = if (confirmarVisible) Icons.Rounded.VisibilityOff else Icons.Rounded.Visibility,
                                                contentDescription = strings.mostrarClaveDesc,
                                                tint = AzulVariante
                                            )
                                        }
                                    },
                                    singleLine = true,
                                    visualTransformation = if (confirmarVisible) VisualTransformation.None else PasswordVisualTransformation(),
                                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                                    textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                                    shape = RoundedCornerShape(12.dp),
                                    colors = coloresCampo,
                                    modifier = Modifier.fillMaxWidth()
                                )

                                Button(
                                    onClick = onConfirmarCambio,
                                    shape = RoundedCornerShape(14.dp),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = AzulVariante,
                                        contentColor = textoSobreAcento
                                    ),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 48.dp)
                                ) {
                                    Icon(Icons.Rounded.CheckCircle, contentDescription = null)
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Text(strings.recuperarBtnActualizar, fontWeight = FontWeight.SemiBold)
                                }
                            }

                            else -> {
                                Surface(
                                    shape = RoundedCornerShape(12.dp),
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
                                            modifier = Modifier.size(22.dp)
                                        )
                                        Spacer(modifier = Modifier.width(10.dp))
                                        Text(
                                            text = state.mensajeExito ?: strings.recuperarExitoDefault,
                                            fontSize = 13.sp,
                                            color = colors.textoOscuro,
                                            fontWeight = FontWeight.Medium
                                        )
                                    }
                                }

                                Button(
                                    onClick = onVolverALogin,
                                    shape = RoundedCornerShape(14.dp),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = AzulVariante,
                                        contentColor = textoSobreAcento
                                    ),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 48.dp)
                                ) {
                                    Text(strings.recuperarBtnVolverLogin, fontWeight = FontWeight.SemiBold)
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}