package com.example.macmovilcare.data.remote

import com.example.macmovilcare.data.remote.dto.*
import retrofit2.Response
import retrofit2.http.Body
import retrofit2.http.DELETE
import retrofit2.http.GET
import retrofit2.http.Header
import retrofit2.http.POST
import retrofit2.http.PUT
import retrofit2.http.Path

interface ApiService {

    @GET("ordenes")
    suspend fun obtenerOrdenes(): List<OrdenDto>

    @GET("usuarios/{id}")
    suspend fun obtenerUsuario(@Path("id") id: String): UsuarioDto

    @POST("auth/login")
    suspend fun login(@Body request: LoginRequest): Response<LoginResponse>

    @POST("auth/registro")
    suspend fun registro(@Body request: RegistroRequest): Response<LoginResponse>

    @POST("auth/google")
    suspend fun loginGoogle(@Body request: GoogleLoginRequest): Response<LoginResponse>

    @POST("auth/recuperar-clave/codigo")
    suspend fun solicitarCodigoRecuperacion(@Body request: SolicitarCodigoRequest): Response<MensajeResponse>

    @POST("auth/recuperar-clave")
    suspend fun recuperarClave(@Body request: RecuperarClaveRequest): Response<MensajeResponse>

    @PUT("usuarios/{id}")
    suspend fun actualizarPerfil(
        @Header("Authorization") token: String,
        @Path("id") idUsuario: String,
        @Body request: ActualizarPerfilRequest
    ): Response<UsuarioDto>

    @POST("ordenes")
    suspend fun crearSolicitud(
        @Header("Authorization") token: String,
        @Body request: NuevaSolicitudRequest
    ): Response<OrdenDto>

    @POST("ordenes/{id}/cotizacion")
    suspend fun generarCotizacion(
        @Header("Authorization") token: String,
        @Path("id") idOrden: String,
        @Body request: NuevaCotizacionRequest
    ): Response<OrdenDto>

    @PUT("ordenes/{id}/estado")
    suspend fun actualizarEstadoOrden(
        @Header("Authorization") token: String,
        @Path("id") idOrden: String,
        @Body request: ActualizarEstadoRequest
    ): Response<OrdenDto>

    @DELETE("ordenes/{id}")
    suspend fun eliminarOrden(
        @Header("Authorization") token: String,
        @Path("id") idOrden: String
    ): Response<Unit>
}