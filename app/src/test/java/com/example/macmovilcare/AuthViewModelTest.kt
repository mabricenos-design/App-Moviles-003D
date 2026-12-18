package com.example.macmovilcare

import com.example.macmovilcare.data.local.UserPreferences
import com.example.macmovilcare.model.RolUsuario
import com.example.macmovilcare.viewmodel.AuthViewModel
import io.mockk.coVerify
import io.mockk.mockk
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.ExperimentalCoroutinesApi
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
class AuthViewModelTest {

    private val testDispatcher = StandardTestDispatcher()
    private lateinit var userPreferences: UserPreferences
    private lateinit var viewModel: AuthViewModel

    @Before
    fun setUp() {
        Dispatchers.setMain(testDispatcher)
        userPreferences = mockk(relaxed = true)
        viewModel = AuthViewModel(userPreferences = userPreferences)
    }

    @After
    fun tearDown() {
        Dispatchers.resetMain()
    }

    @Test
    fun `estado inicial tiene rol CLIENTE y campos vacios`() {
        assertEquals(RolUsuario.CLIENTE, viewModel.rolActivo.value)
        assertEquals("", viewModel.uiState.value.correo)
        assertEquals("", viewModel.uiState.value.clave)
        assertFalse(viewModel.uiState.value.cargando)
    }

    @Test
    fun `onCorreoChange y onClaveChange actualizan texto y limpian errores`() {
        viewModel.iniciarSesion {}
        assertNotNull(viewModel.uiState.value.errores.correo)
        assertNotNull(viewModel.uiState.value.errores.clave)

        viewModel.onCorreoChange("cliente@mcmovil.cl")
        viewModel.onClaveChange("123456")

        assertEquals("cliente@mcmovil.cl", viewModel.uiState.value.correo)
        assertEquals("123456", viewModel.uiState.value.clave)
        assertNull(viewModel.uiState.value.errores.correo)
        assertNull(viewModel.uiState.value.errores.clave)
    }

    @Test
    fun `iniciarSesion muestra error cuando correo no tiene arroba`() {
        viewModel.onCorreoChange("correo-invalido")
        viewModel.onClaveChange("123456")

        var llamado = false
        viewModel.iniciarSesion { llamado = true }

        assertFalse(llamado)
        assertEquals("Formato de correo inválido", viewModel.uiState.value.errores.correo)
        assertNull(viewModel.uiState.value.errores.clave)
    }

    @Test
    fun `iniciarSesion valido guarda sesion en UserPreferences y llama onSuccess`() = runTest {
        viewModel.seleccionarRolPrueba(RolUsuario.TECNICO)
        viewModel.onCorreoChange("tecnico@mcmovil.cl")
        viewModel.onClaveChange("secreto123")

        var exito = false
        viewModel.iniciarSesion { exito = true }

        advanceTimeBy(1000)
        advanceUntilIdle()

        assertTrue(exito)
        assertFalse(viewModel.uiState.value.cargando)
        coVerify(exactly = 1) {
            userPreferences.guardarSesion(usuarioId = "USER-101", rol = RolUsuario.TECNICO.name)
        }
    }
}