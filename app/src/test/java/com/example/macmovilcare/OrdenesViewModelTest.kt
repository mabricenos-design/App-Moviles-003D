package com.example.macmovilcare

import android.app.Application
import android.app.NotificationManager
import android.content.Context
import android.net.ConnectivityManager
import com.example.macmovilcare.data.local.AppDatabase
import com.example.macmovilcare.data.local.dao.OrdenesDao
import com.example.macmovilcare.data.local.entity.OrdenEntity
import com.example.macmovilcare.viewmodel.OrdenesViewModel
import io.mockk.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.test.StandardTestDispatcher
import kotlinx.coroutines.test.advanceUntilIdle
import kotlinx.coroutines.test.resetMain
import kotlinx.coroutines.test.runTest
import kotlinx.coroutines.test.setMain
import org.junit.After
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test

@OptIn(ExperimentalCoroutinesApi::class)
class OrdenesViewModelTest {

    private val testDispatcher = StandardTestDispatcher()
    private lateinit var application: Application
    private lateinit var notificationManager: NotificationManager
    private lateinit var connectivityManager: ConnectivityManager
    private lateinit var db: AppDatabase
    private lateinit var dao: OrdenesDao
    private lateinit var ordenesFlow: MutableStateFlow<List<OrdenEntity>>
    private lateinit var viewModel: OrdenesViewModel

    @Before
    fun setUp() {
        Dispatchers.setMain(testDispatcher)
        application = mockk(relaxed = true)
        notificationManager = mockk(relaxed = true)
        connectivityManager = mockk(relaxed = true)
        db = mockk(relaxed = true)
        dao = mockk(relaxed = true)
        ordenesFlow = MutableStateFlow(emptyList())

        every { application.applicationContext } returns application
        every { application.getSystemService(Context.NOTIFICATION_SERVICE) } returns notificationManager
        every { application.getSystemService(NotificationManager::class.java) } returns notificationManager
        every { application.getSystemService(Context.CONNECTIVITY_SERVICE) } returns connectivityManager
        every { application.getSystemService(ConnectivityManager::class.java) } returns connectivityManager

        mockkObject(AppDatabase)
        every { AppDatabase.getDatabase(any()) } returns db
        every { db.ordenDao() } returns dao
        every { dao.obtenerTodasLasOrdenes() } returns ordenesFlow

        viewModel = OrdenesViewModel(application)
    }

    @After
    fun tearDown() {
        unmockkObject(AppDatabase)
        Dispatchers.resetMain()
    }

    @Test
    fun `dispararNotificacionNuevaSolicitud actualiza mensaje y limpiarNotificacion lo borra`() {
        viewModel.dispararNotificacionNuevaSolicitud("EQ-900", "No enciende")

        assertEquals(
            "Nueva solicitud recibida para equipo EQ-900: No enciende",
            viewModel.notificacionTecnico.value
        )

        viewModel.limpiarNotificacion()
        assertNull(viewModel.notificacionTecnico.value)
    }

    @Test
    fun `seleccionarOrden con id inexistente deja ordenSeleccionada en null`() = runTest {
        advanceUntilIdle()
        viewModel.seleccionarOrden("9999")
        assertNull(viewModel.ordenSeleccionada.value)
    }

    @Test
    fun `responderSolicitudComoTecnico se ejecuta sin excepciones`() = runTest {
        viewModel.responderSolicitudComoTecnico(
            ordenId = "101",
            diagnostico = "Pantalla quebrada",
            monto = 55000.0,
            detalles = "Cambio de pantalla"
        )
        advanceUntilIdle()
        assertTrue(true)
    }

    @Test
    fun `responderCotizacion se ejecuta sin excepciones`() = runTest {
        viewModel.responderCotizacion("101", aprobada = true)
        viewModel.responderCotizacion("102", aprobada = false)
        advanceUntilIdle()
        assertTrue(true)
    }
}