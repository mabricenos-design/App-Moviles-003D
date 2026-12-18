package com.example.macmovilcare.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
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
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.RegistroUiState
import com.example.macmovilcare.model.RolUsuario
import com.example.macmovilcare.ui.theme.*

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun RegistroScreen(
    state: RegistroUiState,
    onNombreChange: (String) -> Unit,
    onCorreoChange: (String) -> Unit,
    onTelefonoChange: (String) -> Unit,
    onEmpresaChange: (String) -> Unit,
    onRolChange: (RolUsuario) -> Unit,
    onClaveChange: (String) -> Unit,
    onConfirmarClaveChange: (String) -> Unit,
    onRegistrar: () -> Unit,
    onVolver: () -> Unit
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
    var confirmarVisible by remember { mutableStateOf(false) }

    val rolesDisponibles = listOf(
        Triple(RolUsuario.CLIENTE, strings.rolClienteNombre, Icons.Rounded.Person),
        Triple(RolUsuario.RECEPCIONISTA, strings.rolRecepcionistaNombre, Icons.Rounded.SupportAgent),
        Triple(RolUsuario.TECNICO, strings.rolTecnicoNombre, Icons.Rounded.Build),
        Triple(RolUsuario.ADMINISTRADOR, strings.rolAdminNombre, Icons.Rounded.AdminPanelSettings)
    )

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(GrisFondo)
    ) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(170.dp)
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
            IconButton(onClick = onVolver) {
                Icon(
                    imageVector = Icons.AutoMirrored.Rounded.ArrowBack,
                    contentDescription = strings.volver,
                    tint = colors.topBarTexto
                )
            }

            Text(
                text = strings.registroTitulo,
                color = colors.topBarTexto,
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.padding(horizontal = 8.dp)
            )
            Text(
                text = strings.registroSubtitulo,
                color = colors.topBarSubtitulo,
                fontSize = 13.sp,
                fontWeight = pesoNormal,
                modifier = Modifier.padding(horizontal = 8.dp)
            )

            Spacer(modifier = Modifier.height(18.dp))

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(22.dp),
                border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
            ) {
                Column(
                    modifier = Modifier.padding(20.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    CampoRegistro(
                        valor = state.nombre,
                        onValorChange = onNombreChange,
                        etiqueta = "${strings.campoNombreCompleto} *",
                        icono = Icons.Rounded.Person,
                        error = state.errores.nombre
                    )

                    CampoRegistro(
                        valor = state.correo,
                        onValorChange = onCorreoChange,
                        etiqueta = "${strings.campoCorreo} *",
                        icono = Icons.Rounded.Email,
                        keyboardType = KeyboardType.Email,
                        error = state.errores.correo
                    )

                    CampoRegistro(
                        valor = state.telefono,
                        onValorChange = onTelefonoChange,
                        etiqueta = strings.campoTelefonoOpcional,
                        icono = Icons.Rounded.Phone,
                        keyboardType = KeyboardType.Phone,
                        error = state.errores.telefono
                    )

                    CampoRegistro(
                        valor = state.empresa,
                        onValorChange = onEmpresaChange,
                        etiqueta = strings.campoEmpresaOpcional,
                        icono = Icons.Rounded.Business
                    )

                    Text(
                        text = strings.registroTipoPerfil,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = TextoOscuro,
                        modifier = Modifier.padding(top = 4.dp)
                    )

                    FlowRow(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        rolesDisponibles.forEach { (rol, etiqueta, icono) ->
                            val activo = state.rol == rol
                            Surface(
                                shape = RoundedCornerShape(10.dp),
                                color = if (activo) colors.azulContenedor else colors.inputFondo,
                                border = BorderStroke(
                                    width = if (activo || config.altoContraste) 1.5.dp else 1.dp,
                                    color = if (activo) AzulVariante else GrisBorde
                                ),
                                modifier = Modifier
                                    .clip(RoundedCornerShape(10.dp))
                                    .clickable { onRolChange(rol) }
                            ) {
                                Row(
                                    modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        imageVector = icono,
                                        contentDescription = null,
                                        tint = if (activo) colors.acentoBrillante else TextoSecundario,
                                        modifier = Modifier.size(16.dp)
                                    )
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(
                                        text = etiqueta,
                                        fontSize = 12.sp,
                                        fontWeight = if (activo || config.textoNegrita) FontWeight.Bold else FontWeight.Medium,
                                        color = if (activo) colors.acentoBrillante else TextoSecundario
                                    )
                                }
                            }
                        }
                    }

                    CampoRegistro(
                        valor = state.clave,
                        onValorChange = onClaveChange,
                        etiqueta = strings.registroClaveLabel,
                        icono = Icons.Rounded.Lock,
                        keyboardType = KeyboardType.Password,
                        ocultarTexto = !claveVisible,
                        onToggleVisibilidad = { claveVisible = !claveVisible },
                        error = state.errores.clave
                    )

                    CampoRegistro(
                        valor = state.confirmarClave,
                        onValorChange = onConfirmarClaveChange,
                        etiqueta = "${strings.campoConfirmarClave} *",
                        icono = Icons.Rounded.Lock,
                        keyboardType = KeyboardType.Password,
                        ocultarTexto = !confirmarVisible,
                        onToggleVisibilidad = { confirmarVisible = !confirmarVisible },
                        error = state.errores.confirmarClave
                    )

                    Spacer(modifier = Modifier.height(6.dp))

                    Button(
                        onClick = onRegistrar,
                        enabled = !state.cargando,
                        shape = RoundedCornerShape(14.dp),
                        contentPadding = PaddingValues(0.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                        modifier = Modifier
                            .fillMaxWidth()
                            .defaultMinSize(minHeight = 48.dp)
                            .clip(RoundedCornerShape(14.dp))
                            .then(fondoBotonPrincipal)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.PersonAdd,
                            contentDescription = null,
                            tint = textoSobreAcento,
                            modifier = Modifier.size(18.dp)
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(
                            text = strings.registroBtnSubmit,
                            color = textoSobreAcento,
                            fontSize = 15.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                    }

                    TextButton(
                        onClick = onVolver,
                        modifier = Modifier.align(Alignment.CenterHorizontally)
                    ) {
                        Text(
                            text = strings.registroYaTienesCuenta,
                            color = AzulVariante,
                            fontSize = 13.sp,
                            fontWeight = if (config.textoNegrita) FontWeight.Bold else FontWeight.Medium
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun CampoRegistro(
    valor: String,
    onValorChange: (String) -> Unit,
    etiqueta: String,
    icono: ImageVector,
    keyboardType: KeyboardType = KeyboardType.Text,
    ocultarTexto: Boolean = false,
    onToggleVisibilidad: (() -> Unit)? = null,
    error: String? = null
) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current

    OutlinedTextField(
        value = valor,
        onValueChange = onValorChange,
        label = { Text(etiqueta, fontSize = 13.sp) },
        isError = error != null,
        supportingText = error?.let { msg ->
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
                imageVector = icono,
                contentDescription = null,
                tint = if (error != null) MaterialTheme.colorScheme.error else AzulVariante,
                modifier = Modifier.size(20.dp)
            )
        },
        trailingIcon = when {
            onToggleVisibilidad != null -> {
                {
                    IconButton(onClick = onToggleVisibilidad) {
                        Icon(
                            imageVector = if (ocultarTexto) Icons.Rounded.Visibility else Icons.Rounded.VisibilityOff,
                            contentDescription = strings.mostrarClaveDesc,
                            tint = AzulVariante,
                            modifier = Modifier.size(20.dp)
                        )
                    }
                }
            }
            error != null -> {
                {
                    Icon(
                        imageVector = Icons.Rounded.ErrorOutline,
                        contentDescription = strings.errorIconoDesc,
                        tint = MaterialTheme.colorScheme.error,
                        modifier = Modifier.size(20.dp)
                    )
                }
            }
            else -> null
        },
        singleLine = true,
        visualTransformation = if (ocultarTexto) PasswordVisualTransformation() else VisualTransformation.None,
        keyboardOptions = KeyboardOptions(keyboardType = keyboardType),
        textStyle = TextStyle(
            fontSize = 14.sp,
            color = TextoOscuro,
            fontWeight = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
        ),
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
}