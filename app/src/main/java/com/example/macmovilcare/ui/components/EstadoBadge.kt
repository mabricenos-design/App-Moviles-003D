package com.example.macmovilcare.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.Icon
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.EstadoOrden
import com.example.macmovilcare.model.IdiomaApp
import com.example.macmovilcare.ui.theme.LocalAppColors
import com.example.macmovilcare.ui.theme.LocalAppConfig
import com.example.macmovilcare.ui.theme.LocalAppStrings

@Composable
fun EstadoBadge(estado: EstadoOrden) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current

    val (colorTexto, colorFondo, iconoEstado, formaSimbolo) = when (estado) {
        EstadoOrden.INGRESADO -> Quadruple(
            colors.estadoAzul,
            colors.estadoAzulFondo,
            Icons.Rounded.Inbox,
            "●"
        )
        EstadoOrden.EN_DIAGNOSTICO -> Quadruple(
            colors.estadoAmarillo,
            colors.estadoAmarilloFondo,
            Icons.Rounded.Search,
            "◆"
        )
        EstadoOrden.COTIZADO_PENDIENTE -> Quadruple(
            colors.estadoRojo,
            colors.estadoRojoFondo,
            Icons.Rounded.WarningAmber,
            "▲"
        )
        EstadoOrden.APROBADO -> Quadruple(
            colors.estadoVerde,
            colors.estadoVerdeFondo,
            Icons.Rounded.ThumbUp,
            "✓"
        )
        EstadoOrden.RECHAZADO -> Quadruple(
            colors.estadoRojo,
            colors.estadoRojoFondo,
            Icons.Rounded.Cancel,
            "✕"
        )
        EstadoOrden.EN_REPARACION -> Quadruple(
            colors.estadoAzul,
            colors.estadoAzulFondo,
            Icons.Rounded.Build,
            "⚙"
        )
        EstadoOrden.LISTO_PARA_ENTREGA -> Quadruple(
            colors.estadoVerde,
            colors.estadoVerdeFondo,
            Icons.Rounded.Inventory2,
            "★"
        )
        EstadoOrden.ENTREGADO -> Quadruple(
            colors.estadoVerde,
            colors.estadoVerdeFondo,
            Icons.Rounded.CheckCircle,
            "■"
        )
    }

    val etiquetaEstado = strings.nombreEstado(estado, config.idioma == IdiomaApp.EN)

    Surface(
        shape = RoundedCornerShape(50),
        color = colorFondo,
        border = BorderStroke(
            width = if (config.altoContraste || config.indicadoresReforzados) 1.5.dp else 1.dp,
            color = colorTexto.copy(alpha = if (config.altoContraste) 1f else 0.6f)
        )
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(horizontal = 9.dp, vertical = 4.dp)
        ) {
            if (config.indicadoresReforzados) {
                Icon(
                    imageVector = iconoEstado,
                    contentDescription = null,
                    tint = colorTexto,
                    modifier = Modifier.size(13.dp)
                )
                Spacer(modifier = Modifier.width(4.dp))
                Text(
                    text = "$formaSimbolo $etiquetaEstado",
                    fontSize = 10.sp,
                    fontWeight = FontWeight.Bold,
                    color = colorTexto
                )
            } else {
                Text(
                    text = etiquetaEstado,
                    fontSize = 10.sp,
                    fontWeight = FontWeight.Bold,
                    color = colorTexto
                )
            }
        }
    }
}

private data class Quadruple<A, B, C, D>(
    val first: A,
    val second: B,
    val third: C,
    val fourth: D
)