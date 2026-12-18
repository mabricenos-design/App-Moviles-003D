package com.example.macmovilcare

import android.app.Application
import com.example.macmovilcare.data.local.AppDatabase
import com.example.macmovilcare.data.local.dao.OrdenesDao
import com.example.macmovilcare.viewmodel.SolicitudViewModel
import io.mockk.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.advanceTimeBy
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class SolicitudViewModelTest {

    private val testDispatcher = StandardTestDispatcher()
    private lateinit var application: Application
    private lateinit var db: AppDatabase
    private lateinit var dao: OrdenesDao
    private lateinit var viewModel: SolicitudViewModel

    @Before
    fun setUp() {
        Dispatchers.setMain(testDispatcher)
        application = mockk(relaxed = true)
        db = mockk(relaxed = true)
        dao = mockk(relaxed = true)

        mockkObject(AppDatabase)
        every { AppDatabase.getDatabase(any()) } returns db
        every { db.ordenDao() } returns dao
        every { dao.obtenerTodasLasOrdenes() } returns flowOf(emptyList())

        viewModel = SolicitudViewModel(application)
    }

    @After
    fun tearDown() {
        unmockkObject(AppDatabase)
        Dispatchers.resetMain()
    }

    @Test
    fun `enviarSolicitud con campos vacios muestra ambos errores`() {
        var llamado = false
        viewModel.enviarSolicitud { _, _ -> llamado = true }

        assertFalse(llamado)
        assertEquals(
            "Debe ingresar el ID o N° de serie del equipo",
            viewModel.uiState.value.errores.equipoId
        )
        assertEquals(
            "Debe detallar el problema reportado",
            viewModel.uiState.value.errores.descripcionProblema
        )
    }

    @Test
    fun `onEquipoIdChange y onDescripcionChange limpian sus errores`() {
        viewModel.enviarSolicitud()

        viewModel.onEquipoIdChange("EQ-777")
        viewModel.onDescripcionChange("No carga batería")

        assertEquals("EQ-777", viewModel.uiState.value.equipoId)
        assertEquals("No carga batería", viewModel.uiState.value.descripcionProblema)
        assertNull(viewModel.uiState.value.errores.equipoId)
        assertNull(viewModel.uiState.value.errores.descripcionProblema)
    }

    @Test
    fun `enviarSolicitud valida inicia flujo sin errores`() = runTest {
        viewModel.onEquipoIdChange("EQ-777")
        viewModel.onDescripcionChange("Pantalla parpadea")

        viewModel.enviarSolicitud { _, _ -> }

        advanceUntilIdle()
        advanceTimeBy(1000)
        advanceUntilIdle()

        assertNull(viewModel.uiState.value.errores.equipoId)
        assertNull(viewModel.uiState.value.errores.descripcionProblema)
    }

    @Test
    fun `limpiarFormulario reinicia el estado`() {
        viewModel.onEquipoIdChange("EQ-777")
        viewModel.onDescripcionChange("Falla teclado")

        viewModel.limpiarFormulario()

        assertEquals("", viewModel.uiState.value.equipoId)
        assertEquals("", viewModel.uiState.value.descripcionProblema)
        assertNull(viewModel.uiState.value.mensajeExito)
    }
}