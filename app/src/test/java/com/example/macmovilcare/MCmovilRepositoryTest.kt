package com.example.macmovilcare

import com.example.macmovilcare.data.local.dao.OrdenesDao
import com.example.macmovilcare.data.local.entity.OrdenEntity
import com.example.macmovilcare.data.remote.ApiService
import com.example.macmovilcare.data.remote.dto.*
import com.example.macmovilcare.data.repository.MCmovilRepository
import io.mockk.*
import kotlinx.coroutines.flow.flowOf
import kotlinx.coroutines.test.runTest
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.ResponseBody.Companion.toResponseBody
import org.junit.Assert.*
import org.junit.Before
import org.junit.Test
import retrofit2.Response
import java.io.IOException

class MCmovilRepositoryTest {

    private lateinit var ordenDao: OrdenesDao
    private lateinit var apiService: ApiService
    private lateinit var repository: MCmovilRepository

    @Before
    fun setUp() {
        ordenDao = mockk(relaxed = true)
        apiService = mockk(relaxed = true)
        every { ordenDao.obtenerTodasLasOrdenes() } returns flowOf(emptyList())
        repository = MCmovilRepository(ordenDao = ordenDao, apiService = apiService)
    }

    @Test
    fun `sincronizarOrdenes descarga desde API y guarda en Room incluyendo cotizacion`() = runTest {
        val listaRemota = listOf(
            OrdenDto(
                id = "101",
                equipoId = "EQ-550",
                clienteId = "CLI-01",
                fechaIngreso = "10-10-2026",
                estado = "ingresado",
                diagnostico = "Falla en pantalla",
                montoTotal = 45000.0,
                detalleServicios = "Cambio módulo display"
            ),
            OrdenDto(
                id = "102",
                equipoId = "EQ-551",
                clienteId = "CLI-02",
                fechaIngreso = "11-10-2026",
                estado = "en_diagnostico",
                diagnostico = "Revisión",
                montoTotal = 0.0,
                detalleServicios = "   "
            )
        )
        coEvery { apiService.obtenerOrdenes() } returns listaRemota

        repository.sincronizarOrdenes()

        coVerify(exactly = 1) { apiService.obtenerOrdenes() }
        coVerify(exactly = 1) {
            ordenDao.insertarOrdenes(match { entidades ->
                entidades.size == 2 &&
                        entidades[0].id == "101" &&
                        entidades[0].estado == "INGRESADO" &&
                        entidades[0].montoCotizacion == 45000.0 &&
                        entidades[0].detalleCotizacion == "Cambio módulo display" &&
                        entidades[1].id == "102" &&
                        entidades[1].estado == "EN_DIAGNOSTICO" &&
                        entidades[1].montoCotizacion == null &&
                        entidades[1].detalleCotizacion == null
            })
        }
    }

    @Test
    fun `sincronizarOrdenes maneja excepcion sin caer cuando no hay internet`() = runTest {
        coEvery { apiService.obtenerOrdenes() } throws RuntimeException("Sin conexión")

        repository.sincronizarOrdenes()

        coVerify(exactly = 0) { ordenDao.insertarOrdenes(any()) }
    }

    @Test
    fun `guardarOrdenLocal inserta la entidad en Room`() = runTest {
        val entidad = OrdenEntity(
            id = "200",
            equipoId = "EQ-200",
            clienteId = "CLI-01",
            fechaIngreso = "18-12-2026",
            estado = "INGRESADO",
            diagnostico = "Sin audio"
        )

        repository.guardarOrdenLocal(entidad)

        coVerify(exactly = 1) { ordenDao.insertarOrden(entidad) }
    }

    @Test
    fun `actualizarEstadoOrden guarda estado en mayusculas en Room`() = runTest {
        repository.actualizarEstadoOrden("101", "en_reparacion")

        coVerify(exactly = 1) { ordenDao.actualizarEstado("101", "EN_REPARACION") }
    }

    @Test
    fun `login retorna respuesta exitosa con token y usuario`() = runTest {
        val usuarioMock = mockk<UsuarioDto>(relaxed = true)
        val expectedResponse = LoginResponse(
            token = "jwt-token-2026",
            usuario = usuarioMock
        )
        coEvery { apiService.login(any()) } returns Response.success(expectedResponse)

        val result = repository.login("tecnico@mcmovil.cl", "123456")

        assertTrue(result.isSuccessful)
        assertEquals("jwt-token-2026", result.body()?.token)
        assertNotNull(result.body()?.usuario)
    }

    @Test
    fun `enviarNuevaSolicitud guarda en Room y retorna true cuando API responde ok`() = runTest {
        val dtoCreado = OrdenDto(
            id = "ABC123",
            equipoId = "EQ-900",
            clienteId = "CLI-01",
            fechaIngreso = "21-11-2026",
            estado = "ingresado",
            diagnostico = "No enciende"
        )
        coEvery { apiService.crearSolicitud(any(), any()) } returns Response.success(dtoCreado)

        val exito = repository.enviarNuevaSolicitud(
            token = "token-test",
            equipoId = "EQ-900",
            descripcionProblema = "No enciende"
        )

        assertTrue(exito)
        coVerify(exactly = 1) {
            ordenDao.insertarOrden(match { it.id == "ABC123" && it.estado == "INGRESADO" })
        }
    }

    @Test
    fun `enviarNuevaSolicitud retorna false cuando API falla`() = runTest {
        val errorResponse = mockk<Response<OrdenDto>> {
            every { isSuccessful } returns false
            every { body() } returns null
        }
        coEvery { apiService.crearSolicitud(any(), any()) } returns errorResponse

        val exito = repository.enviarNuevaSolicitud("token-test", "EQ-900", "Falla")

        assertFalse(exito)
        coVerify(exactly = 0) { ordenDao.insertarOrden(any()) }
    }

    @Test
    fun `responderCotizacionRemota usa estado devuelto por la API en Room`() = runTest {
        val dtoActualizado = OrdenDto("101", "EQ-550", "CLI-01", "10-10-2026", "en_reparacion", "OK")
        coEvery { apiService.actualizarEstadoOrden(any(), eq("101"), any()) } returns Response.success(dtoActualizado)

        val exito = repository.responderCotizacionRemota("token-test", "101", "APROBADO")

        assertTrue(exito)
        coVerify(exactly = 1) { ordenDao.actualizarEstado("101", "EN_REPARACION") }
    }

    @Test
    fun `responderCotizacionRemota usa nuevoEstado si el body de la API viene vacio`() = runTest {
        coEvery { apiService.actualizarEstadoOrden(any(), eq("101"), any()) } returns Response.success(null)

        val exito = repository.responderCotizacionRemota("token-test", "101", "aprobado")

        assertTrue(exito)
        coVerify(exactly = 1) { ordenDao.actualizarEstado("101", "APROBADO") }
    }

    @Test
    fun `enviarCotizacionTecnico actualiza orden en Room cuando API responde ok`() = runTest {
        val dtoCotizado = OrdenDto(
            id = "102",
            equipoId = "EQ-720",
            clienteId = "CLI-01",
            fechaIngreso = "14-10-2026",
            estado = "cotizado_pendiente",
            diagnostico = "Cambio batería",
            montoTotal = null,
            detalleServicios = null
        )
        coEvery { apiService.generarCotizacion(any(), eq("102"), any()) } returns Response.success(dtoCotizado)

        val exito = repository.enviarCotizacionTecnico(
            token = "token-test",
            ordenId = "102",
            diagnostico = "Cambio batería",
            montoTotal = 35000.0,
            detallesServicios = "Repuesto original"
        )

        assertTrue(exito)
        coVerify(exactly = 1) {
            ordenDao.insertarOrden(match {
                it.id == "102" &&
                        it.estado == "COTIZADO_PENDIENTE" &&
                        it.montoCotizacion == 35000.0 &&
                        it.detalleCotizacion == "Repuesto original"
            })
        }
    }

    @Test
    fun `eliminarOrden retorna true y elimina en API y Room cuando API responde ok`() = runTest {
        coEvery { apiService.eliminarOrden(any(), eq("101")) } returns Response.success(Unit)

        val exitoRemoto = repository.eliminarOrden("token-test", "101")

        assertTrue(exitoRemoto)
        coVerify(exactly = 1) { apiService.eliminarOrden("Bearer token-test", "101") }
        coVerify(exactly = 1) { ordenDao.eliminarOrden("101") }
    }

    @Test
    fun `eliminarOrden borra en Room y retorna false cuando API responde 404`() = runTest {
        val notFound = Response.error<Unit>(404, "".toResponseBody("text/plain".toMediaType()))
        coEvery { apiService.eliminarOrden(any(), eq("101")) } returns notFound

        val exitoRemoto = repository.eliminarOrden("token-test", "101")

        assertFalse(exitoRemoto)
        coVerify(exactly = 1) { ordenDao.eliminarOrden("101") }
    }

    @Test
    fun `eliminarOrden borra en Room en modo offline ante IOException`() = runTest {
        coEvery { apiService.eliminarOrden(any(), eq("101")) } throws IOException("Sin red")

        val exitoRemoto = repository.eliminarOrden("token-test", "101")

        assertFalse(exitoRemoto)
        coVerify(exactly = 1) { ordenDao.eliminarOrden("101") }
    }
}