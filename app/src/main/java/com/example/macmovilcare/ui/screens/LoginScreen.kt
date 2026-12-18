package com.example.macmovilcare.ui.screens

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.LoginUiState
import com.example.macmovilcare.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LoginScreen(
    state: LoginUiState,
    onCorreoChange: (String) -> Unit,
    onClaveChange: (String) -> Unit,
    onValidarLogin: () -> Unit,
    onLoginGoogleClick: () -> Unit = {},
    onIrARegistro: () -> Unit = {},
    onIrARecuperarClave: () -> Unit = {}
) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
    val esAltoContrasteOscuro = config.altoContraste && !colors.esModoClaro
    val textoSobreAcento = if (esAltoContrasteOscuro && colors.azulVariante.luminance() > 0.5f) {
        Color.Black
    } else {
        Color.White
    }
    val fondoBotonPrincipal = if (esAltoContrasteOscuro) {
        Modifier.background(colors.azulVariante)
    } else {
        Modifier.background(
            brush = Brush.horizontalGradient(
                colors = listOf(colors.azulVariante, colors.topBarFin)
            )
        )
    }

    var claveVisible by remember { mutableStateOf(false) }
    val ocupado = state.cargando || state.cargandoGoogle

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

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(GrisFondo)
    ) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(250.dp)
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
                .padding(horizontal = 20.dp, vertical = 36.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Spacer(modifier = Modifier.height(14.dp))

            Surface(
                modifier = Modifier.size(64.dp),
                shape = RoundedCornerShape(18.dp),
                color = colors.chipPerfilFondo,
                border = BorderStroke(
                    width = if (config.altoContraste) 1.5.dp else 1.dp,
                    color = colors.topBarTexto.copy(alpha = 0.45f)
                )
            ) {
                Box(contentAlignment = Alignment.Center) {
                    Icon(
                        imageVector = Icons.Rounded.Build,
                        contentDescription = strings.loginLogoDesc,
                        tint = colors.topBarTexto,
                        modifier = Modifier.size(30.dp)
                    )
                }
            }

            Spacer(modifier = Modifier.height(12.dp))

            Text(
                text = "MCmovil Care",
                color = colors.topBarTexto,
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold
            )
            Text(
                text = strings.loginSubtituloApp,
                color = colors.topBarSubtitulo,
                fontSize = 13.sp,
                fontWeight = pesoNormal
            )

            Spacer(modifier = Modifier.height(24.dp))

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(22.dp),
                border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                elevation = CardDefaults.cardElevation(defaultElevation = 8.dp),
                colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
            ) {
                Column(
                    modifier = Modifier.padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Text(
                        text = strings.loginTitulo,
                        fontSize = 20.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextoOscuro
                    )
                    Text(
                        text = strings.loginSubtituloCard,
                        fontSize = 12.sp,
                        fontWeight = pesoNormal,
                        color = TextoSecundario
                    )

                    Spacer(modifier = Modifier.height(20.dp))

                    OutlinedTextField(
                        value = state.correo,
                        onValueChange = onCorreoChange,
                        label = { Text(strings.campoCorreo, fontSize = 13.sp) },
                        placeholder = {
                            Text(
                                strings.loginCorreoPlaceholder,
                                fontSize = 13.sp,
                                color = TextoSecundario.copy(alpha = 0.6f)
                            )
                        },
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
                        textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                        leadingIcon = {
                            Icon(
                                imageVector = Icons.Rounded.Email,
                                contentDescription = null,
                                tint = if (state.errores.correo != null) MaterialTheme.colorScheme.error else AzulVariante,
                                modifier = Modifier.size(20.dp)
                            )
                        },
                        trailingIcon = if (state.errores.correo != null) {
                            {
                                Icon(
                                    imageVector = Icons.Rounded.ErrorOutline,
                                    contentDescription = strings.errorCorreoDesc,
                                    tint = MaterialTheme.colorScheme.error,
                                    modifier = Modifier.size(20.dp)
                                )
                            }
                        } else null,
                        singleLine = true,
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email),
                        shape = RoundedCornerShape(12.dp),
                        colors = coloresCampo,
                        modifier = Modifier.fillMaxWidth()
                    )

                    Spacer(modifier = Modifier.height(10.dp))

                    OutlinedTextField(
                        value = state.clave,
                        onValueChange = onClaveChange,
                        label = { Text(strings.campoClave, fontSize = 13.sp) },
                        isError = state.errores.clave != null,
                        supportingText = state.errores.clave?.let { msg ->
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
                        textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                        leadingIcon = {
                            Icon(
                                imageVector = Icons.Rounded.Lock,
                                contentDescription = null,
                                tint = if (state.errores.clave != null) MaterialTheme.colorScheme.error else AzulVariante,
                                modifier = Modifier.size(20.dp)
                            )
                        },
                        trailingIcon = {
                            IconButton(onClick = { claveVisible = !claveVisible }) {
                                Icon(
                                    imageVector = if (claveVisible) Icons.Rounded.VisibilityOff else Icons.Rounded.Visibility,
                                    contentDescription = strings.mostrarClaveDesc,
                                    tint = AzulVariante,
                                    modifier = Modifier.size(20.dp)
                                )
                            }
                        },
                        singleLine = true,
                        visualTransformation = if (claveVisible) VisualTransformation.None else PasswordVisualTransformation(),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                        shape = RoundedCornerShape(12.dp),
                        colors = coloresCampo,
                        modifier = Modifier.fillMaxWidth()
                    )

                    Box(modifier = Modifier.fillMaxWidth(), contentAlignment = Alignment.CenterEnd) {
                        TextButton(
                            onClick = onIrARecuperarClave,
                            enabled = !ocupado,
                            contentPadding = PaddingValues(horizontal = 6.dp, vertical = 2.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.LockReset,
                                contentDescription = null,
                                tint = AzulVariante,
                                modifier = Modifier.size(16.dp)
                            )
                            Spacer(modifier = Modifier.width(4.dp))
                            Text(
                                text = strings.loginOlvideClave,
                                color = AzulVariante,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Medium
                            )
                        }
                    }

                    AnimatedVisibility(visible = state.errorGoogle != null) {
                        state.errorGoogle?.let { errorTexto ->
                            Surface(
                                shape = RoundedCornerShape(10.dp),
                                color = MaterialTheme.colorScheme.errorContainer.copy(alpha = 0.9f),
                                border = BorderStroke(1.dp, MaterialTheme.colorScheme.error.copy(alpha = 0.6f)),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(top = 6.dp)
                            ) {
                                Row(
                                    modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        imageVector = Icons.Rounded.ErrorOutline,
                                        contentDescription = null,
                                        tint = MaterialTheme.colorScheme.error,
                                        modifier = Modifier.size(16.dp)
                                    )
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Text(
                                        text = errorTexto,
                                        color = MaterialTheme.colorScheme.error,
                                        fontSize = 12.sp,
                                        fontWeight = pesoNormal
                                    )
                                }
                            }
                        }
                    }

                    Spacer(modifier = Modifier.height(14.dp))

                    Button(
                        onClick = onValidarLogin,
                        enabled = !ocupado,
                        shape = RoundedCornerShape(14.dp),
                        contentPadding = PaddingValues(0.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                        modifier = Modifier
                            .fillMaxWidth()
                            .defaultMinSize(minHeight = 48.dp)
                            .clip(RoundedCornerShape(14.dp))
                            .then(fondoBotonPrincipal)
                    ) {
                        if (state.cargando) {
                            CircularProgressIndicator(
                                color = textoSobreAcento,
                                strokeWidth = 2.dp,
                                modifier = Modifier.size(20.dp)
                            )
                        } else {
                            Text(
                                text = strings.loginBtnIngresar,
                                color = textoSobreAcento,
                                fontSize = 15.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }
                    }

                    Spacer(modifier = Modifier.height(10.dp))

                    OutlinedButton(
                        onClick = onIrARegistro,
                        enabled = !ocupado,
                        shape = RoundedCornerShape(14.dp),
                        border = BorderStroke(
                            width = if (config.altoContraste) 1.5.dp else 1.dp,
                            color = AzulVariante.copy(alpha = if (config.altoContraste) 1f else 0.7f)
                        ),
                        colors = ButtonDefaults.outlinedButtonColors(contentColor = AzulVariante),
                        modifier = Modifier
                            .fillMaxWidth()
                            .defaultMinSize(minHeight = 46.dp)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.PersonAdd,
                            contentDescription = null,
                            modifier = Modifier.size(18.dp)
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(
                            text = strings.loginBtnCrearCuenta,
                            fontSize = 14.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                    }

                    Spacer(modifier = Modifier.height(16.dp))

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        HorizontalDivider(modifier = Modifier.weight(1f), color = GrisBorde)
                        Text(
                            text = strings.loginSeparadorGoogle,
                            fontSize = 12.sp,
                            fontWeight = pesoNormal,
                            color = TextoSecundario,
                            modifier = Modifier.padding(horizontal = 12.dp)
                        )
                        HorizontalDivider(modifier = Modifier.weight(1f), color = GrisBorde)
                    }

                    Spacer(modifier = Modifier.height(14.dp))

                    OutlinedButton(
                        onClick = onLoginGoogleClick,
                        enabled = !ocupado,
                        shape = RoundedCornerShape(14.dp),
                        border = BorderStroke(
                            width = if (config.altoContraste) 1.5.dp else 1.dp,
                            color = if (config.altoContraste) colors.borde else Color(0xFFCBD5E1)
                        ),
                        colors = ButtonDefaults.outlinedButtonColors(
                            containerColor = Color.White,
                            contentColor = Color(0xFF1F2937),
                            disabledContainerColor = Color.White.copy(alpha = 0.7f),
                            disabledContentColor = Color(0xFF6B7280)
                        ),
                        modifier = Modifier
                            .fillMaxWidth()
                            .defaultMinSize(minHeight = 48.dp)
                    ) {
                        if (state.cargandoGoogle) {
                            CircularProgressIndicator(
                                color = Color(0xFF4285F4),
                                strokeWidth = 2.dp,
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(modifier = Modifier.width(10.dp))
                            Text(
                                text = strings.loginConectandoGoogle,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        } else {
                            GoogleLogoIcon(modifier = Modifier.size(20.dp))
                            Spacer(modifier = Modifier.width(12.dp))
                            Text(
                                text = strings.loginBtnGoogle,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }
                    }

                    Spacer(modifier = Modifier.height(12.dp))

                    Text(
                        text = strings.loginPerfilesDemo,
                        fontSize = 11.sp,
                        fontWeight = pesoNormal,
                        color = TextoSecundario,
                        textAlign = TextAlign.Center
                    )
                }
            }
        }
    }
}

@Composable
private fun GoogleLogoIcon(modifier: Modifier = Modifier) {
    Canvas(modifier = modifier) {
        val strokeWidth = size.width * 0.19f
        val pad = strokeWidth / 2f
        val diameter = size.width - strokeWidth
        val arcTopLeft = Offset(pad, pad)
        val arcSize = Size(diameter, diameter)
        val arcStyle = Stroke(width = strokeWidth, cap = StrokeCap.Butt)

        drawArc(Color(0xFFEA4335), 205f, 115f, false, arcTopLeft, arcSize, style = arcStyle)
        drawArc(Color(0xFFFBBC05), 145f, 62f, false, arcTopLeft, arcSize, style = arcStyle)
        drawArc(Color(0xFF34A853), 40f, 107f, false, arcTopLeft, arcSize, style = arcStyle)
        drawArc(Color(0xFF4285F4), -6f, 48f, false, arcTopLeft, arcSize, style = arcStyle)
        drawLine(
            color = Color(0xFF4285F4),
            start = Offset(center.x, center.y),
            end = Offset(size.width - size.width * 0.01f, center.y),
            strokeWidth = strokeWidth,
            cap = StrokeCap.Butt
        )
    }
}