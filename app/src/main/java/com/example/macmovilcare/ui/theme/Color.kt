package com.example.macmovilcare.ui.theme

import androidx.compose.runtime.Composable
import androidx.compose.runtime.staticCompositionLocalOf
import androidx.compose.ui.graphics.Color
import com.example.macmovilcare.model.ConfiguracionApp
import com.example.macmovilcare.model.FiltroDaltonismo
import com.example.macmovilcare.model.TemaApariencia

data class AppColorPalette(
    val fondo: Color,
    val superficie: Color,
    val borde: Color,
    val textoOscuro: Color,
    val textoSecundario: Color,
    val azulVariante: Color,
    val acentoBrillante: Color,
    val azulContenedor: Color,
    val topBarInicio: Color,
    val topBarFin: Color,
    val topBarTexto: Color,
    val topBarSubtitulo: Color,
    val inputFondo: Color,
    val chipPerfilFondo: Color,
    val estadoAzul: Color,
    val estadoAzulFondo: Color,
    val estadoRojo: Color,
    val estadoRojoFondo: Color,
    val estadoVerde: Color,
    val estadoVerdeFondo: Color,
    val estadoAmarillo: Color,
    val estadoAmarilloFondo: Color,
    val esModoClaro: Boolean
)

private data class ColoresEstado(
    val estadoAzul: Color,
    val estadoAzulFondo: Color,
    val estadoRojo: Color,
    val estadoRojoFondo: Color,
    val estadoVerde: Color,
    val estadoVerdeFondo: Color,
    val estadoAmarillo: Color,
    val estadoAmarilloFondo: Color
)

fun construirPaletaColores(config: ConfiguracionApp): AppColorPalette {
    val esClaro = config.tema == TemaApariencia.CLARO

    // 1. Colores base según Apariencia (Predeterminado, Oscuro, Claro)
    var fondo: Color
    var superficie: Color
    var borde: Color
    var textoOscuro: Color
    var textoSecundario: Color
    var azulVariante: Color
    var acentoBrillante: Color
    var azulContenedor: Color
    var topBarInicio: Color
    var topBarFin: Color
    var topBarTexto: Color
    var topBarSubtitulo: Color
    var inputFondo: Color
    var chipPerfilFondo: Color

    when (config.tema) {
        TemaApariencia.PREDETERMINADO -> {
            fondo = Color(0xFF0E1517)
            superficie = Color(0xFF172225)
            borde = Color(0xFF283A3F)
            textoOscuro = Color(0xFFF1F5F9)
            textoSecundario = Color(0xFF94A3B8)
            azulVariante = Color(0xFF299893)
            acentoBrillante = Color(0xFF7CE8E2)
            azulContenedor = Color(0xFF153436)
            topBarInicio = Color(0xFF12272A)
            topBarFin = Color(0xFF1D4F4E)
            topBarTexto = Color.White
            topBarSubtitulo = Color(0xFFCBD5E1)
            inputFondo = Color(0xFF151F22)
            chipPerfilFondo = Color(0xFF143537)
        }
        TemaApariencia.OSCURO -> {
            fondo = Color(0xFF090B0E)
            superficie = Color(0xFF13171F)
            borde = Color(0xFF2B3240)
            textoOscuro = Color(0xFFF8FAFC)
            textoSecundario = Color(0xFFA1A1AA)
            azulVariante = Color(0xFF38BDF8)
            acentoBrillante = Color(0xFF7DD3FC)
            azulContenedor = Color(0xFF152738)
            topBarInicio = Color(0xFF0D1117)
            topBarFin = Color(0xFF1B2432)
            topBarTexto = Color.White
            topBarSubtitulo = Color(0xFFCBD5E1)
            inputFondo = Color(0xFF0F131A)
            chipPerfilFondo = Color(0xFF1A2536)
        }
        TemaApariencia.CLARO -> {
            fondo = Color(0xFFF1F5F9)
            superficie = Color(0xFFFFFFFF)
            borde = Color(0xFFCBD5E1)
            textoOscuro = Color(0xFF0F172A)
            textoSecundario = Color(0xFF475569)
            azulVariante = Color(0xFF0F766E)
            acentoBrillante = Color(0xFF0D9488)
            azulContenedor = Color(0xFFCCFBF1)
            topBarInicio = Color(0xFF0F766E)
            topBarFin = Color(0xFF115E59)
            topBarTexto = Color.White
            topBarSubtitulo = Color(0xFFE2E8F0)
            inputFondo = Color(0xFFF8FAFC)
            chipPerfilFondo = Color(0xFF134E4A)
        }
    }

    // 2. Ajuste si Alto Contraste está activo
    if (config.altoContraste) {
        if (esClaro) {
            fondo = Color(0xFFFFFFFF)
            superficie = Color(0xFFFFFFFF)
            borde = Color(0xFF000000)
            textoOscuro = Color(0xFF000000)
            textoSecundario = Color(0xFF111827)
            azulVariante = Color(0xFF004D40)
            acentoBrillante = Color(0xFF004D40)
            azulContenedor = Color(0xFFB2DFDB)
            topBarInicio = Color(0xFF000000)
            topBarFin = Color(0xFF111827)
            topBarTexto = Color.White
            topBarSubtitulo = Color(0xFFF1F5F9)
            inputFondo = Color(0xFFFFFFFF)
            chipPerfilFondo = Color(0xFF1F2937)
        } else {
            fondo = Color(0xFF000000)
            superficie = Color(0xFF0A0A0A)
            borde = Color(0xFFFFFFFF)
            textoOscuro = Color(0xFFFFFFFF)
            textoSecundario = Color(0xFFF1F5F9)
            azulVariante = Color(0xFF00E5FF)
            acentoBrillante = Color(0xFF84FFFF)
            azulContenedor = Color(0xFF00363A)
            topBarInicio = Color(0xFF000000)
            topBarFin = Color(0xFF0F172A)
            topBarTexto = Color.White
            topBarSubtitulo = Color.White
            inputFondo = Color(0xFF000000)
            chipPerfilFondo = Color(0xFF111827)
        }
    }

    // 3. Colores de Estados según Filtro de Daltonismo y Modo Claro/Oscuro
    val (estadoAzul, estadoAzulFondo, estadoRojo, estadoRojoFondo, estadoVerde, estadoVerdeFondo, estadoAmarillo, estadoAmarilloFondo) =
        when (config.filtroDaltonismo) {
            FiltroDaltonismo.NINGUNO -> {
                if (esClaro) {
                    ColoresEstado(
                        Color(0xFF0369A1), Color(0xFFE0F2FE),
                        Color(0xFFB91C1C), Color(0xFFFEE2E2),
                        Color(0xFF15803D), Color(0xFFDCFCE7),
                        Color(0xFFB45309), Color(0xFFFEF3C7)
                    )
                } else {
                    ColoresEstado(
                        Color(0xFF38BDF8), Color(0xFF0F293A),
                        Color(0xFFF87171), Color(0xFF3A181D),
                        Color(0xFF4ADE80), Color(0xFF133323),
                        Color(0xFFFBBF24), Color(0xFF382A12)
                    )
                }
            }
            // Protanopía / Deuteranopía: evita confusión rojo-verde usando Azul Intenso vs Ámbar/Naranja vs Cian
            FiltroDaltonismo.PROTANOPIA_DEUTERANOPIA -> {
                if (esClaro) {
                    ColoresEstado(
                        Color(0xFF1D4ED8), Color(0xFFDBEAFE),
                        Color(0xFFC2410C), Color(0xFFFFEDD5),
                        Color(0xFF0E7490), Color(0xFFCFFAFE),
                        Color(0xFFA16207), Color(0xFFFEF9C3)
                    )
                } else {
                    ColoresEstado(
                        Color(0xFF60A5FA), Color(0xFF172554),
                        Color(0xFFFB923C), Color(0xFF431407),
                        Color(0xFF22D3EE), Color(0xFF083344),
                        Color(0xFFFACC15), Color(0xFF422006)
                    )
                }
            }
            // Tritanopía: evita confusión azul-amarillo usando Coral/Carmesí vs Turquesa/Esmeralda vs Violeta
            FiltroDaltonismo.TRITANOPIA -> {
                if (esClaro) {
                    ColoresEstado(
                        Color(0xFF6D28D9), Color(0xFFEDE9FE),
                        Color(0xFFBE123C), Color(0xFFFFE4E6),
                        Color(0xFF0F766E), Color(0xFFCCFBF1),
                        Color(0xFF9D174D), Color(0xFFFCE7F3)
                    )
                } else {
                    ColoresEstado(
                        Color(0xFFC084FC), Color(0xFF2E1065),
                        Color(0xFFFB7185), Color(0xFF4C0519),
                        Color(0xFF2DD4BF), Color(0xFF042F2E),
                        Color(0xFFF472B6), Color(0xFF500724)
                    )
                }
            }
        }

    return AppColorPalette(
        fondo = fondo,
        superficie = superficie,
        borde = borde,
        textoOscuro = textoOscuro,
        textoSecundario = textoSecundario,
        azulVariante = azulVariante,
        acentoBrillante = acentoBrillante,
        azulContenedor = azulContenedor,
        topBarInicio = topBarInicio,
        topBarFin = topBarFin,
        topBarTexto = topBarTexto,
        topBarSubtitulo = topBarSubtitulo,
        inputFondo = inputFondo,
        chipPerfilFondo = chipPerfilFondo,
        estadoAzul = estadoAzul,
        estadoAzulFondo = estadoAzulFondo,
        estadoRojo = estadoRojo,
        estadoRojoFondo = estadoRojoFondo,
        estadoVerde = estadoVerde,
        estadoVerdeFondo = estadoVerdeFondo,
        estadoAmarillo = estadoAmarillo,
        estadoAmarilloFondo = estadoAmarilloFondo,
        esModoClaro = esClaro
    )
}

val LocalAppColors = staticCompositionLocalOf {
    construirPaletaColores(ConfiguracionApp())
}

// Propiedades reactivas globales para mantener compatibilidad total con todas las pantallas
val GrisFondo: Color
    @Composable get() = LocalAppColors.current.fondo

val GrisSuperficie: Color
    @Composable get() = LocalAppColors.current.superficie

val GrisBorde: Color
    @Composable get() = LocalAppColors.current.borde

val TextoOscuro: Color
    @Composable get() = LocalAppColors.current.textoOscuro

val TextoSecundario: Color
    @Composable get() = LocalAppColors.current.textoSecundario

val AzulVariante: Color
    @Composable get() = LocalAppColors.current.azulVariante

val AzulContenedor: Color
    @Composable get() = LocalAppColors.current.azulContenedor

val EstadoAzul: Color
    @Composable get() = LocalAppColors.current.estadoAzul

val EstadoAzulFondo: Color
    @Composable get() = LocalAppColors.current.estadoAzulFondo

val EstadoRojo: Color
    @Composable get() = LocalAppColors.current.estadoRojo

val EstadoRojoFondo: Color
    @Composable get() = LocalAppColors.current.estadoRojoFondo

val EstadoVerde: Color
    @Composable get() = LocalAppColors.current.estadoVerde

val EstadoVerdeFondo: Color
    @Composable get() = LocalAppColors.current.estadoVerdeFondo

val EstadoAmarillo: Color
    @Composable get() = LocalAppColors.current.estadoAmarillo

val EstadoAmarilloFondo: Color
    @Composable get() = LocalAppColors.current.estadoAmarilloFondo