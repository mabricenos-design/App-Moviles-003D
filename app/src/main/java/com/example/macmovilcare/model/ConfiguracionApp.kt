package com.example.macmovilcare.model

enum class IdiomaApp(val codigo: String, val etiqueta: String) {
    ES("es", "Español"),
    EN("en", "English")
}

enum class TemaApariencia {
    PREDETERMINADO, // Colores corporativos Dark Teal originales
    OSCURO,         // Modo Oscuro profundo
    CLARO           // Modo Claro
}

enum class EscalaTexto(val factor: Float, val porcentaje: String) {
    NORMAL(1.0f, "100%"),
    GRANDE(1.15f, "115%"),
    MUY_GRANDE(1.30f, "130%")
}

enum class FiltroDaltonismo {
    NINGUNO,
    PROTANOPIA_DEUTERANOPIA, // Rojo-Verde -> Paleta Azul / Ámbar / Cian
    TRITANOPIA               // Azul-Amarillo -> Paleta Coral / Turquesa / Violeta
}

data class ConfiguracionApp(
    val idioma: IdiomaApp = IdiomaApp.ES,
    val tema: TemaApariencia = TemaApariencia.PREDETERMINADO,
    val escalaTexto: EscalaTexto = EscalaTexto.NORMAL,
    val textoNegrita: Boolean = false,
    val altoContraste: Boolean = false,
    val filtroDaltonismo: FiltroDaltonismo = FiltroDaltonismo.NINGUNO,
    val indicadoresReforzados: Boolean = false,
    val reducirMovimiento: Boolean = false
)