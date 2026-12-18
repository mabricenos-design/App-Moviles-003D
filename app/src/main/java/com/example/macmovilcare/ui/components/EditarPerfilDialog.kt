package com.example.macmovilcare.ui.components

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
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
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import com.example.macmovilcare.model.ConfiguracionApp
import com.example.macmovilcare.model.PerfilUiState
import com.example.macmovilcare.ui.theme.LocalAppColors
import com.example.macmovilcare.ui.theme.LocalAppStrings

@Composable
fun EditarPerfilDialog(
    state: PerfilUiState,
    config: ConfiguracionApp,
    onNombreChange: (String) -> Unit,
    onCorreoChange: (String) -> Unit,
    onTelefonoChange: (String) -> Unit,
    onEmpresaChange: (String) -> Unit,
    onClaveActualChange: (String) -> Unit,
    onNuevaClaveChange: (String) -> Unit,
    onConfirmarClaveChange: (String) -> Unit,
    onGuardar: () -> Unit,
    onCerrar: () -> Unit
) {
    val colors = LocalAppColors.current
    val strings = LocalAppStrings.current
    val textoSobreAcento = if (colors.azulVariante.luminance() > 0.5f) Color.Black else Color.White
    var expandirClave by remember { mutableStateOf(false) }
    var mostrarClaveNueva by remember { mutableStateOf(false) }

    Dialog(
        onDismissRequest = onCerrar,
        properties = DialogProperties(usePlatformDefaultWidth = false)
    ) {
        Surface(
            modifier = Modifier
                .fillMaxWidth(0.94f)
                .fillMaxHeight(0.84f),
            shape = RoundedCornerShape(22.dp),
            color = colors.superficie,
            border = BorderStroke(
                width = if (config.altoContraste) 2.dp else 1.dp,
                color = colors.borde
            ),
            tonalElevation = 8.dp
        ) {
            Column(modifier = Modifier.fillMaxSize()) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(colors.azulContenedor.copy(alpha = 0.65f))
                        .padding(horizontal = 18.dp, vertical = 14.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.weight(1f)) {
                        Box(
                            modifier = Modifier
                                .size(40.dp)
                                .clip(CircleShape)
                                .background(colors.azulVariante),
                            contentAlignment = Alignment.Center
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.Edit,
                                contentDescription = null,
                                tint = textoSobreAcento,
                                modifier = Modifier.size(20.dp)
                            )
                        }
                        Spacer(modifier = Modifier.width(12.dp))
                        Column {
                            Text(
                                text = strings.editarPerfilTitulo,
                                fontSize = 16.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.textoOscuro
                            )
                            Text(
                                text = strings.editarPerfilSubtitulo,
                                fontSize = 12.sp,
                                color = colors.textoSecundario
                            )
                        }
                    }
                    IconButton(onClick = onCerrar) {
                        Icon(
                            imageVector = Icons.Rounded.Close,
                            contentDescription = strings.cancelar,
                            tint = colors.textoOscuro
                        )
                    }
                }

                HorizontalDivider(color = colors.borde)

                Column(
                    modifier = Modifier
                        .weight(1f)
                        .verticalScroll(rememberScrollState())
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    AnimatedVisibility(visible = state.mensajeExito != null) {
                        state.mensajeExito?.let { exito ->
                            Surface(
                                shape = RoundedCornerShape(10.dp),
                                color = colors.estadoVerdeFondo,
                                border = BorderStroke(
                                    width = if (config.altoContraste) 1.5.dp else 1.dp,
                                    color = colors.estadoVerde
                                ),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Row(
                                    modifier = Modifier.padding(12.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        imageVector = Icons.Rounded.CheckCircle,
                                        contentDescription = null,
                                        tint = colors.estadoVerde,
                                        modifier = Modifier.size(18.dp)
                                    )
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Text(
                                        text = exito,
                                        fontSize = 12.sp,
                                        color = colors.textoOscuro,
                                        fontWeight = FontWeight.Medium
                                    )
                                }
                            }
                        }
                    }

                    CampoPerfil(
                        valor = state.nombre,
                        onValorChange = onNombreChange,
                        etiqueta = strings.campoNombreCompleto,
                        icono = Icons.Rounded.Person,
                        textoNegrita = config.textoNegrita,
                        error = state.errores.nombre
                    )

                    CampoPerfil(
                        valor = state.correo,
                        onValorChange = onCorreoChange,
                        etiqueta = strings.campoCorreo,
                        icono = Icons.Rounded.Email,
                        keyboardType = KeyboardType.Email,
                        textoNegrita = config.textoNegrita,
                        error = state.errores.correo
                    )

                    CampoPerfil(
                        valor = state.telefono,
                        onValorChange = onTelefonoChange,
                        etiqueta = strings.campoTelefonoOpcional,
                        icono = Icons.Rounded.Phone,
                        keyboardType = KeyboardType.Phone,
                        textoNegrita = config.textoNegrita,
                        error = state.errores.telefono
                    )

                    CampoPerfil(
                        valor = state.empresa,
                        onValorChange = onEmpresaChange,
                        etiqueta = strings.campoEmpresaOpcional,
                        icono = Icons.Rounded.Business,
                        textoNegrita = config.textoNegrita
                    )

                    if (!state.esSesionGoogle) {
                        HorizontalDivider(
                            color = colors.borde,
                            modifier = Modifier.padding(vertical = 4.dp)
                        )
                        TextButton(
                            onClick = { expandirClave = !expandirClave },
                            contentPadding = PaddingValues(horizontal = 4.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.LockReset,
                                contentDescription = null,
                                tint = colors.azulVariante,
                                modifier = Modifier.size(18.dp)
                            )
                            Spacer(modifier = Modifier.width(6.dp))
                            Text(
                                text = strings.cambiarClaveOpcional,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.SemiBold,
                                color = colors.acentoBrillante
                            )
                        }

                        AnimatedVisibility(
                            visible = expandirClave ||
                                    state.errores.claveActual != null ||
                                    state.errores.nuevaClave != null ||
                                    state.errores.confirmarNuevaClave != null
                        ) {
                            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                                CampoPerfil(
                                    valor = state.claveActual,
                                    onValorChange = onClaveActualChange,
                                    etiqueta = strings.campoClaveActual,
                                    icono = Icons.Rounded.Lock,
                                    keyboardType = KeyboardType.Password,
                                    ocultarTexto = true,
                                    textoNegrita = config.textoNegrita,
                                    error = state.errores.claveActual
                                )
                                CampoPerfil(
                                    valor = state.nuevaClave,
                                    onValorChange = onNuevaClaveChange,
                                    etiqueta = strings.campoNuevaClave,
                                    icono = Icons.Rounded.Lock,
                                    keyboardType = KeyboardType.Password,
                                    ocultarTexto = !mostrarClaveNueva,
                                    onToggleVisibilidad = { mostrarClaveNueva = !mostrarClaveNueva },
                                    textoNegrita = config.textoNegrita,
                                    error = state.errores.nuevaClave
                                )
                                CampoPerfil(
                                    valor = state.confirmarNuevaClave,
                                    onValorChange = onConfirmarClaveChange,
                                    etiqueta = strings.campoConfirmarNuevaClave,
                                    icono = Icons.Rounded.Lock,
                                    keyboardType = KeyboardType.Password,
                                    ocultarTexto = !mostrarClaveNueva,
                                    textoNegrita = config.textoNegrita,
                                    error = state.errores.confirmarNuevaClave
                                )
                            }
                        }
                    }
                }

                HorizontalDivider(color = colors.borde)

                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(14.dp),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    OutlinedButton(
                        onClick = onCerrar,
                        shape = RoundedCornerShape(12.dp),
                        modifier = Modifier.weight(1f)
                    ) {
                        Text(strings.cancelar, color = colors.textoOscuro)
                    }
                    Button(
                        onClick = onGuardar,
                        shape = RoundedCornerShape(12.dp),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = colors.azulVariante,
                            contentColor = textoSobreAcento
                        ),
                        modifier = Modifier.weight(1f)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.Save,
                            contentDescription = null,
                            modifier = Modifier.size(18.dp)
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(strings.btnGuardarCambios, fontWeight = FontWeight.SemiBold)
                    }
                }
            }
        }
    }
}

@Composable
private fun CampoPerfil(
    valor: String,
    onValorChange: (String) -> Unit,
    etiqueta: String,
    icono: ImageVector,
    keyboardType: KeyboardType = KeyboardType.Text,
    ocultarTexto: Boolean = false,
    onToggleVisibilidad: (() -> Unit)? = null,
    textoNegrita: Boolean = false,
    error: String? = null
) {
    val colors = LocalAppColors.current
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
                tint = if (error != null) MaterialTheme.colorScheme.error else colors.azulVariante,
                modifier = Modifier.size(20.dp)
            )
        },
        trailingIcon = onToggleVisibilidad?.let { toggle ->
            {
                IconButton(onClick = toggle) {
                    Icon(
                        imageVector = if (ocultarTexto) Icons.Rounded.Visibility else Icons.Rounded.VisibilityOff,
                        contentDescription = strings.mostrarClaveDesc,
                        tint = colors.azulVariante,
                        modifier = Modifier.size(20.dp)
                    )
                }
            }
        },
        singleLine = true,
        visualTransformation = if (ocultarTexto) PasswordVisualTransformation() else VisualTransformation.None,
        keyboardOptions = KeyboardOptions(keyboardType = keyboardType),
        textStyle = TextStyle(
            fontSize = 14.sp,
            color = colors.textoOscuro,
            fontWeight = if (textoNegrita) FontWeight.Bold else FontWeight.Normal
        ),
        shape = RoundedCornerShape(12.dp),
        colors = OutlinedTextFieldDefaults.colors(
            focusedBorderColor = colors.azulVariante,
            unfocusedBorderColor = colors.borde,
            focusedLabelColor = colors.azulVariante,
            unfocusedLabelColor = colors.textoSecundario,
            focusedContainerColor = colors.inputFondo,
            unfocusedContainerColor = colors.inputFondo,
            errorContainerColor = colors.inputFondo,
            cursorColor = colors.azulVariante
        ),
        modifier = Modifier.fillMaxWidth()
    )
}