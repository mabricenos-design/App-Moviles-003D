package com.example.macmovilcare.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.rounded.Devices
import androidx.compose.material.icons.rounded.Send
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.SolicitudUiState
import com.example.macmovilcare.ui.components.CampoTextoCustom
import com.example.macmovilcare.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CrearSolicitudScreen(
    state: SolicitudUiState,
    onEquipoIdChange: (String) -> Unit,
    onDescripcionChange: (String) -> Unit,
    onEnviarSolicitud: () -> Unit,
    onVolver: () -> Unit
) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
    val esAltoContrasteOscuro = config.altoContraste && !colors.esModoClaro
    val textoSobreGradiente = if (esAltoContrasteOscuro && colors.azulVariante.luminance() > 0.5f) {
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

    Scaffold(
        containerColor = GrisFondo,
        topBar = {
            TopAppBar(
                colors = TopAppBarDefaults.topAppBarColors(containerColor = colors.topBarInicio),
                title = {
                    Text(
                        strings.solicitudTitulo,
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
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(18.dp),
                border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
            ) {
                Column(modifier = Modifier.padding(18.dp)) {
                    Text(
                        text = strings.solicitudDatosEquipo,
                        fontSize = 16.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextoOscuro
                    )
                    Text(
                        text = strings.solicitudSubtituloEquipo,
                        fontSize = 12.sp,
                        fontWeight = pesoNormal,
                        color = TextoSecundario
                    )

                    Spacer(modifier = Modifier.height(16.dp))

                    CampoTextoCustom(
                        valor = state.equipoId,
                        onValueChange = onEquipoIdChange,
                        label = strings.solicitudEquipoIdLabel,
                        error = state.errores.equipoId,
                        leadingIcon = {
                            Icon(
                                Icons.Rounded.Devices,
                                contentDescription = null,
                                tint = AzulVariante,
                                modifier = Modifier.size(20.dp)
                            )
                        }
                    )

                    Spacer(modifier = Modifier.height(10.dp))

                    CampoTextoCustom(
                        valor = state.descripcionProblema,
                        onValueChange = onDescripcionChange,
                        label = strings.solicitudDescripcionLabel,
                        error = state.errores.descripcionProblema,
                        singleLine = false,
                        minLines = 4
                    )

                    Spacer(modifier = Modifier.height(20.dp))

                    Button(
                        onClick = onEnviarSolicitud,
                        enabled = !state.cargando,
                        shape = RoundedCornerShape(12.dp),
                        contentPadding = PaddingValues(0.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                        modifier = Modifier
                            .fillMaxWidth()
                            .defaultMinSize(minHeight = 46.dp)
                            .clip(RoundedCornerShape(12.dp))
                            .then(fondoBotonPrincipal)
                    ) {
                        if (state.cargando) {
                            CircularProgressIndicator(
                                color = textoSobreGradiente,
                                strokeWidth = 2.dp,
                                modifier = Modifier.size(20.dp)
                            )
                        } else {
                            Icon(
                                Icons.Rounded.Send,
                                contentDescription = null,
                                modifier = Modifier.size(16.dp),
                                tint = textoSobreGradiente
                            )
                            Spacer(modifier = Modifier.width(8.dp))
                            Text(
                                strings.solicitudBtnEnviar,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold,
                                color = textoSobreGradiente
                            )
                        }
                    }
                }
            }

            state.mensajeExito?.let { mensaje ->
                Spacer(modifier = Modifier.height(14.dp))
                Card(
                    shape = RoundedCornerShape(14.dp),
                    colors = CardDefaults.cardColors(containerColor = AzulContenedor),
                    border = BorderStroke(
                        width = if (config.altoContraste) 1.5.dp else 1.dp,
                        color = AzulVariante.copy(alpha = if (config.altoContraste) 1f else 0.6f)
                    ),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text(
                        text = mensaje,
                        modifier = Modifier.padding(12.dp),
                        color = TextoOscuro,
                        fontWeight = FontWeight.Medium,
                        fontSize = 13.sp
                    )
                }
            }
        }
    }
}