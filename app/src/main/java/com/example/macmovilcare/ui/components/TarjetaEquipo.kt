package com.example.macmovilcare.ui.components

import androidx.compose.animation.animateContentSize
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Build
import androidx.compose.material.icons.rounded.DateRange
import androidx.compose.material.icons.rounded.DeleteOutline
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.OrdenTrabajo
import com.example.macmovilcare.ui.theme.*

@Composable
fun TarjetaOrden(
    orden: OrdenTrabajo,
    nombreEquipo: String,
    onClick: () -> Unit,
    onEliminarClick: (() -> Unit)? = null
) {
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal

    val animacionModifier = if (config.reducirMovimiento) {
        Modifier
    } else {
        Modifier.animateContentSize()
    }

    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 5.dp)
            .then(animacionModifier)
            .clip(RoundedCornerShape(14.dp))
            .clickable { onClick() },
        shape = RoundedCornerShape(14.dp),
        border = BorderStroke(
            width = if (config.altoContraste) 1.5.dp else 1.dp,
            color = GrisBorde.copy(alpha = if (config.altoContraste) 1f else 0.75f)
        ),
        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
    ) {
        Column(modifier = Modifier.padding(14.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.weight(1f)
                ) {
                    Box(
                        modifier = Modifier
                            .size(34.dp)
                            .clip(RoundedCornerShape(9.dp))
                            .background(AzulContenedor),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.Build,
                            contentDescription = null,
                            tint = AzulVariante,
                            modifier = Modifier.size(16.dp)
                        )
                    }
                    Spacer(modifier = Modifier.width(10.dp))
                    Column {
                        Text(
                            text = "${strings.ordenLabel} #${orden.id}",
                            fontSize = 15.sp,
                            fontWeight = FontWeight.Bold,
                            color = TextoOscuro
                        )
                        Text(
                            text = nombreEquipo,
                            fontSize = 12.sp,
                            fontWeight = pesoNormal,
                            color = TextoSecundario,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis
                        )
                    }
                }

                Spacer(modifier = Modifier.width(6.dp))

                Row(verticalAlignment = Alignment.CenterVertically) {
                    EstadoBadge(estado = orden.estado)
                    if (onEliminarClick != null) {
                        Spacer(modifier = Modifier.width(2.dp))
                        IconButton(
                            onClick = onEliminarClick,
                            modifier = Modifier.size(30.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.DeleteOutline,
                                contentDescription = strings.eliminar,
                                tint = MaterialTheme.colorScheme.error,
                                modifier = Modifier.size(18.dp)
                            )
                        }
                    }
                }
            }

            if (!orden.diagnostico.isNullOrBlank()) {
                Spacer(modifier = Modifier.height(8.dp))
                Text(
                    text = orden.diagnostico,
                    fontSize = 13.sp,
                    fontWeight = pesoNormal,
                    color = TextoOscuro.copy(alpha = 0.9f),
                    maxLines = if (config.escalaTexto.factor > 1.0f) 4 else 2,
                    overflow = TextOverflow.Ellipsis
                )
            }

            Spacer(modifier = Modifier.height(8.dp))
            HorizontalDivider(color = GrisBorde.copy(alpha = 0.5f))
            Spacer(modifier = Modifier.height(6.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.weight(1f)
                ) {
                    Icon(
                        imageVector = Icons.Rounded.DateRange,
                        contentDescription = null,
                        tint = TextoSecundario,
                        modifier = Modifier.size(13.dp)
                    )
                    Spacer(modifier = Modifier.width(4.dp))
                    Text(
                        text = "${strings.ingresoLabel} ${orden.fechaIngreso}",
                        fontSize = 11.sp,
                        fontWeight = pesoNormal,
                        color = TextoSecundario
                    )
                }

                Text(
                    text = strings.verDetalle,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold,
                    color = AzulVariante
                )
            }
        }
    }
}