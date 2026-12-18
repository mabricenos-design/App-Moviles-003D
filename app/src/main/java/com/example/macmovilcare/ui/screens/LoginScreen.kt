package com.example.macmovilcare.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Build
import androidx.compose.material.icons.rounded.Email
import androidx.compose.material.icons.rounded.Lock
import androidx.compose.material.icons.rounded.Visibility
import androidx.compose.material.icons.rounded.VisibilityOff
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
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.LoginUiState
import com.example.macmovilcare.ui.theme.AzulVariante
import com.example.macmovilcare.ui.theme.GrisBorde
import com.example.macmovilcare.ui.theme.GrisFondo
import com.example.macmovilcare.ui.theme.GrisSuperficie
import com.example.macmovilcare.ui.theme.TextoOscuro
import com.example.macmovilcare.ui.theme.TextoSecundario

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LoginScreen(
    state: LoginUiState,
    onCorreoChange: (String) -> Unit,
    onClaveChange: (String) -> Unit,
    onValidarLogin: () -> Unit,
    onLoginGoogleClick: () -> Unit = {}
) {
    var claveVisible by remember { mutableStateOf(false) }
    val mensajeError = state.errores.correo ?: state.errores.clave ?: state.errorGoogle
    val ocupado = state.cargando || state.cargandoGoogle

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
                        colors = listOf(Color(0xFF112A2E), Color(0xFF1F5D5B))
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
                color = Color(0xFF193C3F),
                border = BorderStroke(1.dp, AzulVariante.copy(alpha = 0.5f))
            ) {
                Box(contentAlignment = Alignment.Center) {
                    Icon(
                        imageVector = Icons.Rounded.Build,
                        contentDescription = "Logo MCmovil Care",
                        tint = Color.White,
                        modifier = Modifier.size(30.dp)
                    )
                }
            }

            Spacer(modifier = Modifier.height(12.dp))

            Text(
                text = "MCmovil Care",
                color = Color.White,
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold
            )
            Text(
                text = "Soporte Técnico Especializado",
                color = Color(0xFFCBD5E1),
                fontSize = 13.sp
            )

            Spacer(modifier = Modifier.height(28.dp))

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(22.dp),
                border = BorderStroke(1.dp, GrisBorde),
                elevation = CardDefaults.cardElevation(defaultElevation = 8.dp),
                colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
            ) {
                Column(
                    modifier = Modifier.padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Text(
                        text = "Iniciar Sesión",
                        fontSize = 20.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextoOscuro
                    )
                    Text(
                        text = "Ingresa tus credenciales corporativas o de cliente",
                        fontSize = 12.sp,
                        color = TextoSecundario
                    )

                    Spacer(modifier = Modifier.height(22.dp))

                    OutlinedTextField(
                        value = state.correo,
                        onValueChange = onCorreoChange,
                        label = { Text("Correo electrónico", fontSize = 13.sp) },
                        placeholder = {
                            Text(
                                "nombre@cliente.com",
                                fontSize = 13.sp,
                                color = TextoSecundario.copy(alpha = 0.6f)
                            )
                        },
                        isError = state.errores.correo != null,
                        textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro),
                        leadingIcon = {
                            Icon(
                                imageVector = Icons.Rounded.Email,
                                contentDescription = null,
                                tint = AzulVariante,
                                modifier = Modifier.size(20.dp)
                            )
                        },
                        singleLine = true,
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email),
                        shape = RoundedCornerShape(12.dp),
                        colors = OutlinedTextFieldDefaults.colors(
                            focusedBorderColor = AzulVariante,
                            unfocusedBorderColor = GrisBorde,
                            focusedLabelColor = AzulVariante,
                            unfocusedLabelColor = TextoSecundario,
                            focusedContainerColor = Color(0xFF151F22),
                            unfocusedContainerColor = Color(0xFF151F22)
                        ),
                        modifier = Modifier.fillMaxWidth()
                    )

                    Spacer(modifier = Modifier.height(14.dp))

                    OutlinedTextField(
                        value = state.clave,
                        onValueChange = onClaveChange,
                        label = { Text("Contraseña", fontSize = 13.sp) },
                        isError = state.errores.clave != null,
                        textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro),
                        leadingIcon = {
                            Icon(
                                imageVector = Icons.Rounded.Lock,
                                contentDescription = null,
                                tint = AzulVariante,
                                modifier = Modifier.size(20.dp)
                            )
                        },
                        trailingIcon = {
                            IconButton(onClick = { claveVisible = !claveVisible }) {
                                Icon(
                                    imageVector = if (claveVisible) Icons.Rounded.VisibilityOff else Icons.Rounded.Visibility,
                                    contentDescription = "Mostrar contraseña",
                                    tint = AzulVariante,
                                    modifier = Modifier.size(20.dp)
                                )
                            }
                        },
                        singleLine = true,
                        visualTransformation = if (claveVisible) VisualTransformation.None else PasswordVisualTransformation(),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                        shape = RoundedCornerShape(12.dp),
                        colors = OutlinedTextFieldDefaults.colors(
                            focusedBorderColor = AzulVariante,
                            unfocusedBorderColor = GrisBorde,
                            focusedLabelColor = AzulVariante,
                            unfocusedLabelColor = TextoSecundario,
                            focusedContainerColor = Color(0xFF151F22),
                            unfocusedContainerColor = Color(0xFF151F22)
                        ),
                        modifier = Modifier.fillMaxWidth()
                    )

                    mensajeError?.let { errorTexto ->
                        Spacer(modifier = Modifier.height(12.dp))
                        Surface(
                            shape = RoundedCornerShape(10.dp),
                            color = MaterialTheme.colorScheme.errorContainer.copy(alpha = 0.8f),
                            border = BorderStroke(1.dp, MaterialTheme.colorScheme.error.copy(alpha = 0.5f)),
                            modifier = Modifier.fillMaxWidth()
                        ) {
                            Text(
                                text = errorTexto,
                                color = MaterialTheme.colorScheme.error,
                                fontSize = 12.sp,
                                modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp)
                            )
                        }
                    }

                    Spacer(modifier = Modifier.height(24.dp))

                    Button(
                        onClick = onValidarLogin,
                        enabled = !ocupado,
                        shape = RoundedCornerShape(14.dp),
                        contentPadding = PaddingValues(0.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(48.dp)
                            .clip(RoundedCornerShape(14.dp))
                            .background(
                                brush = Brush.horizontalGradient(
                                    colors = listOf(Color(0xFF2FA39E), Color(0xFF176664))
                                )
                            )
                    ) {
                        if (state.cargando) {
                            CircularProgressIndicator(
                                color = Color.White,
                                strokeWidth = 2.dp,
                                modifier = Modifier.size(20.dp)
                            )
                        } else {
                            Text(
                                text = "Ingresar al Sistema",
                                color = Color.White,
                                fontSize = 15.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }
                    }

                    Spacer(modifier = Modifier.height(18.dp))

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        HorizontalDivider(
                            modifier = Modifier.weight(1f),
                            color = GrisBorde
                        )
                        Text(
                            text = "o continúa con",
                            fontSize = 12.sp,
                            color = TextoSecundario,
                            modifier = Modifier.padding(horizontal = 12.dp)
                        )
                        HorizontalDivider(
                            modifier = Modifier.weight(1f),
                            color = GrisBorde
                        )
                    }

                    Spacer(modifier = Modifier.height(18.dp))

                    OutlinedButton(
                        onClick = onLoginGoogleClick,
                        enabled = !ocupado,
                        shape = RoundedCornerShape(14.dp),
                        border = BorderStroke(1.dp, Color(0xFFCBD5E1)),
                        colors = ButtonDefaults.outlinedButtonColors(
                            containerColor = Color.White,
                            contentColor = Color(0xFF1F2937),
                            disabledContainerColor = Color.White.copy(alpha = 0.7f),
                            disabledContentColor = Color(0xFF6B7280)
                        ),
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(48.dp)
                    ) {
                        if (state.cargandoGoogle) {
                            CircularProgressIndicator(
                                color = Color(0xFF4285F4),
                                strokeWidth = 2.dp,
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(modifier = Modifier.width(10.dp))
                            Text(
                                text = "Conectando con Google...",
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        } else {
                            GoogleLogoIcon(modifier = Modifier.size(20.dp))
                            Spacer(modifier = Modifier.width(12.dp))
                            Text(
                                text = "Continuar con Google",
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }
                    }

                    Spacer(modifier = Modifier.height(10.dp))

                    Text(
                        text = "Al entrar con Google podrás elegir tu rol desde la tuerca de configuración.",
                        fontSize = 11.sp,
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

        // Rojo (superior)
        drawArc(
            color = Color(0xFFEA4335),
            startAngle = 205f,
            sweepAngle = 115f,
            useCenter = false,
            topLeft = arcTopLeft,
            size = arcSize,
            style = arcStyle
        )
        // Amarillo (izquierda)
        drawArc(
            color = Color(0xFFFBBC05),
            startAngle = 145f,
            sweepAngle = 62f,
            useCenter = false,
            topLeft = arcTopLeft,
            size = arcSize,
            style = arcStyle
        )
        // Verde (inferior)
        drawArc(
            color = Color(0xFF34A853),
            startAngle = 40f,
            sweepAngle = 107f,
            useCenter = false,
            topLeft = arcTopLeft,
            size = arcSize,
            style = arcStyle
        )
        // Azul (derecha)
        drawArc(
            color = Color(0xFF4285F4),
            startAngle = -6f,
            sweepAngle = 48f,
            useCenter = false,
            topLeft = arcTopLeft,
            size = arcSize,
            style = arcStyle
        )
        // Barra horizontal azul
        drawLine(
            color = Color(0xFF4285F4),
            start = Offset(center.x, center.y),
            end = Offset(size.width - size.width * 0.01f, center.y),
            strokeWidth = strokeWidth,
            cap = StrokeCap.Butt
        )
    }
}