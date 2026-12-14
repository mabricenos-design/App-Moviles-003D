package com.example.macmovilcare.viewmodel

import android.app.Application
import android.content.Context
import androidx.lifecycle.AndroidViewModel
import com.example.macmovilcare.model.ConfiguracionApp
import com.example.macmovilcare.model.EscalaTexto
import com.example.macmovilcare.model.FiltroDaltonismo
import com.example.macmovilcare.model.IdiomaApp
import com.example.macmovilcare.model.TemaApariencia
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update

class ConfiguracionViewModel(application: Application) : AndroidViewModel(application) {

    private val prefs = application.getSharedPreferences("mcmovil_config_pref", Context.MODE_PRIVATE)

    private val _config = MutableStateFlow(cargarConfiguracionGuardada())
    val config: StateFlow<ConfiguracionApp> = _config.asStateFlow()

    private fun cargarConfiguracionGuardada(): ConfiguracionApp {
        val idioma = runCatching {
            IdiomaApp.valueOf(prefs.getString("idioma", IdiomaApp.ES.name) ?: IdiomaApp.ES.name)
        }.getOrDefault(IdiomaApp.ES)

        val tema = runCatching {
            TemaApariencia.valueOf(
                prefs.getString("tema", TemaApariencia.PREDETERMINADO.name)
                    ?: TemaApariencia.PREDETERMINADO.name
            )
        }.getOrDefault(TemaApariencia.PREDETERMINADO)

        val escalaTexto = runCatching {
            EscalaTexto.valueOf(
                prefs.getString("escala_texto", EscalaTexto.NORMAL.name) ?: EscalaTexto.NORMAL.name
            )
        }.getOrDefault(EscalaTexto.NORMAL)

        val filtroDaltonismo = runCatching {
            FiltroDaltonismo.valueOf(
                prefs.getString("filtro_daltonismo", FiltroDaltonismo.NINGUNO.name)
                    ?: FiltroDaltonismo.NINGUNO.name
            )
        }.getOrDefault(FiltroDaltonismo.NINGUNO)

        return ConfiguracionApp(
            idioma = idioma,
            tema = tema,
            escalaTexto = escalaTexto,
            textoNegrita = prefs.getBoolean("texto_negrita", false),
            altoContraste = prefs.getBoolean("alto_contraste", false),
            filtroDaltonismo = filtroDaltonismo,
            indicadoresReforzados = prefs.getBoolean("indicadores_reforzados", false),
            reducirMovimiento = prefs.getBoolean("reducir_movimiento", false)
        )
    }

    private fun guardarConfiguracion(nueva: ConfiguracionApp) {
        _config.value = nueva
        prefs.edit()
            .putString("idioma", nueva.idioma.name)
            .putString("tema", nueva.tema.name)
            .putString("escala_texto", nueva.escalaTexto.name)
            .putBoolean("texto_negrita", nueva.textoNegrita)
            .putBoolean("alto_contraste", nueva.altoContraste)
            .putString("filtro_daltonismo", nueva.filtroDaltonismo.name)
            .putBoolean("indicadores_reforzados", nueva.indicadoresReforzados)
            .putBoolean("reducir_movimiento", nueva.reducirMovimiento)
            .apply()
    }

    fun cambiarIdioma(idioma: IdiomaApp) {
        guardarConfiguracion(_config.value.copy(idioma = idioma))
    }

    fun cambiarTema(tema: TemaApariencia) {
        guardarConfiguracion(_config.value.copy(tema = tema))
    }

    fun cambiarEscalaTexto(escala: EscalaTexto) {
        guardarConfiguracion(_config.value.copy(escalaTexto = escala))
    }

    fun toggleTextoNegrita(activo: Boolean) {
        guardarConfiguracion(_config.value.copy(textoNegrita = activo))
    }

    fun toggleAltoContraste(activo: Boolean) {
        guardarConfiguracion(_config.value.copy(altoContraste = activo))
    }

    fun cambiarFiltroDaltonismo(filtro: FiltroDaltonismo) {
        guardarConfiguracion(_config.value.copy(filtroDaltonismo = filtro))
    }

    fun toggleIndicadoresReforzados(activo: Boolean) {
        guardarConfiguracion(_config.value.copy(indicadoresReforzados = activo))
    }

    fun toggleReducirMovimiento(activo: Boolean) {
        guardarConfiguracion(_config.value.copy(reducirMovimiento = activo))
    }

    fun restablecerValoresPorDefecto() {
        guardarConfiguracion(ConfiguracionApp())
    }
}