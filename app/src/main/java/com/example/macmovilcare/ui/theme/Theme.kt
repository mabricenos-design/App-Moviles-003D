package com.example.macmovilcare.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.CompositionLocalProvider
import androidx.compose.runtime.remember
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Density
import com.example.macmovilcare.model.ConfiguracionApp

val LocalAppConfig = staticCompositionLocalOf { ConfiguracionApp() }

@Composable
fun MCmovilCareTheme(
    config: ConfiguracionApp = ConfiguracionApp(),
    content: @Composable () -> Unit
) {
    val paleta = remember(config) { construirPaletaColores(config) }
    val strings = remember(config.idioma) { obtenerStringsParaIdioma(config.idioma) }

    val colorScheme = if (paleta.esModoClaro) {
        lightColorScheme(
            primary = paleta.azulVariante,
            onPrimary = androidx.compose.ui.graphics.Color.White,
            primaryContainer = paleta.azulContenedor,
            onPrimaryContainer = paleta.textoOscuro,
            background = paleta.fondo,
            onBackground = paleta.textoOscuro,
            surface = paleta.superficie,
            onSurface = paleta.textoOscuro,
            surfaceVariant = paleta.superficie,
            onSurfaceVariant = paleta.textoSecundario,
            outline = paleta.borde,
            error = paleta.estadoRojo,
            errorContainer = paleta.estadoRojoFondo
        )
    } else {
        darkColorScheme(
            primary = paleta.azulVariante,
            onPrimary = androidx.compose.ui.graphics.Color.White,
            primaryContainer = paleta.azulContenedor,
            onPrimaryContainer = paleta.textoOscuro,
            background = paleta.fondo,
            onBackground = paleta.textoOscuro,
            surface = paleta.superficie,
            onSurface = paleta.textoOscuro,
            surfaceVariant = paleta.superficie,
            onSurfaceVariant = paleta.textoSecundario,
            outline = paleta.borde,
            error = paleta.estadoRojo,
            errorContainer = paleta.estadoRojoFondo
        )
    }

    val baseTypography = Typography()
    val appTypography = remember(config.textoNegrita) {
        if (!config.textoNegrita) {
            baseTypography
        } else {
            Typography(
                displayLarge = baseTypography.displayLarge.copy(fontWeight = FontWeight.Bold),
                displayMedium = baseTypography.displayMedium.copy(fontWeight = FontWeight.Bold),
                displaySmall = baseTypography.displaySmall.copy(fontWeight = FontWeight.Bold),
                headlineLarge = baseTypography.headlineLarge.copy(fontWeight = FontWeight.Bold),
                headlineMedium = baseTypography.headlineMedium.copy(fontWeight = FontWeight.Bold),
                headlineSmall = baseTypography.headlineSmall.copy(fontWeight = FontWeight.Bold),
                titleLarge = baseTypography.titleLarge.copy(fontWeight = FontWeight.Bold),
                titleMedium = baseTypography.titleMedium.copy(fontWeight = FontWeight.Bold),
                titleSmall = baseTypography.titleSmall.copy(fontWeight = FontWeight.Bold),
                bodyLarge = baseTypography.bodyLarge.copy(fontWeight = FontWeight.Bold),
                bodyMedium = baseTypography.bodyMedium.copy(fontWeight = FontWeight.Bold),
                bodySmall = baseTypography.bodySmall.copy(fontWeight = FontWeight.SemiBold),
                labelLarge = baseTypography.labelLarge.copy(fontWeight = FontWeight.Bold),
                labelMedium = baseTypography.labelMedium.copy(fontWeight = FontWeight.Bold),
                labelSmall = baseTypography.labelSmall.copy(fontWeight = FontWeight.Bold)
            )
        }
    }

    val currentDensity = LocalDensity.current
    val customDensity = Density(
        density = currentDensity.density,
        fontScale = currentDensity.fontScale * config.escalaTexto.factor
    )

    CompositionLocalProvider(
        LocalAppConfig provides config,
        LocalAppColors provides paleta,
        LocalAppStrings provides strings,
        LocalDensity provides customDensity
    ) {
        MaterialTheme(
            colorScheme = colorScheme,
            typography = appTypography,
            content = content
        )
    }
}