package com.example.macmovilcare

import android.app.Application
import android.content.Context
import android.content.SharedPreferences
import com.example.macmovilcare.model.*
import com.example.macmovilcare.viewmodel.ConfiguracionViewModel
import io.mockk.*
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

class ConfiguracionViewModelTest {

    private lateinit var application: Application
    private lateinit var prefs: SharedPreferences
    private lateinit var editor: SharedPreferences.Editor
    private lateinit var viewModel: ConfiguracionViewModel

    @Before
    fun setUp() {
        application = mockk(relaxed = true)
        prefs = mockk(relaxed = true)
        editor = mockk(relaxed = true)

        every { application.getSharedPreferences("mcmovil_config_pref", Context.MODE_PRIVATE) } returns prefs
        every { prefs.edit() } returns editor
        every { editor.putString(any(), any()) } returns editor
        every { editor.putBoolean(any(), any()) } returns editor
        every { editor.apply() } just Runs

        every { prefs.getString("idioma", any()) } returns IdiomaApp.ES.name
        every { prefs.getString("tema", any()) } returns TemaApariencia.PREDETERMINADO.name
        every { prefs.getString("escala_texto", any()) } returns EscalaTexto.NORMAL.name
        every { prefs.getString("filtro_daltonismo", any()) } returns FiltroDaltonismo.NINGUNO.name
        every { prefs.getBoolean(any(), any()) } returns false

        viewModel = ConfiguracionViewModel(application)
    }

    @Test
    fun `carga valores por defecto si SharedPreferences tiene valores invalidos`() {
        every { prefs.getString("idioma", any()) } returns "INVALIDO"
        every { prefs.getString("tema", any()) } returns "INVALIDO"
        every { prefs.getString("escala_texto", any()) } returns "INVALIDO"
        every { prefs.getString("filtro_daltonismo", any()) } returns "INVALIDO"

        val vm = ConfiguracionViewModel(application)

        assertEquals(ConfiguracionApp(), vm.config.value)
    }

    @Test
    fun `cambiarIdioma y cambiarTema actualizan estado y persisten en prefs`() {
        viewModel.cambiarIdioma(IdiomaApp.EN)
        viewModel.cambiarTema(TemaApariencia.OSCURO)

        assertEquals(IdiomaApp.EN, viewModel.config.value.idioma)
        assertEquals(TemaApariencia.OSCURO, viewModel.config.value.tema)
        verify { editor.putString("idioma", IdiomaApp.EN.name) }
        verify { editor.putString("tema", TemaApariencia.OSCURO.name) }
        verify(atLeast = 2) { editor.apply() }
    }

    @Test
    fun `toggles de accesibilidad actualizan correctamente el estado`() {
        viewModel.toggleTextoNegrita(true)
        viewModel.toggleAltoContraste(true)
        viewModel.toggleIndicadoresReforzados(true)
        viewModel.toggleReducirMovimiento(true)

        val config = viewModel.config.value
        assertTrue(config.textoNegrita)
        assertTrue(config.altoContraste)
        assertTrue(config.indicadoresReforzados)
        assertTrue(config.reducirMovimiento)
    }

    @Test
    fun `restablecerValoresPorDefecto vuelve a ConfiguracionApp por defecto`() {
        viewModel.toggleAltoContraste(true)
        viewModel.cambiarIdioma(IdiomaApp.EN)

        viewModel.restablecerValoresPorDefecto()

        assertEquals(ConfiguracionApp(), viewModel.config.value)
    }
}