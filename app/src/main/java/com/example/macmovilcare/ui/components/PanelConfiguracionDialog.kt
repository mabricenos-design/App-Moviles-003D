package com.example.macmovilcare.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import com.example.macmovilcare.model.*
import com.example.macmovilcare.ui.theme.LocalAppColors
import com.example.macmovilcare.ui.theme.LocalAppStrings

private data class OpcionRolUi(
    val rol: RolUsuario,
    val titulo: String,
    val descripcion: String,
    val icono: ImageVector
)

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun PanelConfiguracionDialog(
    nombreUsuario: String,
    rolUsuario: RolUsuario,
    config: ConfiguracionApp,
    onCambiarRol: (RolUsuario) -> Unit = {},
    onEditarPerfilClick: () -> Unit = {},
    onCambiarIdioma: (IdiomaApp) -> Unit,
    onCambiarTema: (TemaApariencia) -> Unit,
    onCambiarEscalaTexto: (EscalaTexto) -> Unit,
    onToggleTextoNegrita: (Boolean) -> Unit,
    onToggleAltoContraste: (Boolean) -> Unit,
    onCambiarFiltroDaltonismo: (FiltroDaltonismo) -> Unit,
    onToggleIndicadoresReforzados: (Boolean) -> Unit,
    onToggleReducirMovimiento: (Boolean) -> Unit,
    onRestaurarDefecto: () -> Unit,
    onCerrar: () -> Unit
) {
    val colors = LocalAppColors.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
    val pesoMedio = if (config.textoNegrita) FontWeight.Bold else FontWeight.Medium

    Dialog(
        onDismissRequest = onCerrar,
        properties = DialogProperties(usePlatformDefaultWidth = false)
    ) {
        Surface(
            modifier = Modifier
                .fillMaxWidth(0.94f)
                .fillMaxHeight(0.88f),
            shape = RoundedCornerShape(22.dp),
            color = colors.superficie,
            border = BorderStroke(
                width = if (config.altoContraste) 2.dp else 1.dp,
                color = colors.borde
            ),
            tonalElevation = 8.dp
        ) {
            Column(modifier = Modifier.fillMaxSize()) {
                // Cabecera del Perfil
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(colors.azulContenedor.copy(alpha = 0.65f))
                        .padding(horizontal = 18.dp, vertical = 14.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.weight(1f)
                    ) {
                        Box(
                            modifier = Modifier
                                .size(42.dp)
                                .clip(CircleShape)
                                .background(colors.azulVariante),
                            contentAlignment = Alignment.Center
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.Person,
                                contentDescription = null,
                                tint = Color.White,
                                modifier = Modifier.size(24.dp)
                            )
                        }
                        Spacer(modifier = Modifier.width(12.dp))
                        Column(modifier = Modifier.weight(1f)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Text(
                                    text = nombreUsuario,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = colors.textoOscuro,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                    modifier = Modifier.weight(1f, fill = false)
                                )
                                Spacer(modifier = Modifier.width(8.dp))
                                Surface(
                                    shape = RoundedCornerShape(50),
                                    color = colors.azulVariante.copy(alpha = 0.2f),
                                    border = BorderStroke(1.dp, colors.azulVariante)
                                ) {
                                    Text(
                                        text = strings.nombreRol(rolUsuario),
                                        fontSize = 11.sp,
                                        fontWeight = FontWeight.Bold,
                                        color = colors.acentoBrillante,
                                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 2.dp)
                                    )
                                }
                            }
                            Text(
                                text = strings.configSubtitulo,
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = colors.textoSecundario
                            )
                        }
                    }

                    IconButton(onClick = onEditarPerfilClick) {
                        Icon(
                            imageVector = Icons.Rounded.Edit,
                            contentDescription = strings.editarPerfil,
                            tint = colors.azulVariante
                        )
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

                // Contenido con scroll fluido
                Column(
                    modifier = Modifier
                        .weight(1f)
                        .verticalScroll(rememberScrollState())
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    // ==========================================
                    // 0. TIPO DE CUENTA / ROL ACTIVO
                    // ==========================================
                    SeccionConfigCard(
                        titulo = strings.seccionTipoUsuario,
                        icono = Icons.Rounded.ManageAccounts,
                        altoContraste = config.altoContraste
                    ) {
                        Text(
                            text = strings.subtituloTipoUsuario,
                            fontSize = 12.sp,
                            fontWeight = pesoNormal,
                            color = colors.textoSecundario
                        )

                        val opcionesRol = listOf(
                            OpcionRolUi(
                                rol = RolUsuario.CLIENTE,
                                titulo = strings.rolCliente,
                                descripcion = strings.rolClienteDesc,
                                icono = Icons.Rounded.Person
                            ),
                            OpcionRolUi(
                                rol = RolUsuario.TECNICO,
                                titulo = strings.rolTecnico,
                                descripcion = strings.rolTecnicoDesc,
                                icono = Icons.Rounded.Build
                            ),
                            OpcionRolUi(
                                rol = RolUsuario.RECEPCIONISTA,
                                titulo = strings.nombreRol(RolUsuario.RECEPCIONISTA),
                                descripcion = strings.subtituloRecepcionista,
                                icono = Icons.Rounded.Badge
                            ),
                            OpcionRolUi(
                                rol = RolUsuario.ADMINISTRADOR,
                                titulo = strings.rolAdministrador,
                                descripcion = strings.rolAdminDesc,
                                icono = Icons.Rounded.AdminPanelSettings
                            )
                        )

                        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            opcionesRol.forEach { opcion ->
                                val seleccionado = rolUsuario == opcion.rol
                                Surface(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .clip(RoundedCornerShape(12.dp))
                                        .clickable { onCambiarRol(opcion.rol) },
                                    shape = RoundedCornerShape(12.dp),
                                    color = if (seleccionado) colors.azulContenedor else colors.fondo,
                                    border = BorderStroke(
                                        width = if (seleccionado || config.altoContraste) 1.5.dp else 1.dp,
                                        color = if (seleccionado) colors.azulVariante else colors.borde
                                    )
                                ) {
                                    Row(
                                        modifier = Modifier.padding(12.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.SpaceBetween
                                    ) {
                                        Row(
                                            verticalAlignment = Alignment.CenterVertically,
                                            modifier = Modifier.weight(1f)
                                        ) {
                                            Box(
                                                modifier = Modifier
                                                    .size(32.dp)
                                                    .clip(CircleShape)
                                                    .background(
                                                        if (seleccionado) colors.azulVariante
                                                        else colors.superficie
                                                    ),
                                                contentAlignment = Alignment.Center
                                            ) {
                                                Icon(
                                                    imageVector = opcion.icono,
                                                    contentDescription = null,
                                                    tint = if (seleccionado) Color.White else colors.azulVariante,
                                                    modifier = Modifier.size(18.dp)
                                                )
                                            }
                                            Spacer(modifier = Modifier.width(12.dp))
                                            Column {
                                                Text(
                                                    text = opcion.titulo,
                                                    fontSize = 14.sp,
                                                    fontWeight = FontWeight.Bold,
                                                    color = colors.textoOscuro
                                                )
                                                Text(
                                                    text = opcion.descripcion,
                                                    fontSize = 12.sp,
                                                    fontWeight = pesoNormal,
                                                    color = colors.textoSecundario
                                                )
                                            }
                                        }
                                        RadioButton(
                                            selected = seleccionado,
                                            onClick = { onCambiarRol(opcion.rol) },
                                            colors = RadioButtonDefaults.colors(selectedColor = colors.azulVariante)
                                        )
                                    }
                                }
                            }
                        }
                    }

                    // ==========================================
                    // 1. IDIOMA DE LA APLICACIÓN
                    // ==========================================
                    SeccionConfigCard(
                        titulo = strings.seccionIdioma,
                        icono = Icons.Rounded.Language,
                        altoContraste = config.altoContraste
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            IdiomaApp.values().forEach { idiomaOpcion ->
                                val seleccionado = config.idioma == idiomaOpcion
                                OpcionSeleccionChip(
                                    titulo = idiomaOpcion.etiqueta,
                                    subtitulo = if (idiomaOpcion == IdiomaApp.ES) "CL / LATAM" else "US / INTL",
                                    seleccionado = seleccionado,
                                    altoContraste = config.altoContraste,
                                    textoNegrita = config.textoNegrita,
                                    onClick = { onCambiarIdioma(idiomaOpcion) },
                                    modifier = Modifier.weight(1f)
                                )
                            }
                        }
                    }

                    // ==========================================
                    // 2. APARIENCIA
                    // ==========================================
                    SeccionConfigCard(
                        titulo = strings.seccionApariencia,
                        icono = Icons.Rounded.Palette,
                        altoContraste = config.altoContraste
                    ) {
                        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            val opcionesTema = listOf(
                                Triple(
                                    TemaApariencia.PREDETERMINADO,
                                    strings.temaPredeterminado,
                                    strings.temaPredeterminadoDesc to Color(0xFF299893)
                                ),
                                Triple(
                                    TemaApariencia.OSCURO,
                                    strings.temaOscuro,
                                    strings.temaOscuroDesc to Color(0xFF090B0E)
                                ),
                                Triple(
                                    TemaApariencia.CLARO,
                                    strings.temaClaro,
                                    strings.temaClaroDesc to Color(0xFFF1F5F9)
                                )
                            )

                            opcionesTema.forEach { (temaEnum, titulo, descYColor) ->
                                val seleccionado = config.tema == temaEnum
                                Surface(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .clip(RoundedCornerShape(12.dp))
                                        .clickable { onCambiarTema(temaEnum) },
                                    shape = RoundedCornerShape(12.dp),
                                    color = if (seleccionado) colors.azulContenedor else colors.fondo,
                                    border = BorderStroke(
                                        width = if (seleccionado || config.altoContraste) 1.5.dp else 1.dp,
                                        color = if (seleccionado) colors.azulVariante else colors.borde
                                    )
                                ) {
                                    Row(
                                        modifier = Modifier.padding(12.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.SpaceBetween
                                    ) {
                                        Row(
                                            verticalAlignment = Alignment.CenterVertically,
                                            modifier = Modifier.weight(1f)
                                        ) {
                                            Box(
                                                modifier = Modifier
                                                    .size(24.dp)
                                                    .clip(CircleShape)
                                                    .background(descYColor.second)
                                                    .padding(2.dp)
                                            )
                                            Spacer(modifier = Modifier.width(12.dp))
                                            Column {
                                                Text(
                                                    text = titulo,
                                                    fontSize = 14.sp,
                                                    fontWeight = FontWeight.Bold,
                                                    color = colors.textoOscuro
                                                )
                                                Text(
                                                    text = descYColor.first,
                                                    fontSize = 12.sp,
                                                    fontWeight = pesoNormal,
                                                    color = colors.textoSecundario
                                                )
                                            }
                                        }
                                        RadioButton(
                                            selected = seleccionado,
                                            onClick = { onCambiarTema(temaEnum) },
                                            colors = RadioButtonDefaults.colors(selectedColor = colors.azulVariante)
                                        )
                                    }
                                }
                            }
                        }
                    }

                    // ==========================================
                    // 3. ACCESIBILIDAD
                    // ==========================================
                    SeccionConfigCard(
                        titulo = strings.seccionAccesibilidad,
                        icono = Icons.Rounded.AccessibilityNew,
                        altoContraste = config.altoContraste
                    ) {
                        Column(verticalArrangement = Arrangement.spacedBy(14.dp)) {
                            // 3A. Tamaño y grosor del texto
                            Text(
                                text = strings.subTamanoYGrosor,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.acentoBrillante
                            )

                            Text(
                                text = strings.labelTamanoLetra,
                                fontSize = 12.sp,
                                fontWeight = pesoMedio,
                                color = colors.textoSecundario
                            )

                            FlowRow(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                                verticalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                EscalaTexto.values().forEach { escalaOpcion ->
                                    val seleccionado = config.escalaTexto == escalaOpcion
                                    val nombreTamano = when (escalaOpcion) {
                                        EscalaTexto.NORMAL -> strings.tamanoNormal
                                        EscalaTexto.GRANDE -> strings.tamanoGrande
                                        EscalaTexto.MUY_GRANDE -> strings.tamanoMuyGrande
                                    }
                                    FilterChip(
                                        selected = seleccionado,
                                        onClick = { onCambiarEscalaTexto(escalaOpcion) },
                                        shape = RoundedCornerShape(10.dp),
                                        colors = FilterChipDefaults.filterChipColors(
                                            containerColor = colors.fondo,
                                            labelColor = colors.textoOscuro,
                                            selectedContainerColor = colors.azulContenedor,
                                            selectedLabelColor = colors.acentoBrillante
                                        ),
                                        border = FilterChipDefaults.filterChipBorder(
                                            enabled = true,
                                            selected = seleccionado,
                                            borderColor = colors.borde,
                                            selectedBorderColor = colors.azulVariante
                                        ),
                                        label = {
                                            Text(
                                                text = "$nombreTamano (${escalaOpcion.porcentaje})",
                                                fontSize = 12.sp,
                                                fontWeight = if (seleccionado || config.textoNegrita) FontWeight.Bold else FontWeight.Medium
                                            )
                                        }
                                    )
                                }
                            }

                            // Caja de vista previa de texto escalado
                            Surface(
                                shape = RoundedCornerShape(10.dp),
                                color = colors.fondo,
                                border = BorderStroke(1.dp, colors.borde),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Text(
                                    text = strings.vistaPreviaTexto,
                                    fontSize = 13.sp,
                                    fontWeight = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal,
                                    color = colors.textoOscuro,
                                    modifier = Modifier.padding(10.dp)
                                )
                            }

                            InterruptorAccesibilidad(
                                titulo = strings.labelTextoNegrita,
                                descripcion = strings.descTextoNegrita,
                                checked = config.textoNegrita,
                                textoNegrita = config.textoNegrita,
                                onCheckedChange = onToggleTextoNegrita
                            )

                            HorizontalDivider(color = colors.borde.copy(alpha = 0.6f))

                            // 3B. Contraste y color
                            Text(
                                text = strings.subContrasteYColor,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.acentoBrillante
                            )

                            InterruptorAccesibilidad(
                                titulo = strings.labelAltoContraste,
                                descripcion = strings.descAltoContraste,
                                checked = config.altoContraste,
                                textoNegrita = config.textoNegrita,
                                onCheckedChange = onToggleAltoContraste
                            )

                            Text(
                                text = strings.labelFiltroDaltonismo,
                                fontSize = 12.sp,
                                fontWeight = pesoMedio,
                                color = colors.textoSecundario
                            )

                            Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                                FiltroDaltonismo.values().forEach { filtroOpcion ->
                                    val seleccionado = config.filtroDaltonismo == filtroOpcion
                                    val etiquetaFiltro = when (filtroOpcion) {
                                        FiltroDaltonismo.NINGUNO -> strings.daltonismoNinguno
                                        FiltroDaltonismo.PROTANOPIA_DEUTERANOPIA -> strings.daltonismoProtanopia
                                        FiltroDaltonismo.TRITANOPIA -> strings.daltonismoTritanopia
                                    }
                                    Surface(
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .clip(RoundedCornerShape(10.dp))
                                            .clickable { onCambiarFiltroDaltonismo(filtroOpcion) },
                                        shape = RoundedCornerShape(10.dp),
                                        color = if (seleccionado) colors.azulContenedor else colors.fondo,
                                        border = BorderStroke(
                                            width = if (seleccionado) 1.5.dp else 1.dp,
                                            color = if (seleccionado) colors.azulVariante else colors.borde
                                        )
                                    ) {
                                        Row(
                                            modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
                                            verticalAlignment = Alignment.CenterVertically
                                        ) {
                                            Icon(
                                                imageVector = if (seleccionado) Icons.Rounded.RadioButtonChecked else Icons.Rounded.RadioButtonUnchecked,
                                                contentDescription = null,
                                                tint = if (seleccionado) colors.azulVariante else colors.textoSecundario,
                                                modifier = Modifier.size(18.dp)
                                            )
                                            Spacer(modifier = Modifier.width(10.dp))
                                            Text(
                                                text = etiquetaFiltro,
                                                fontSize = 13.sp,
                                                fontWeight = if (seleccionado || config.textoNegrita) FontWeight.Bold else FontWeight.Normal,
                                                color = colors.textoOscuro
                                            )
                                        }
                                    }
                                }
                            }

                            InterruptorAccesibilidad(
                                titulo = strings.labelIndicadoresReforzados,
                                descripcion = strings.descIndicadoresReforzados,
                                checked = config.indicadoresReforzados,
                                textoNegrita = config.textoNegrita,
                                onCheckedChange = onToggleIndicadoresReforzados
                            )

                            HorizontalDivider(color = colors.borde.copy(alpha = 0.6f))

                            // 3C. Reducir movimiento
                            Text(
                                text = strings.subMovimiento,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.acentoBrillante
                            )

                            InterruptorAccesibilidad(
                                titulo = strings.labelReducirMovimiento,
                                descripcion = strings.descReducirMovimiento,
                                checked = config.reducirMovimiento,
                                textoNegrita = config.textoNegrita,
                                onCheckedChange = onToggleReducirMovimiento
                            )
                        }
                    }
                }

                HorizontalDivider(color = colors.borde)

                // Pie de acciones
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 12.dp),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    OutlinedButton(
                        onClick = onRestaurarDefecto,
                        shape = RoundedCornerShape(12.dp),
                        border = BorderStroke(1.dp, colors.borde),
                        modifier = Modifier.weight(1f)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.RestartAlt,
                            contentDescription = null,
                            tint = colors.textoOscuro,
                            modifier = Modifier.size(18.dp)
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(
                            text = strings.btnRestaurarDefecto,
                            fontSize = 13.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = colors.textoOscuro
                        )
                    }

                    Button(
                        onClick = onCerrar,
                        shape = RoundedCornerShape(12.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = colors.azulVariante),
                        modifier = Modifier.weight(1.3f)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.Check,
                            contentDescription = null,
                            tint = Color.White,
                            modifier = Modifier.size(18.dp)
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(
                            text = strings.btnListoConfig,
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Bold,
                            color = Color.White
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun SeccionConfigCard(
    titulo: String,
    icono: ImageVector,
    altoContraste: Boolean,
    content: @Composable ColumnScope.() -> Unit
) {
    val colors = LocalAppColors.current
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(16.dp),
        border = BorderStroke(if (altoContraste) 1.5.dp else 1.dp, colors.borde),
        colors = CardDefaults.cardColors(containerColor = colors.superficie)
    ) {
        Column(
            modifier = Modifier.padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(
                    imageVector = icono,
                    contentDescription = null,
                    tint = colors.azulVariante,
                    modifier = Modifier.size(20.dp)
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = titulo,
                    fontSize = 15.sp,
                    fontWeight = FontWeight.Bold,
                    color = colors.textoOscuro
                )
            }
            content()
        }
    }
}

@Composable
private fun OpcionSeleccionChip(
    titulo: String,
    subtitulo: String,
    seleccionado: Boolean,
    altoContraste: Boolean,
    textoNegrita: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    val colors = LocalAppColors.current
    Surface(
        modifier = modifier
            .clip(RoundedCornerShape(12.dp))
            .clickable { onClick() },
        shape = RoundedCornerShape(12.dp),
        color = if (seleccionado) colors.azulContenedor else colors.fondo,
        border = BorderStroke(
            width = if (seleccionado || altoContraste) 1.5.dp else 1.dp,
            color = if (seleccionado) colors.azulVariante else colors.borde
        )
    ) {
        Row(
            modifier = Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = titulo,
                    fontSize = 14.sp,
                    fontWeight = FontWeight.Bold,
                    color = colors.textoOscuro
                )
                Text(
                    text = subtitulo,
                    fontSize = 11.sp,
                    fontWeight = if (textoNegrita) FontWeight.Bold else FontWeight.Normal,
                    color = colors.textoSecundario
                )
            }
            if (seleccionado) {
                Icon(
                    imageVector = Icons.Rounded.CheckCircle,
                    contentDescription = null,
                    tint = colors.azulVariante,
                    modifier = Modifier.size(18.dp)
                )
            }
        }
    }
}

@Composable
private fun InterruptorAccesibilidad(
    titulo: String,
    descripcion: String,
    checked: Boolean,
    textoNegrita: Boolean,
    onCheckedChange: (Boolean) -> Unit
) {
    val colors = LocalAppColors.current
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(10.dp))
            .clickable { onCheckedChange(!checked) }
            .padding(vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Column(
            modifier = Modifier
                .weight(1f)
                .padding(end = 12.dp)
        ) {
            Text(
                text = titulo,
                fontSize = 13.sp,
                fontWeight = FontWeight.Bold,
                color = colors.textoOscuro
            )
            Text(
                text = descripcion,
                fontSize = 12.sp,
                fontWeight = if (textoNegrita) FontWeight.Bold else FontWeight.Normal,
                color = colors.textoSecundario
            )
        }
        Switch(
            checked = checked,
            onCheckedChange = onCheckedChange,
            colors = SwitchDefaults.colors(
                checkedThumbColor = Color.White,
                checkedTrackColor = colors.azulVariante
            )
        )
    }
}