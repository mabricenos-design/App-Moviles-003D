
==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\androidTest\java\com\example\macmovilcare\ExampleInstrumentedTest.kt ====================

package com.example.macmovilcare

import androidx.test.platform.app.InstrumentationRegistry
import androidx.test.ext.junit.runners.AndroidJUnit4

import org.junit.Test
import org.junit.runner.RunWith

import org.junit.Assert.*

/**
 * Instrumented test, which will execute on an Android device.
 *
 * See [testing documentation](http://d.android.com/tools/testing).
 */
@RunWith(AndroidJUnit4::class)
class ExampleInstrumentedTest {
    @Test
    fun useAppContext() {
        // Context of the app under test.
        val appContext = InstrumentationRegistry.getInstrumentation().targetContext
        assertEquals("com.example.macmovilcare", appContext.packageName)
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\AndroidManifest.xml ====================

<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:tools="http://schemas.android.com/tools">

    <!-- Permisos para Cámara y Galería -->
    <uses-permission android:name="android.permission.CAMERA" />
    <uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32" />
    <uses-permission android:name="android.permission.READ_MEDIA_IMAGES" />
    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />
    <uses-permission android:name="android.permission.INTERNET" />
    <uses-permission android:name="android.permission.ACCESS_NETWORK_STATE" />

    <!-- Indica que la cámara es necesaria pero no bloquea dispositivos sin ella -->
    <uses-feature android:name="android.hardware.camera" android:required="false" />

    <application
        android:allowBackup="true"
        android:dataExtractionRules="@xml/data_extraction_rules"
        android:fullBackupContent="@xml/backup_rules"
        android:icon="@mipmap/ic_launcher"
        android:label="MACmovilCare"
        android:roundIcon="@mipmap/ic_launcher_round"
        android:supportsRtl="true"
        android:usesCleartextTraffic="true"
        android:theme="@android:style/Theme.Material.Light.NoActionBar">

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:label="MACmovilCare"
            android:theme="@android:style/Theme.Material.Light.NoActionBar"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />

                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>

</manifest>

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\MainActivity.kt ====================

package com.example.macmovilcare

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import com.example.macmovilcare.navigation.AppNavigation
import com.example.macmovilcare.ui.theme.MCmovilCareTheme

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            MCmovilCareTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = MaterialTheme.colorScheme.background
                ) {
                    val configuration = LocalConfiguration.current
                    val esPantallaAncha = configuration.screenWidthDp >= 600

                    AppNavigation(esPantallaAncha = esPantallaAncha)
                }
            }
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\auth\GoogleAuthHelper.kt ====================

package com.example.macmovilcare.data.auth

import android.app.Activity
import android.content.Context
import android.content.ContextWrapper
import androidx.credentials.ClearCredentialStateRequest
import androidx.credentials.CredentialManager
import androidx.credentials.CustomCredential
import androidx.credentials.GetCredentialRequest
import androidx.credentials.exceptions.GetCredentialCancellationException
import androidx.credentials.exceptions.GetCredentialException
import androidx.credentials.exceptions.NoCredentialException
import com.google.android.libraries.identity.googleid.GetSignInWithGoogleOption
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential
import com.google.android.libraries.identity.googleid.GoogleIdTokenParsingException

sealed class GoogleAuthResult {
    data class Exito(
        val correo: String,
        val nombre: String,
        val idToken: String
    ) : GoogleAuthResult()

    data object Cancelado : GoogleAuthResult()

    data class Error(val mensaje: String) : GoogleAuthResult()
}

object GoogleAuthHelper {

    // REEMPLAZA este valor por el ID de cliente OAuth 2.0 de tipo "Aplicación web"
    // generado en Google Cloud Console.
    const val WEB_CLIENT_ID = "702868580244-ijh411p7krlgd36m3q61tue1hdhifdb1.apps.googleusercontent.com"

    suspend fun iniciarSesion(context: Context): GoogleAuthResult {
        if (WEB_CLIENT_ID.isBlank() || WEB_CLIENT_ID.startsWith("REEMPLAZA_CON_TU")) {
            return GoogleAuthResult.Error(
                "Falta configurar el WEB_CLIENT_ID de Google en GoogleAuthHelper.kt."
            )
        }

        val activity = context.findActivity()
            ?: return GoogleAuthResult.Error(
                "No se pudo obtener la pantalla activa para abrir el selector de Google."
            )

        return try {
            val googleOption = GetSignInWithGoogleOption.Builder(WEB_CLIENT_ID)
                .build()

            val request = GetCredentialRequest.Builder()
                .addCredentialOption(googleOption)
                .build()

            val credentialManager = CredentialManager.create(activity)
            val result = credentialManager.getCredential(
                context = activity,
                request = request
            )

            val credential = result.credential
            if (credential is CustomCredential &&
                credential.type == GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL
            ) {
                val googleCredential = GoogleIdTokenCredential.createFrom(credential.data)
                val correo = googleCredential.id
                val nombre = googleCredential.displayName
                    ?.takeIf { it.isNotBlank() }
                    ?: correo.substringBefore("@").replaceFirstChar { it.uppercase() }

                GoogleAuthResult.Exito(
                    correo = correo,
                    nombre = nombre,
                    idToken = googleCredential.idToken
                )
            } else {
                GoogleAuthResult.Error("La credencial seleccionada no corresponde a una cuenta de Google.")
            }
        } catch (_: GetCredentialCancellationException) {
            GoogleAuthResult.Cancelado
        } catch (_: NoCredentialException) {
            GoogleAuthResult.Error(
                "No se encontraron cuentas de Google disponibles en este dispositivo o emulador."
            )
        } catch (_: GoogleIdTokenParsingException) {
            GoogleAuthResult.Error("No se pudieron leer los datos de la cuenta de Google.")
        } catch (e: GetCredentialException) {
            GoogleAuthResult.Error(
                "Error al iniciar con Google: ${e.errorMessage ?: e.message ?: "verifica Web Client ID y SHA-1"}"
            )
        } catch (e: Exception) {
            GoogleAuthResult.Error(
                "Error inesperado con Google: ${e.localizedMessage ?: "intenta nuevamente"}"
            )
        }
    }

    suspend fun cerrarSesion(context: Context) {
        try {
            val credentialManager = CredentialManager.create(context)
            credentialManager.clearCredentialState(ClearCredentialStateRequest())
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }

    private fun Context.findActivity(): Activity? {
        var ctx: Context = this
        while (ctx is ContextWrapper) {
            if (ctx is Activity) return ctx
            ctx = ctx.baseContext
        }
        return null
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\local\AppDatabase.kt ====================

package com.example.macmovilcare.data.local

import android.content.Context
import androidx.room.Database
import androidx.room.Room
import androidx.room.RoomDatabase
import com.example.macmovilcare.data.local.dao.OrdenesDao
import com.example.macmovilcare.data.local.entity.OrdenEntity

@Database(entities = [OrdenEntity::class], version = 2, exportSchema = false)
abstract class AppDatabase : RoomDatabase() {

    abstract fun ordenDao(): OrdenesDao

    companion object {
        @Volatile
        private var INSTANCE: AppDatabase? = null

        fun getDatabase(context: Context): AppDatabase {
            return INSTANCE ?: synchronized(this) {
                val instance = Room.databaseBuilder(
                    context.applicationContext,
                    AppDatabase::class.java,
                    "macmovil_care.db"
                )
                    .fallbackToDestructiveMigration()
                    .build()
                INSTANCE = instance
                instance
            }
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\local\UserPreferences.kt ====================

package com.example.macmovilcare.data.local

import android.content.Context
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import com.example.macmovilcare.model.Usuario
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map

private val Context.dataStore by preferencesDataStore(name = "user_settings")

data class CuentaLocal(
    val id: String,
    val nombre: String,
    val correo: String,
    val rol: String,
    val telefono: String? = null,
    val empresa: String? = null,
    val claveHash: String,
    val salt: String,
    val esGoogle: Boolean = false
)

class UserPreferences(private val context: Context) {

    private val gson = Gson()

    companion object {
        val KEY_USUARIO_ID = stringPreferencesKey("usuario_id")
        val KEY_ROL = stringPreferencesKey("usuario_rol")
        val KEY_NOMBRE = stringPreferencesKey("usuario_nombre")
        val KEY_CORREO = stringPreferencesKey("usuario_correo")
        val KEY_TELEFONO = stringPreferencesKey("usuario_telefono")
        val KEY_EMPRESA = stringPreferencesKey("usuario_empresa")
        val KEY_CUENTAS_JSON = stringPreferencesKey("cuentas_locales_json")
    }

    val usuarioRol: Flow<String?> = context.dataStore.data.map { preferences ->
        preferences[KEY_ROL]
    }

    val cuentasLocalesJson: Flow<String?> = context.dataStore.data.map { preferences ->
        preferences[KEY_CUENTAS_JSON]
    }

    suspend fun guardarSesion(usuarioId: String, rol: String) {
        context.dataStore.edit { preferences ->
            preferences[KEY_USUARIO_ID] = usuarioId
            preferences[KEY_ROL] = rol
        }
    }

    suspend fun guardarSesionCompleta(usuario: Usuario) {
        context.dataStore.edit { preferences ->
            preferences[KEY_USUARIO_ID] = usuario.id
            preferences[KEY_ROL] = usuario.rol.name
            preferences[KEY_NOMBRE] = usuario.nombre
            preferences[KEY_CORREO] = usuario.correo
            if (usuario.telefono.isNullOrBlank()) {
                preferences.remove(KEY_TELEFONO)
            } else {
                preferences[KEY_TELEFONO] = usuario.telefono
            }
            if (usuario.empresa.isNullOrBlank()) {
                preferences.remove(KEY_EMPRESA)
            } else {
                preferences[KEY_EMPRESA] = usuario.empresa
            }
        }
    }

    suspend fun guardarCuentas(cuentas: List<CuentaLocal>) {
        val json = gson.toJson(cuentas)
        context.dataStore.edit { preferences ->
            preferences[KEY_CUENTAS_JSON] = json
        }
    }

    suspend fun obtenerCuentas(): List<CuentaLocal> {
        val json = context.dataStore.data.first()[KEY_CUENTAS_JSON].orEmpty()
        if (json.isBlank()) return emptyList()
        return runCatching {
            val tipo = object : TypeToken<List<CuentaLocal>>() {}.type
            gson.fromJson<List<CuentaLocal>>(json, tipo) ?: emptyList()
        }.getOrDefault(emptyList())
    }

    suspend fun cerrarSesion() {
        context.dataStore.edit { preferences ->
            preferences.remove(KEY_USUARIO_ID)
            preferences.remove(KEY_ROL)
            preferences.remove(KEY_NOMBRE)
            preferences.remove(KEY_CORREO)
            preferences.remove(KEY_TELEFONO)
            preferences.remove(KEY_EMPRESA)
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\local\dao\OrdenesDao.kt ====================

package com.example.macmovilcare.data.local.dao

import androidx.room.Dao
import androidx.room.Insert
import androidx.room.OnConflictStrategy
import androidx.room.Query
import com.example.macmovilcare.data.local.entity.OrdenEntity
import kotlinx.coroutines.flow.Flow

@Dao
interface OrdenesDao {

    @Query("SELECT * FROM ordenes_trabajo")
    fun obtenerTodasLasOrdenes(): Flow<List<OrdenEntity>>

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertarOrdenes(ordenes: List<OrdenEntity>)

    @Insert(onConflict = OnConflictStrategy.REPLACE)
    suspend fun insertarOrden(orden: OrdenEntity)

    @Query("UPDATE ordenes_trabajo SET estado = :nuevoEstado WHERE id = :ordenId")
    suspend fun actualizarEstado(ordenId: String, nuevoEstado: String)

    @Query("UPDATE ordenes_trabajo SET estado = :nuevoEstado, diagnostico = :diagnostico, montoCotizacion = :monto, detalleCotizacion = :detalle WHERE id = :ordenId")
    suspend fun responderTecnicoConCotizacion(
        ordenId: String,
        nuevoEstado: String,
        diagnostico: String,
        monto: Double,
        detalle: String
    )

    // NUEVO: Eliminar una orden por ID
    @Query("DELETE FROM ordenes_trabajo WHERE id = :ordenId")
    suspend fun eliminarOrden(ordenId: String)
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\local\entity\OrdenEntity.kt ====================

package com.example.macmovilcare.data.local.entity

import androidx.room.Entity
import androidx.room.PrimaryKey

@Entity(tableName = "ordenes_trabajo")
data class OrdenEntity(
    @PrimaryKey val id: String,
    val equipoId: String,
    val clienteId: String,
    val fechaIngreso: String,
    val estado: String,
    val diagnostico: String?,
    val montoCotizacion: Double? = null,
    val detalleCotizacion: String? = null
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\remote\ApiService.kt ====================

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

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\remote\IndicadoresApiService.kt ====================

package com.example.macmovilcare.data.remote

import retrofit2.http.GET

interface IndicadoresApiService {
    @GET("api")
    suspend fun obtenerIndicadores(): IndicadoresResponse
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\remote\IndicadoresDto.kt ====================

package com.example.macmovilcare.data.remote

data class IndicadoresResponse(
    val dolar: IndicadorDetalle,
    val uf: IndicadorDetalle
)

data class IndicadorDetalle(
    val codigo: String,
    val nombre: String,
    val valor: Double
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\remote\RetiroQrApiService.kt ====================

package com.example.macmovilcare.data.remote

import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONObject
import java.net.URLEncoder
import java.nio.charset.StandardCharsets
import java.security.MessageDigest
import java.util.concurrent.TimeUnit

object RetiroQrApiService {

    private const val QR_IMAGE_API = "https://quickchart.io/qr"
    private const val CLOUD_CHANNEL_BASE = "https://ntfy.sh/mcmovilcare_sync_orden_"
    private const val TOKEN_PREFIX = "MCMOVIL2026-"
    private val ORDEN_ID_REGEX = Regex("^[A-Za-z0-9_-]+$")

    private val client = OkHttpClient.Builder()
        .connectTimeout(10, TimeUnit.SECONDS)
        .readTimeout(10, TimeUnit.SECONDS)
        .writeTimeout(10, TimeUnit.SECONDS)
        .build()

    data class TicketRetiroRemoto(
        val ordenId: String,
        val tokenRetiro: String,
        val aprobadoPorCliente: Boolean,
        val retiradoConfirmado: Boolean
    )

    fun generarTokenParaOrden(ordenId: String): String {
        val digest = MessageDigest.getInstance("SHA-256")
            .digest("$TOKEN_PREFIX${ordenId.trim()}".toByteArray(StandardCharsets.UTF_8))
        return digest.take(4).joinToString("") { "%02X".format(it) }
    }

    fun construirUrlImagenQr(
        ordenId: String,
        tokenRetiro: String = generarTokenParaOrden(ordenId)
    ): String {
        val payload = "MCMOVIL|$ordenId|$tokenRetiro"
        val encoded = URLEncoder.encode(payload, StandardCharsets.UTF_8.name())
        return "$QR_IMAGE_API?text=$encoded&size=350&margin=2&dark=0f2624&light=ffffff"
    }

    private fun esOrdenIdValido(ordenId: String): Boolean =
        ORDEN_ID_REGEX.matches(ordenId)

    fun registrarAprobacionYGenerarTicket(ordenId: String): TicketRetiroRemoto {
        val idLimpio = ordenId.trim()
        val tokenUnico = generarTokenParaOrden(idLimpio)

        if (esOrdenIdValido(idLimpio)) {
            try {
                val json = JSONObject().apply {
                    put("ordenId", idLimpio)
                    put("tokenRetiro", tokenUnico)
                    put("aprobadoPorCliente", true)
                    put("retiradoConfirmado", false)
                }

                val body = json.toString().toRequestBody("text/plain; charset=utf-8".toMediaType())
                val request = Request.Builder()
                    .url("$CLOUD_CHANNEL_BASE$idLimpio")
                    .post(body)
                    .build()

                client.newCall(request).execute().use { response ->
                    if (!response.isSuccessful) {
                        System.err.println("Error publicando QR en ntfy: HTTP ${response.code}")
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }

        return TicketRetiroRemoto(
            ordenId = idLimpio,
            tokenRetiro = tokenUnico,
            aprobadoPorCliente = true,
            retiradoConfirmado = false
        )
    }

    fun consultarTicketRemoto(ordenId: String): TicketRetiroRemoto? {
        val idLimpio = ordenId.trim()
        if (!esOrdenIdValido(idLimpio)) return null

        return try {
            val request = Request.Builder()
                .url("$CLOUD_CHANNEL_BASE$idLimpio/json?poll=1&since=all")
                .get()
                .build()

            client.newCall(request).execute().use { response ->
                if (!response.isSuccessful) return null
                val lineas = response.body?.string()?.trim()?.lines() ?: return null
                var ultimoTicket: TicketRetiroRemoto? = null

                for (linea in lineas) {
                    if (linea.isBlank()) continue
                    runCatching {
                        val envelope = JSONObject(linea)
                        val mensaje = envelope.optString("message", "")
                        if (mensaje.startsWith("{")) {
                            val data = JSONObject(mensaje)
                            ultimoTicket = TicketRetiroRemoto(
                                ordenId = data.optString("ordenId", idLimpio),
                                tokenRetiro = data.optString("tokenRetiro", generarTokenParaOrden(idLimpio)),
                                aprobadoPorCliente = data.optBoolean("aprobadoPorCliente", true),
                                retiradoConfirmado = data.optBoolean("retiradoConfirmado", false)
                            )
                        }
                    }
                }
                ultimoTicket
            }
        } catch (e: Exception) {
            e.printStackTrace()
            null
        }
    }

    fun validarYConfirmarRetiroPorQr(qrLeido: String): Result<String> {
        return try {
            val partes = qrLeido.trim().split("|")
            if (partes.size != 3 || partes[0] != "MCMOVIL") {
                return Result.failure(Exception("Código QR no pertenece a MCmovil Care."))
            }

            val ordenId = partes[1].trim()
            val tokenEscaneado = partes[2].trim().uppercase()

            if (!esOrdenIdValido(ordenId) || tokenEscaneado.isBlank()) {
                return Result.failure(Exception("Formato de orden o token inválido en el QR."))
            }

            val tokenEsperado = generarTokenParaOrden(ordenId)
            if (tokenEscaneado != tokenEsperado) {
                return Result.failure(Exception("Token de seguridad inválido para la Orden #$ordenId."))
            }

            val ticketNube = consultarTicketRemoto(ordenId)
            if (ticketNube != null) {
                if (ticketNube.tokenRetiro.uppercase() != tokenEscaneado) {
                    return Result.failure(Exception("El token no coincide con el registro remoto de la Orden #$ordenId."))
                }
                if (ticketNube.retiradoConfirmado) {
                    return Result.failure(Exception("Este QR ya fue utilizado para retirar la Orden #$ordenId."))
                }
            }

            val jsonConfirmado = JSONObject().apply {
                put("ordenId", ordenId)
                put("tokenRetiro", tokenEscaneado)
                put("aprobadoPorCliente", true)
                put("retiradoConfirmado", true)
            }

            val body = jsonConfirmado.toString().toRequestBody("text/plain; charset=utf-8".toMediaType())
            val request = Request.Builder()
                .url("$CLOUD_CHANNEL_BASE$ordenId")
                .post(body)
                .build()

            client.newCall(request).execute().use { response ->
                if (!response.isSuccessful) {
                    return Result.failure(
                        Exception("No se pudo confirmar el retiro en la nube (HTTP ${response.code}).")
                    )
                }
            }

            Result.success(ordenId)
        } catch (e: Exception) {
            Result.failure(Exception("Error al validar QR: ${e.message}"))
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\remote\RetrofitClient.kt ====================

package com.example.macmovilcare.data.remote

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory


object RetrofitClient {

    // Si usas un servidor local en tu PC con el emulador de Android, usa "http://10.0.2.2:8080/api/"
    // Si usas Mocky o una API en la nube, reemplaza esta URL por la tuya (debe terminar en '/')
    //"https://6af76dc8e844c7ff741c72ee.mockapi.io/api/"
    private const val BASE_URL = "http://10.0.2.2:8080/api/"

    val apiService: ApiService by lazy {
        Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(ApiService::class.java)
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\remote\RetrofitIndicadoresClient.kt ====================

package com.example.macmovilcare.data.remote

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

object RetrofitIndicadoresClient {

    private const val BASE_URL = "https://mindicador.cl/"

    val apiService: IndicadoresApiService by lazy {
        Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
            .create(IndicadoresApiService::class.java)
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\remote\dto\OrdenDto.kt ====================

package com.example.macmovilcare.data.remote.dto

data class OrdenDto(
    val id: String,
    val equipoId: String,
    val clienteId: String,
    val fechaIngreso: String,
    val estado: String,
    val diagnostico: String?,
    val montoTotal: Double? = null,
    val detalleServicios: String? = null
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\remote\dto\PeticionesDto.kt ====================

package com.example.macmovilcare.data.remote.dto

data class LoginRequest(
    val correo: String,
    val clave: String
)

data class RegistroRequest(
    val nombre: String,
    val correo: String,
    val clave: String,
    val rol: String = "CLIENTE",
    val telefono: String? = null,
    val empresa: String? = null
)

data class SolicitarCodigoRequest(
    val correo: String
)

data class RecuperarClaveRequest(
    val correo: String,
    val codigo: String,
    val nuevaClave: String
)

data class ActualizarPerfilRequest(
    val nombre: String,
    val correo: String,
    val telefono: String? = null,
    val empresa: String? = null,
    val claveActual: String? = null,
    val nuevaClave: String? = null
)

data class NuevaSolicitudRequest(
    val equipoId: String,
    val clienteId: String = "CLI-01",
    val fechaIngreso: String,
    val estado: String = "INGRESADO",
    val diagnostico: String
)

data class NuevaCotizacionRequest(
    val diagnostico: String,
    val montoTotal: Double,
    val detallesServicios: String
)

data class ActualizarEstadoRequest(
    val nuevoEstado: String
)

data class LoginResponse(
    val token: String,
    val usuario: UsuarioDto
)

data class MensajeResponse(
    val mensaje: String,
    val codigoSimulado: String? = null
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\remote\dto\UsuarioDto.kt ====================

package com.example.macmovilcare.data.remote.dto

data class UsuarioDto(
    val id: String,
    val nombre: String,
    val correo: String,
    val rol: String,
    val telefono: String? = null,
    val empresa: String? = null
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\data\repository\MCmovilRepository.kt ====================

package com.example.macmovilcare.data.repository

import com.example.macmovilcare.data.local.dao.OrdenesDao
import com.example.macmovilcare.data.local.entity.OrdenEntity
import com.example.macmovilcare.data.remote.ApiService
import com.example.macmovilcare.data.remote.dto.*
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.flow.Flow
import retrofit2.Response
import java.io.IOException

class MCmovilRepository(
    private val ordenDao: OrdenesDao,
    private val apiService: ApiService
) {

    val todasLasOrdenes: Flow<List<OrdenEntity>> = ordenDao.obtenerTodasLasOrdenes()

    suspend fun sincronizarOrdenes() {
        try {
            val ordenesRemotas = apiService.obtenerOrdenes()
            val entidades = ordenesRemotas.map { dto ->
                OrdenEntity(
                    id = dto.id,
                    equipoId = dto.equipoId,
                    clienteId = dto.clienteId,
                    fechaIngreso = dto.fechaIngreso,
                    estado = dto.estado.uppercase(),
                    diagnostico = dto.diagnostico,
                    montoCotizacion = dto.montoTotal?.takeIf { it > 0.0 },
                    detalleCotizacion = dto.detalleServicios?.takeIf { it.isNotBlank() }
                )
            }
            ordenDao.insertarOrdenes(entidades)
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }

    suspend fun guardarOrdenLocal(orden: OrdenEntity) {
        ordenDao.insertarOrden(orden)
    }

    suspend fun actualizarEstadoOrden(ordenId: String, nuevoEstado: String) {
        ordenDao.actualizarEstado(ordenId, nuevoEstado.uppercase())
    }

    suspend fun eliminarOrden(token: String, ordenId: String): Boolean {
        var eliminarLocal = false
        var exitoRemoto = false
        try {
            val response = apiService.eliminarOrden("Bearer $token", ordenId)
            exitoRemoto = response.isSuccessful
            eliminarLocal = response.isSuccessful || response.code() == 404
        } catch (e: CancellationException) {
            throw e
        } catch (e: IOException) {
            // Sin conexión: permite borrado local en modo offline
            eliminarLocal = true
        } catch (e: Exception) {
            e.printStackTrace()
            eliminarLocal = false
        }
        if (eliminarLocal) {
            ordenDao.eliminarOrden(ordenId)
        }
        return exitoRemoto
    }

    suspend fun login(correo: String, clave: String): Response<LoginResponse> {
        return apiService.login(LoginRequest(correo = correo, clave = clave))
    }

    suspend fun enviarNuevaSolicitud(
        token: String,
        equipoId: String,
        descripcionProblema: String,
        clienteId: String = "CLI-01"
    ): Boolean {
        return try {
            val fechaActual = java.text.SimpleDateFormat("dd-MM-yyyy", java.util.Locale.getDefault())
                .format(java.util.Date())

            val request = NuevaSolicitudRequest(
                equipoId = equipoId.trim(),
                clienteId = clienteId,
                fechaIngreso = fechaActual,
                estado = "INGRESADO",
                diagnostico = descripcionProblema.trim()
            )
            val response = apiService.crearSolicitud("Bearer $token", request)

            if (response.isSuccessful && response.body() != null) {
                val dto = response.body()!!
                ordenDao.insertarOrden(
                    OrdenEntity(
                        id = dto.id,
                        equipoId = dto.equipoId,
                        clienteId = dto.clienteId,
                        fechaIngreso = dto.fechaIngreso,
                        estado = dto.estado.uppercase(),
                        diagnostico = dto.diagnostico,
                        montoCotizacion = dto.montoTotal?.takeIf { it > 0.0 },
                        detalleCotizacion = dto.detalleServicios?.takeIf { it.isNotBlank() }
                    )
                )
                true
            } else {
                false
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }

    suspend fun responderCotizacionRemota(
        token: String,
        ordenId: String,
        nuevoEstado: String
    ): Boolean {
        return try {
            val request = ActualizarEstadoRequest(nuevoEstado = nuevoEstado.uppercase())
            val response = apiService.actualizarEstadoOrden("Bearer $token", ordenId, request)

            if (response.isSuccessful) {
                val estadoConfirmado = response.body()?.estado
                    ?.uppercase()
                    ?.takeIf { it.isNotBlank() }
                    ?: nuevoEstado.uppercase()
                ordenDao.actualizarEstado(ordenId, estadoConfirmado)
                true
            } else {
                false
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }

    suspend fun enviarCotizacionTecnico(
        token: String,
        ordenId: String,
        diagnostico: String,
        montoTotal: Double,
        detallesServicios: String
    ): Boolean {
        return try {
            val request = NuevaCotizacionRequest(
                diagnostico = diagnostico.trim(),
                montoTotal = montoTotal,
                detallesServicios = detallesServicios.trim()
            )
            val response = apiService.generarCotizacion("Bearer $token", ordenId, request)

            if (response.isSuccessful && response.body() != null) {
                val dto = response.body()!!
                ordenDao.insertarOrden(
                    OrdenEntity(
                        id = dto.id,
                        equipoId = dto.equipoId,
                        clienteId = dto.clienteId,
                        fechaIngreso = dto.fechaIngreso,
                        estado = dto.estado.uppercase(),
                        diagnostico = dto.diagnostico,
                        montoCotizacion = dto.montoTotal?.takeIf { it > 0.0 } ?: montoTotal,
                        detalleCotizacion = dto.detalleServicios?.takeIf { it.isNotBlank() } ?: detallesServicios.trim()
                    )
                )
                true
            } else {
                false
            }
        } catch (e: CancellationException) {
            throw e
        } catch (e: Exception) {
            e.printStackTrace()
            false
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\model\ConfiguracionApp.kt ====================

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

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\model\Cotizacion.kt ====================

package com.example.macmovilcare.model

data class Cotizacion(
    val id: String,
    val montoTotal: Double,
    val detalleServicios: String,
    val requiereAutorizacion: Boolean = true,
    val estadoAutorizacion: String = "PENDIENTE"
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\model\Equipo.kt ====================

package com.example.macmovilcare.model

data class Equipo(
    val id: String,
    val clienteId: String,
    val marca: String,
    val modelo: String,
    val numeroSerie: String,
    val accesorios: String = "Ninguno"
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\model\Evidencia.kt ====================

package com.example.macmovilcare.model

data class Evidencia(
    val id: String,
    val ordenId: String,
    val urlImagenOPathLocal: String,
    val descripcion: String,
    val fechaRegistro: String
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\model\FormularioErrores.kt ====================

package com.example.macmovilcare.model

data class SolicitudUiState(
    val equipoId: String = "",
    val descripcionProblema: String = "",
    val cargando: Boolean = false,
    val mensajeExito: String? = null,
    val errores: SolicitudErrores = SolicitudErrores()
)

data class SolicitudErrores(
    val equipoId: String? = null,
    val descripcionProblema: String? = null
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\model\FormularioUiState.kt ====================

package com.example.macmovilcare.model

data class LoginUiState(
    val correo: String = "",
    val clave: String = "",
    val cargando: Boolean = false,
    val cargandoGoogle: Boolean = false,
    val errorGoogle: String? = null,
    val errores: LoginErrores = LoginErrores()
)

data class LoginErrores(
    val correo: String? = null,
    val clave: String? = null
)

data class RegistroUiState(
    val nombre: String = "",
    val correo: String = "",
    val telefono: String = "",
    val empresa: String = "",
    val rol: RolUsuario = RolUsuario.CLIENTE,
    val clave: String = "",
    val confirmarClave: String = "",
    val cargando: Boolean = false,
    val errores: RegistroErrores = RegistroErrores()
)

data class RegistroErrores(
    val nombre: String? = null,
    val correo: String? = null,
    val telefono: String? = null,
    val clave: String? = null,
    val confirmarClave: String? = null
)

data class RecuperacionUiState(
    val correo: String = "",
    val codigoIngresado: String = "",
    val codigoGenerado: String? = null,
    val nuevaClave: String = "",
    val confirmarNuevaClave: String = "",
    val paso: Int = 1,
    val completado: Boolean = false,
    val mensajeInfo: String? = null,
    val mensajeExito: String? = null,
    val errores: RecuperacionErrores = RecuperacionErrores()
)

data class RecuperacionErrores(
    val correo: String? = null,
    val codigo: String? = null,
    val nuevaClave: String? = null,
    val confirmarNuevaClave: String? = null
)

data class PerfilUiState(
    val nombre: String = "",
    val correo: String = "",
    val telefono: String = "",
    val empresa: String = "",
    val claveActual: String = "",
    val nuevaClave: String = "",
    val confirmarNuevaClave: String = "",
    val esSesionGoogle: Boolean = false,
    val mensajeExito: String? = null,
    val errores: PerfilErrores = PerfilErrores()
)

data class PerfilErrores(
    val nombre: String? = null,
    val correo: String? = null,
    val telefono: String? = null,
    val claveActual: String? = null,
    val nuevaClave: String? = null,
    val confirmarNuevaClave: String? = null
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\model\Garantia.kt ====================

package com.example.macmovilcare.model

data class Garantia(
    val id: String,
    val fechaInicio: String,
    val fechaVencimiento: String,
    val coberturaDetalle: String,
    val estaActiva: Boolean = true
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\model\Mantencion.kt ====================

package com.example.macmovilcare.model

data class Mantencion(
    val id: String,
    val equipoId: String,
    val fechaSugerida: String,
    val tipoMantencion: String, // ej: "Limpieza interna y cambio de pasta térmica"
    val realizada: Boolean = false
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\model\OrdenTrabajo.kt ====================

package com.example.macmovilcare.model

enum class EstadoOrden {
    INGRESADO,
    EN_DIAGNOSTICO,
    COTIZADO_PENDIENTE,
    APROBADO,
    RECHAZADO,
    EN_REPARACION,
    LISTO_PARA_ENTREGA,
    ENTREGADO
}

data class OrdenTrabajo(
    val id: String,
    val equipoId: String,
    val clienteId: String,
    val fechaIngreso: String,
    val estado: EstadoOrden,
    val diagnostico: String? = null,
    val cotizacion: Cotizacion? = null,
    val evidencias: List<Evidencia> = emptyList(),
    val garantia: Garantia? = null,
    val proximaMantencion: Mantencion? = null
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\model\Usuario.kt ====================

package com.example.macmovilcare.model

enum class RolUsuario {
    CLIENTE,
    RECEPCIONISTA,
    TECNICO,
    ADMINISTRADOR
}

data class Usuario(
    val id: String,
    val nombre: String,
    val correo: String,
    val rol: RolUsuario,
    val empresa: String? = null,
    val telefono: String? = null
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\navigation\AppNavigation.kt ====================

package com.example.macmovilcare.navigation

import androidx.compose.runtime.*
import androidx.compose.ui.platform.LocalContext
import androidx.lifecycle.viewmodel.compose.viewModel
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.example.macmovilcare.data.auth.GoogleAuthHelper
import com.example.macmovilcare.data.auth.GoogleAuthResult
import com.example.macmovilcare.ui.components.EditarPerfilDialog
import com.example.macmovilcare.ui.screens.CrearSolicitudScreen
import com.example.macmovilcare.ui.screens.DetalleOrdenScreen
import com.example.macmovilcare.ui.screens.HomeScreen
import com.example.macmovilcare.ui.screens.LoginScreen
import com.example.macmovilcare.ui.screens.RecuperarClaveScreen
import com.example.macmovilcare.ui.screens.RegistroScreen
import com.example.macmovilcare.ui.theme.MCmovilCareTheme
import com.example.macmovilcare.viewmodel.AuthViewModel
import com.example.macmovilcare.viewmodel.ConfiguracionViewModel
import com.example.macmovilcare.viewmodel.OrdenesViewModel
import com.example.macmovilcare.viewmodel.SolicitudViewModel
import kotlinx.coroutines.launch

@Composable
fun AppNavigation(
    esPantallaAncha: Boolean = false,
    authViewModel: AuthViewModel = viewModel(),
    ordenesViewModel: OrdenesViewModel = viewModel(),
    solicitudViewModel: SolicitudViewModel = viewModel(),
    configViewModel: ConfiguracionViewModel = viewModel()
) {
    val navController = rememberNavController()
    val context = LocalContext.current
    val scope = rememberCoroutineScope()

    LaunchedEffect(Unit) {
        authViewModel.inicializarPreferencias(context)
    }

    val configActual by configViewModel.config.collectAsState()

    val loginState by authViewModel.uiState.collectAsState()
    val registroState by authViewModel.registroState.collectAsState()
    val recuperacionState by authViewModel.recuperacionState.collectAsState()
    val perfilState by authViewModel.perfilState.collectAsState()
    val rolActivo by authViewModel.rolActivo.collectAsState()
    val usuarioActual by authViewModel.usuarioActual.collectAsState()
    val esSesionGoogle by authViewModel.esSesionGoogle.collectAsState()

    val ordenes by ordenesViewModel.ordenes.collectAsState()
    val mensajeNotificacion by ordenesViewModel.notificacionTecnico.collectAsState()
    val valorDolar by ordenesViewModel.valorDolar.collectAsState()
    val urlsQrPorOrden by ordenesViewModel.urlsQrPorOrden.collectAsState()
    val resultadoEscaneoQr by ordenesViewModel.resultadoEscaneoQr.collectAsState()

    val solicitudState by solicitudViewModel.uiState.collectAsState()

    var nombreUsuarioActual by remember { mutableStateOf("Usuario") }
    var mostrarEditarPerfil by remember { mutableStateOf(false) }

    LaunchedEffect(usuarioActual?.nombre) {
        usuarioActual?.nombre?.let { nombreUsuarioActual = it }
    }

    MCmovilCareTheme(config = configActual) {
        NavHost(
            navController = navController,
            startDestination = "login"
        ) {
            composable("login") {
                LoginScreen(
                    state = loginState,
                    onCorreoChange = { authViewModel.onCorreoChange(it) },
                    onClaveChange = { authViewModel.onClaveChange(it) },
                    onValidarLogin = {
                        authViewModel.validarYEntrar { _, nombreExtraido ->
                            nombreUsuarioActual = nombreExtraido
                            navController.navigate("home") {
                                popUpTo("login") { inclusive = true }
                            }
                        }
                    },
                    onLoginGoogleClick = {
                        authViewModel.setCargandoGoogle(true)
                        scope.launch {
                            when (val resultado = GoogleAuthHelper.iniciarSesion(context)) {
                                is GoogleAuthResult.Exito -> {
                                    authViewModel.completarLoginGoogle(
                                        correo = resultado.correo,
                                        nombre = resultado.nombre,
                                        idToken = resultado.idToken
                                    ) { _, nombreExtraido ->
                                        nombreUsuarioActual = nombreExtraido
                                        navController.navigate("home") {
                                            popUpTo("login") { inclusive = true }
                                        }
                                    }
                                }
                                is GoogleAuthResult.Cancelado -> {
                                    authViewModel.setCargandoGoogle(false)
                                }
                                is GoogleAuthResult.Error -> {
                                    authViewModel.setErrorGoogle(resultado.mensaje)
                                }
                            }
                        }
                    },
                    onIrARegistro = {
                        authViewModel.limpiarRegistro()
                        navController.navigate("registro")
                    },
                    onIrARecuperarClave = {
                        authViewModel.limpiarRecuperacion()
                        navController.navigate("recuperar_clave")
                    }
                )
            }

            composable("registro") {
                RegistroScreen(
                    state = registroState,
                    onNombreChange = { authViewModel.onRegistroNombreChange(it) },
                    onCorreoChange = { authViewModel.onRegistroCorreoChange(it) },
                    onTelefonoChange = { authViewModel.onRegistroTelefonoChange(it) },
                    onEmpresaChange = { authViewModel.onRegistroEmpresaChange(it) },
                    onRolChange = { authViewModel.onRegistroRolChange(it) },
                    onClaveChange = { authViewModel.onRegistroClaveChange(it) },
                    onConfirmarClaveChange = { authViewModel.onRegistroConfirmarClaveChange(it) },
                    onRegistrar = {
                        authViewModel.registrarUsuario { _, nombreCreado ->
                            nombreUsuarioActual = nombreCreado
                            navController.navigate("home") {
                                popUpTo("login") { inclusive = true }
                            }
                        }
                    },
                    onVolver = { navController.popBackStack() }
                )
            }

            composable("recuperar_clave") {
                RecuperarClaveScreen(
                    state = recuperacionState,
                    onCorreoChange = { authViewModel.onRecuperacionCorreoChange(it) },
                    onCodigoChange = { authViewModel.onRecuperacionCodigoChange(it) },
                    onNuevaClaveChange = { authViewModel.onRecuperacionNuevaClaveChange(it) },
                    onConfirmarClaveChange = { authViewModel.onRecuperacionConfirmarClaveChange(it) },
                    onSolicitarCodigo = { authViewModel.solicitarCodigoRecuperacion() },
                    onConfirmarCambio = { authViewModel.confirmarRecuperacionClave() },
                    onVolverALogin = { navController.popBackStack() }
                )
            }

            composable("home") {
                HomeScreen(
                    ordenes = ordenes,
                    rolUsuario = rolActivo,
                    nombreUsuario = nombreUsuarioActual,
                    esPantallaAncha = esPantallaAncha,
                    mensajeNotificacion = mensajeNotificacion,
                    resultadoEscaneoQr = resultadoEscaneoQr,
                    configActual = configActual,
                    onCambiarRol = { nuevoRol -> authViewModel.cambiarRolActivo(nuevoRol) },
                    onEditarPerfilClick = {
                        authViewModel.prepararEdicionPerfil()
                        mostrarEditarPerfil = true
                    },
                    onCambiarIdioma = { configViewModel.cambiarIdioma(it) },
                    onCambiarTema = { configViewModel.cambiarTema(it) },
                    onCambiarEscalaTexto = { configViewModel.cambiarEscalaTexto(it) },
                    onToggleTextoNegrita = { configViewModel.toggleTextoNegrita(it) },
                    onToggleAltoContraste = { configViewModel.toggleAltoContraste(it) },
                    onCambiarFiltroDaltonismo = { configViewModel.cambiarFiltroDaltonismo(it) },
                    onToggleIndicadoresReforzados = { configViewModel.toggleIndicadoresReforzados(it) },
                    onToggleReducirMovimiento = { configViewModel.toggleReducirMovimiento(it) },
                    onRestaurarConfigDefecto = { configViewModel.restablecerValoresPorDefecto() },
                    onDescartarNotificacion = { ordenesViewModel.limpiarNotificacion() },
                    onQrEscaneadoPorTecnico = { qrLeido ->
                        ordenesViewModel.procesarQrEscaneadoPorTecnico(qrLeido)
                    },
                    onLimpiarResultadoQr = {
                        ordenesViewModel.limpiarResultadoEscaneoQr()
                    },
                    onOrdenClick = { ordenId ->
                        ordenesViewModel.seleccionarOrden(ordenId)
                        navController.navigate("detalle/$ordenId")
                    },
                    onNuevaSolicitudClick = {
                        solicitudViewModel.limpiarFormulario()
                        navController.navigate("crear_solicitud")
                    },
                    onEliminarOrden = { ordenId ->
                        ordenesViewModel.eliminarOrden(ordenId)
                    },
                    onCerrarSesion = {
                        val eraGoogle = esSesionGoogle
                        mostrarEditarPerfil = false
                        authViewModel.cerrarSesion()
                        if (eraGoogle) {
                            scope.launch {
                                GoogleAuthHelper.cerrarSesion(context)
                            }
                        }
                        navController.navigate("login") {
                            popUpTo("home") { inclusive = true }
                        }
                    }
                )
            }

            composable("crear_solicitud") {
                CrearSolicitudScreen(
                    state = solicitudState,
                    onEquipoIdChange = { solicitudViewModel.onEquipoIdChange(it) },
                    onDescripcionChange = { solicitudViewModel.onDescripcionChange(it) },
                    onEnviarSolicitud = {
                        solicitudViewModel.enviarSolicitud { equipoId, descripcion ->
                            ordenesViewModel.dispararNotificacionNuevaSolicitud(equipoId, descripcion)
                            navController.popBackStack()
                        }
                    },
                    onVolver = {
                        navController.popBackStack()
                    }
                )
            }

            composable(
                route = "detalle/{ordenId}",
                arguments = listOf(navArgument("ordenId") { type = NavType.StringType })
            ) { backStackEntry ->
                val ordenId = backStackEntry.arguments?.getString("ordenId")
                val ordenSeleccionada = ordenes.find { it.id == ordenId }

                DetalleOrdenScreen(
                    orden = ordenSeleccionada,
                    rolUsuario = rolActivo,
                    valorDolar = valorDolar,
                    urlQrRetiro = ordenId?.let { urlsQrPorOrden[it] },
                    onAprobarCotizacion = {
                        ordenId?.let { ordenesViewModel.responderCotizacion(it, true) }
                    },
                    onRechazarCotizacion = {
                        ordenId?.let { ordenesViewModel.responderCotizacion(it, false) }
                    },
                    onResponderComoTecnico = { id, comentarios, monto, detalle, uriFoto ->
                        ordenesViewModel.responderSolicitudComoTecnico(
                            ordenId = id,
                            diagnostico = comentarios,
                            monto = monto,
                            detalles = detalle,
                            uriFoto = uriFoto
                        )
                    },
                    onCambiarEstadoAdmin = { id, nuevoEstado ->
                        ordenesViewModel.cambiarEstadoOrdenAdmin(id, nuevoEstado)
                    },
                    onEliminarOrdenAdmin = { id ->
                        ordenesViewModel.eliminarOrden(id)
                    },
                    onVolver = {
                        navController.popBackStack()
                    }
                )
            }
        }

        if (mostrarEditarPerfil) {
            EditarPerfilDialog(
                state = perfilState,
                config = configActual,
                onNombreChange = { authViewModel.onPerfilNombreChange(it) },
                onCorreoChange = { authViewModel.onPerfilCorreoChange(it) },
                onTelefonoChange = { authViewModel.onPerfilTelefonoChange(it) },
                onEmpresaChange = { authViewModel.onPerfilEmpresaChange(it) },
                onClaveActualChange = { authViewModel.onPerfilClaveActualChange(it) },
                onNuevaClaveChange = { authViewModel.onPerfilNuevaClaveChange(it) },
                onConfirmarClaveChange = { authViewModel.onPerfilConfirmarClaveChange(it) },
                onGuardar = {
                    authViewModel.guardarCambiosPerfil { nuevoNombre ->
                        nombreUsuarioActual = nuevoNombre
                    }
                },
                onCerrar = {
                    authViewModel.limpiarEstadoPerfil()
                    mostrarEditarPerfil = false
                }
            )
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\components\CampoTextoCustom.kt ====================

package com.example.macmovilcare.ui.components

import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.ui.theme.AzulVariante
import com.example.macmovilcare.ui.theme.GrisBorde
import com.example.macmovilcare.ui.theme.LocalAppColors
import com.example.macmovilcare.ui.theme.LocalAppConfig
import com.example.macmovilcare.ui.theme.TextoOscuro
import com.example.macmovilcare.ui.theme.TextoSecundario

@Composable
fun CampoTextoCustom(
    valor: String,
    onValueChange: (String) -> Unit,
    label: String,
    error: String? = null,
    modifier: Modifier = Modifier.fillMaxWidth(),
    singleLine: Boolean = true,
    minLines: Int = 1,
    leadingIcon: (@Composable () -> Unit)? = null
) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current

    OutlinedTextField(
        value = valor,
        onValueChange = onValueChange,
        label = { Text(label, fontSize = 13.sp) },
        textStyle = TextStyle(
            fontSize = 14.sp,
            color = TextoOscuro,
            fontWeight = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
        ),
        leadingIcon = leadingIcon,
        isError = error != null,
        shape = RoundedCornerShape(12.dp),
        colors = OutlinedTextFieldDefaults.colors(
            focusedBorderColor = AzulVariante,
            unfocusedBorderColor = GrisBorde,
            focusedLabelColor = AzulVariante,
            unfocusedLabelColor = TextoSecundario,
            focusedContainerColor = colors.inputFondo,
            unfocusedContainerColor = colors.inputFondo,
            errorContainerColor = colors.inputFondo,
            cursorColor = AzulVariante
        ),
        supportingText = if (error != null) {
            {
                Text(
                    text = error,
                    color = MaterialTheme.colorScheme.error,
                    style = MaterialTheme.typography.bodySmall
                )
            }
        } else null,
        singleLine = singleLine,
        minLines = minLines,
        modifier = modifier
    )
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\components\EditarPerfilDialog.kt ====================

package com.example.macmovilcare.ui.components

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import com.example.macmovilcare.model.ConfiguracionApp
import com.example.macmovilcare.model.PerfilUiState
import com.example.macmovilcare.ui.theme.LocalAppColors
import com.example.macmovilcare.ui.theme.LocalAppStrings

@Composable
fun EditarPerfilDialog(
    state: PerfilUiState,
    config: ConfiguracionApp,
    onNombreChange: (String) -> Unit,
    onCorreoChange: (String) -> Unit,
    onTelefonoChange: (String) -> Unit,
    onEmpresaChange: (String) -> Unit,
    onClaveActualChange: (String) -> Unit,
    onNuevaClaveChange: (String) -> Unit,
    onConfirmarClaveChange: (String) -> Unit,
    onGuardar: () -> Unit,
    onCerrar: () -> Unit
) {
    val colors = LocalAppColors.current
    val strings = LocalAppStrings.current
    val textoSobreAcento = if (colors.azulVariante.luminance() > 0.5f) Color.Black else Color.White
    var expandirClave by remember { mutableStateOf(false) }
    var mostrarClaveNueva by remember { mutableStateOf(false) }

    Dialog(
        onDismissRequest = onCerrar,
        properties = DialogProperties(usePlatformDefaultWidth = false)
    ) {
        Surface(
            modifier = Modifier
                .fillMaxWidth(0.94f)
                .fillMaxHeight(0.84f),
            shape = RoundedCornerShape(22.dp),
            color = colors.superficie,
            border = BorderStroke(
                width = if (config.altoContraste) 2.dp else 1.dp,
                color = colors.borde
            ),
            tonalElevation = 8.dp
        ) {
            Column(modifier = Modifier.fillMaxSize()) {
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(colors.azulContenedor.copy(alpha = 0.65f))
                        .padding(horizontal = 18.dp, vertical = 14.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.weight(1f)) {
                        Box(
                            modifier = Modifier
                                .size(40.dp)
                                .clip(CircleShape)
                                .background(colors.azulVariante),
                            contentAlignment = Alignment.Center
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.Edit,
                                contentDescription = null,
                                tint = textoSobreAcento,
                                modifier = Modifier.size(20.dp)
                            )
                        }
                        Spacer(modifier = Modifier.width(12.dp))
                        Column {
                            Text(
                                text = strings.editarPerfilTitulo,
                                fontSize = 16.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.textoOscuro
                            )
                            Text(
                                text = strings.editarPerfilSubtitulo,
                                fontSize = 12.sp,
                                color = colors.textoSecundario
                            )
                        }
                    }
                    IconButton(onClick = onCerrar) {
                        Icon(
                            imageVector = Icons.Rounded.Close,
                            contentDescription = strings.cancelar,
                            tint = colors.textoOscuro
                        )
                    }
                }

                HorizontalDivider(color = colors.borde)

                Column(
                    modifier = Modifier
                        .weight(1f)
                        .verticalScroll(rememberScrollState())
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    AnimatedVisibility(visible = state.mensajeExito != null) {
                        state.mensajeExito?.let { exito ->
                            Surface(
                                shape = RoundedCornerShape(10.dp),
                                color = colors.estadoVerdeFondo,
                                border = BorderStroke(
                                    width = if (config.altoContraste) 1.5.dp else 1.dp,
                                    color = colors.estadoVerde
                                ),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Row(
                                    modifier = Modifier.padding(12.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        imageVector = Icons.Rounded.CheckCircle,
                                        contentDescription = null,
                                        tint = colors.estadoVerde,
                                        modifier = Modifier.size(18.dp)
                                    )
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Text(
                                        text = exito,
                                        fontSize = 12.sp,
                                        color = colors.textoOscuro,
                                        fontWeight = FontWeight.Medium
                                    )
                                }
                            }
                        }
                    }

                    CampoPerfil(
                        valor = state.nombre,
                        onValorChange = onNombreChange,
                        etiqueta = strings.campoNombreCompleto,
                        icono = Icons.Rounded.Person,
                        textoNegrita = config.textoNegrita,
                        error = state.errores.nombre
                    )

                    CampoPerfil(
                        valor = state.correo,
                        onValorChange = onCorreoChange,
                        etiqueta = strings.campoCorreo,
                        icono = Icons.Rounded.Email,
                        keyboardType = KeyboardType.Email,
                        textoNegrita = config.textoNegrita,
                        error = state.errores.correo
                    )

                    CampoPerfil(
                        valor = state.telefono,
                        onValorChange = onTelefonoChange,
                        etiqueta = strings.campoTelefonoOpcional,
                        icono = Icons.Rounded.Phone,
                        keyboardType = KeyboardType.Phone,
                        textoNegrita = config.textoNegrita,
                        error = state.errores.telefono
                    )

                    CampoPerfil(
                        valor = state.empresa,
                        onValorChange = onEmpresaChange,
                        etiqueta = strings.campoEmpresaOpcional,
                        icono = Icons.Rounded.Business,
                        textoNegrita = config.textoNegrita
                    )

                    if (!state.esSesionGoogle) {
                        HorizontalDivider(
                            color = colors.borde,
                            modifier = Modifier.padding(vertical = 4.dp)
                        )
                        TextButton(
                            onClick = { expandirClave = !expandirClave },
                            contentPadding = PaddingValues(horizontal = 4.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.LockReset,
                                contentDescription = null,
                                tint = colors.azulVariante,
                                modifier = Modifier.size(18.dp)
                            )
                            Spacer(modifier = Modifier.width(6.dp))
                            Text(
                                text = strings.cambiarClaveOpcional,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.SemiBold,
                                color = colors.acentoBrillante
                            )
                        }

                        AnimatedVisibility(
                            visible = expandirClave ||
                                    state.errores.claveActual != null ||
                                    state.errores.nuevaClave != null ||
                                    state.errores.confirmarNuevaClave != null
                        ) {
                            Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
                                CampoPerfil(
                                    valor = state.claveActual,
                                    onValorChange = onClaveActualChange,
                                    etiqueta = strings.campoClaveActual,
                                    icono = Icons.Rounded.Lock,
                                    keyboardType = KeyboardType.Password,
                                    ocultarTexto = true,
                                    textoNegrita = config.textoNegrita,
                                    error = state.errores.claveActual
                                )
                                CampoPerfil(
                                    valor = state.nuevaClave,
                                    onValorChange = onNuevaClaveChange,
                                    etiqueta = strings.campoNuevaClave,
                                    icono = Icons.Rounded.Lock,
                                    keyboardType = KeyboardType.Password,
                                    ocultarTexto = !mostrarClaveNueva,
                                    onToggleVisibilidad = { mostrarClaveNueva = !mostrarClaveNueva },
                                    textoNegrita = config.textoNegrita,
                                    error = state.errores.nuevaClave
                                )
                                CampoPerfil(
                                    valor = state.confirmarNuevaClave,
                                    onValorChange = onConfirmarClaveChange,
                                    etiqueta = strings.campoConfirmarNuevaClave,
                                    icono = Icons.Rounded.Lock,
                                    keyboardType = KeyboardType.Password,
                                    ocultarTexto = !mostrarClaveNueva,
                                    textoNegrita = config.textoNegrita,
                                    error = state.errores.confirmarNuevaClave
                                )
                            }
                        }
                    }
                }

                HorizontalDivider(color = colors.borde)

                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(14.dp),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    OutlinedButton(
                        onClick = onCerrar,
                        shape = RoundedCornerShape(12.dp),
                        modifier = Modifier.weight(1f)
                    ) {
                        Text(strings.cancelar, color = colors.textoOscuro)
                    }
                    Button(
                        onClick = onGuardar,
                        shape = RoundedCornerShape(12.dp),
                        colors = ButtonDefaults.buttonColors(
                            containerColor = colors.azulVariante,
                            contentColor = textoSobreAcento
                        ),
                        modifier = Modifier.weight(1f)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.Save,
                            contentDescription = null,
                            modifier = Modifier.size(18.dp)
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(strings.btnGuardarCambios, fontWeight = FontWeight.SemiBold)
                    }
                }
            }
        }
    }
}

@Composable
private fun CampoPerfil(
    valor: String,
    onValorChange: (String) -> Unit,
    etiqueta: String,
    icono: ImageVector,
    keyboardType: KeyboardType = KeyboardType.Text,
    ocultarTexto: Boolean = false,
    onToggleVisibilidad: (() -> Unit)? = null,
    textoNegrita: Boolean = false,
    error: String? = null
) {
    val colors = LocalAppColors.current
    val strings = LocalAppStrings.current
    OutlinedTextField(
        value = valor,
        onValueChange = onValorChange,
        label = { Text(etiqueta, fontSize = 13.sp) },
        isError = error != null,
        supportingText = error?.let { msg ->
            {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Rounded.ErrorOutline,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.error,
                        modifier = Modifier.size(14.dp)
                    )
                    Spacer(modifier = Modifier.width(4.dp))
                    Text(msg, fontSize = 11.sp)
                }
            }
        },
        leadingIcon = {
            Icon(
                imageVector = icono,
                contentDescription = null,
                tint = if (error != null) MaterialTheme.colorScheme.error else colors.azulVariante,
                modifier = Modifier.size(20.dp)
            )
        },
        trailingIcon = onToggleVisibilidad?.let { toggle ->
            {
                IconButton(onClick = toggle) {
                    Icon(
                        imageVector = if (ocultarTexto) Icons.Rounded.Visibility else Icons.Rounded.VisibilityOff,
                        contentDescription = strings.mostrarClaveDesc,
                        tint = colors.azulVariante,
                        modifier = Modifier.size(20.dp)
                    )
                }
            }
        },
        singleLine = true,
        visualTransformation = if (ocultarTexto) PasswordVisualTransformation() else VisualTransformation.None,
        keyboardOptions = KeyboardOptions(keyboardType = keyboardType),
        textStyle = TextStyle(
            fontSize = 14.sp,
            color = colors.textoOscuro,
            fontWeight = if (textoNegrita) FontWeight.Bold else FontWeight.Normal
        ),
        shape = RoundedCornerShape(12.dp),
        colors = OutlinedTextFieldDefaults.colors(
            focusedBorderColor = colors.azulVariante,
            unfocusedBorderColor = colors.borde,
            focusedLabelColor = colors.azulVariante,
            unfocusedLabelColor = colors.textoSecundario,
            focusedContainerColor = colors.inputFondo,
            unfocusedContainerColor = colors.inputFondo,
            errorContainerColor = colors.inputFondo,
            cursorColor = colors.azulVariante
        ),
        modifier = Modifier.fillMaxWidth()
    )
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\components\EscanerQrDialog.kt ====================

package com.example.macmovilcare.ui.components

import android.Manifest
import android.content.pm.PackageManager
import android.util.Size
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.annotation.OptIn
import androidx.camera.core.CameraSelector
import androidx.camera.core.ExperimentalGetImage
import androidx.camera.core.ImageAnalysis
import androidx.camera.core.Preview
import androidx.camera.lifecycle.ProcessCameraProvider
import androidx.camera.view.PreviewView
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.core.content.ContextCompat
import androidx.lifecycle.compose.LocalLifecycleOwner
import com.example.macmovilcare.ui.theme.LocalAppColors
import com.example.macmovilcare.ui.theme.LocalAppStrings
import com.google.mlkit.vision.barcode.BarcodeScanning
import com.google.mlkit.vision.common.InputImage
import java.util.concurrent.Executors
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicReference

@OptIn(ExperimentalGetImage::class)
@Composable
fun EscanerQrDialog(
    onQrDetectado: (String) -> Unit,
    onCerrar: () -> Unit
) {
    val context = LocalContext.current
    val lifecycleOwner = LocalLifecycleOwner.current
    val colors = LocalAppColors.current
    val strings = LocalAppStrings.current
    val esIngles = strings.cancelar.equals("Cancel", ignoreCase = true)

    val callbackActual by rememberUpdatedState(onQrDetectado)
    val cameraExecutor = remember { Executors.newSingleThreadExecutor() }
    val scanner = remember { BarcodeScanning.getClient() }
    val yaEscaneado = remember { AtomicBoolean(false) }
    val cerrado = remember { AtomicBoolean(false) }
    val cameraProviderRef = remember { AtomicReference<ProcessCameraProvider?>(null) }
    val previewRef = remember { AtomicReference<Preview?>(null) }
    val imageAnalysisRef = remember { AtomicReference<ImageAnalysis?>(null) }

    DisposableEffect(lifecycleOwner) {
        onDispose {
            cerrado.set(true)
            val analysis = imageAnalysisRef.getAndSet(null)
            val preview = previewRef.getAndSet(null)
            val provider = cameraProviderRef.getAndSet(null)

            try {
                analysis?.clearAnalyzer()
            } catch (_: Exception) {
            }

            try {
                if (provider != null) {
                    if (preview != null && analysis != null) {
                        provider.unbind(preview, analysis)
                    } else {
                        provider.unbindAll()
                    }
                }
            } catch (_: Exception) {
            }

            try {
                scanner.close()
            } catch (_: Exception) {
            }

            cameraExecutor.shutdown()
        }
    }

    var tienePermisoCamara by remember {
        mutableStateOf(
            ContextCompat.checkSelfPermission(context, Manifest.permission.CAMERA) ==
                    PackageManager.PERMISSION_GRANTED
        )
    }

    val launcherPermiso = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { concedido ->
        tienePermisoCamara = concedido
    }

    LaunchedEffect(Unit) {
        if (!tienePermisoCamara) {
            launcherPermiso.launch(Manifest.permission.CAMERA)
        }
    }

    AlertDialog(
        onDismissRequest = onCerrar,
        containerColor = colors.superficie,
        shape = RoundedCornerShape(20.dp),
        title = {
            Text(
                text = if (esIngles) "Scan Pickup QR" else "Escanear QR de Retiro",
                fontSize = 17.sp,
                fontWeight = FontWeight.Bold,
                color = colors.textoOscuro
            )
        },
        text = {
            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                Text(
                    text = if (esIngles) {
                        "Point the camera at the QR code generated on the customer's phone."
                    } else {
                        "Apunta la cámara al código QR generado en el teléfono del cliente."
                    },
                    fontSize = 12.sp,
                    color = colors.textoSecundario
                )
                Spacer(modifier = Modifier.height(12.dp))

                if (tienePermisoCamara) {
                    Surface(
                        shape = RoundedCornerShape(14.dp),
                        border = BorderStroke(2.dp, colors.azulVariante),
                        modifier = Modifier
                            .fillMaxWidth()
                            .height(260.dp)
                            .clip(RoundedCornerShape(14.dp))
                    ) {
                        AndroidView(
                            factory = { ctx ->
                                val previewView = PreviewView(ctx)
                                val cameraProviderFuture = ProcessCameraProvider.getInstance(ctx)

                                cameraProviderFuture.addListener({
                                    if (cerrado.get()) return@addListener

                                    val cameraProvider = try {
                                        cameraProviderFuture.get()
                                    } catch (e: Exception) {
                                        e.printStackTrace()
                                        return@addListener
                                    }

                                    if (cerrado.get()) return@addListener

                                    val preview = Preview.Builder().build().also {
                                        it.surfaceProvider = previewView.surfaceProvider
                                    }

                                    val analysis = ImageAnalysis.Builder()
                                        .setTargetResolution(Size(1280, 720))
                                        .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST)
                                        .build()

                                    cameraProviderRef.set(cameraProvider)
                                    previewRef.set(preview)
                                    imageAnalysisRef.set(analysis)

                                    analysis.setAnalyzer(cameraExecutor) { imageProxy ->
                                        val mediaImage = imageProxy.image
                                        if (mediaImage != null && !cerrado.get() && !yaEscaneado.get()) {
                                            val inputImage = InputImage.fromMediaImage(
                                                mediaImage,
                                                imageProxy.imageInfo.rotationDegrees
                                            )
                                            try {
                                                scanner.process(inputImage)
                                                    .addOnSuccessListener { barcodes ->
                                                        val valor = barcodes.firstOrNull()?.rawValue
                                                        if (!cerrado.get() &&
                                                            !valor.isNullOrBlank() &&
                                                            yaEscaneado.compareAndSet(false, true)
                                                        ) {
                                                            callbackActual(valor)
                                                        }
                                                    }
                                                    .addOnCompleteListener {
                                                        imageProxy.close()
                                                    }
                                            } catch (_: Exception) {
                                                imageProxy.close()
                                            }
                                        } else {
                                            imageProxy.close()
                                        }
                                    }

                                    try {
                                        cameraProvider.unbindAll()
                                        cameraProvider.bindToLifecycle(
                                            lifecycleOwner,
                                            CameraSelector.DEFAULT_BACK_CAMERA,
                                            preview,
                                            analysis
                                        )
                                    } catch (e: Exception) {
                                        e.printStackTrace()
                                    }
                                }, ContextCompat.getMainExecutor(ctx))

                                previewView
                            },
                            modifier = Modifier.fillMaxSize()
                        )
                    }
                } else {
                    Text(
                        text = if (esIngles) {
                            "Camera permission is required to scan the QR code."
                        } else {
                            "Se requiere permiso de cámara para escanear el código QR."
                        },
                        fontSize = 13.sp,
                        color = MaterialTheme.colorScheme.error
                    )
                }
            }
        },
        confirmButton = {
            TextButton(onClick = onCerrar) {
                Text(strings.cancelar, color = colors.textoSecundario)
            }
        }
    )
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\components\EstadoBadge.kt ====================

package com.example.macmovilcare.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.Icon
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.EstadoOrden
import com.example.macmovilcare.model.IdiomaApp
import com.example.macmovilcare.ui.theme.LocalAppColors
import com.example.macmovilcare.ui.theme.LocalAppConfig
import com.example.macmovilcare.ui.theme.LocalAppStrings

@Composable
fun EstadoBadge(estado: EstadoOrden) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current

    val (colorTexto, colorFondo, iconoEstado, formaSimbolo) = when (estado) {
        EstadoOrden.INGRESADO -> Quadruple(
            colors.estadoAzul,
            colors.estadoAzulFondo,
            Icons.Rounded.Inbox,
            "●"
        )
        EstadoOrden.EN_DIAGNOSTICO -> Quadruple(
            colors.estadoAmarillo,
            colors.estadoAmarilloFondo,
            Icons.Rounded.Search,
            "◆"
        )
        EstadoOrden.COTIZADO_PENDIENTE -> Quadruple(
            colors.estadoRojo,
            colors.estadoRojoFondo,
            Icons.Rounded.WarningAmber,
            "▲"
        )
        EstadoOrden.APROBADO -> Quadruple(
            colors.estadoVerde,
            colors.estadoVerdeFondo,
            Icons.Rounded.ThumbUp,
            "✓"
        )
        EstadoOrden.RECHAZADO -> Quadruple(
            colors.estadoRojo,
            colors.estadoRojoFondo,
            Icons.Rounded.Cancel,
            "✕"
        )
        EstadoOrden.EN_REPARACION -> Quadruple(
            colors.estadoAzul,
            colors.estadoAzulFondo,
            Icons.Rounded.Build,
            "⚙"
        )
        EstadoOrden.LISTO_PARA_ENTREGA -> Quadruple(
            colors.estadoVerde,
            colors.estadoVerdeFondo,
            Icons.Rounded.Inventory2,
            "★"
        )
        EstadoOrden.ENTREGADO -> Quadruple(
            colors.estadoVerde,
            colors.estadoVerdeFondo,
            Icons.Rounded.CheckCircle,
            "■"
        )
    }

    val etiquetaEstado = strings.nombreEstado(estado, config.idioma == IdiomaApp.EN)

    Surface(
        shape = RoundedCornerShape(50),
        color = colorFondo,
        border = BorderStroke(
            width = if (config.altoContraste || config.indicadoresReforzados) 1.5.dp else 1.dp,
            color = colorTexto.copy(alpha = if (config.altoContraste) 1f else 0.6f)
        )
    ) {
        Row(
            verticalAlignment = Alignment.CenterVertically,
            modifier = Modifier.padding(horizontal = 9.dp, vertical = 4.dp)
        ) {
            if (config.indicadoresReforzados) {
                Icon(
                    imageVector = iconoEstado,
                    contentDescription = null,
                    tint = colorTexto,
                    modifier = Modifier.size(13.dp)
                )
                Spacer(modifier = Modifier.width(4.dp))
                Text(
                    text = "$formaSimbolo $etiquetaEstado",
                    fontSize = 10.sp,
                    fontWeight = FontWeight.Bold,
                    color = colorTexto
                )
            } else {
                Text(
                    text = etiquetaEstado,
                    fontSize = 10.sp,
                    fontWeight = FontWeight.Bold,
                    color = colorTexto
                )
            }
        }
    }
}

private data class Quadruple<A, B, C, D>(
    val first: A,
    val second: B,
    val third: C,
    val fourth: D
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\components\PanelConfiguracionDialog.kt ====================

package com.example.macmovilcare.ui.components

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Dialog
import androidx.compose.ui.window.DialogProperties
import com.example.macmovilcare.model.*
import com.example.macmovilcare.ui.theme.LocalAppColors
import com.example.macmovilcare.ui.theme.LocalAppStrings

private data class OpcionRolUi(
    val rol: RolUsuario,
    val titulo: String,
    val descripcion: String,
    val icono: ImageVector
)

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun PanelConfiguracionDialog(
    nombreUsuario: String,
    rolUsuario: RolUsuario,
    config: ConfiguracionApp,
    onCambiarRol: (RolUsuario) -> Unit = {},
    onEditarPerfilClick: () -> Unit = {},
    onCambiarIdioma: (IdiomaApp) -> Unit,
    onCambiarTema: (TemaApariencia) -> Unit,
    onCambiarEscalaTexto: (EscalaTexto) -> Unit,
    onToggleTextoNegrita: (Boolean) -> Unit,
    onToggleAltoContraste: (Boolean) -> Unit,
    onCambiarFiltroDaltonismo: (FiltroDaltonismo) -> Unit,
    onToggleIndicadoresReforzados: (Boolean) -> Unit,
    onToggleReducirMovimiento: (Boolean) -> Unit,
    onRestaurarDefecto: () -> Unit,
    onCerrar: () -> Unit
) {
    val colors = LocalAppColors.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
    val pesoMedio = if (config.textoNegrita) FontWeight.Bold else FontWeight.Medium

    Dialog(
        onDismissRequest = onCerrar,
        properties = DialogProperties(usePlatformDefaultWidth = false)
    ) {
        Surface(
            modifier = Modifier
                .fillMaxWidth(0.94f)
                .fillMaxHeight(0.88f),
            shape = RoundedCornerShape(22.dp),
            color = colors.superficie,
            border = BorderStroke(
                width = if (config.altoContraste) 2.dp else 1.dp,
                color = colors.borde
            ),
            tonalElevation = 8.dp
        ) {
            Column(modifier = Modifier.fillMaxSize()) {
                // Cabecera del Perfil
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .background(colors.azulContenedor.copy(alpha = 0.65f))
                        .padding(horizontal = 18.dp, vertical = 14.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Row(
                        verticalAlignment = Alignment.CenterVertically,
                        modifier = Modifier.weight(1f)
                    ) {
                        Box(
                            modifier = Modifier
                                .size(42.dp)
                                .clip(CircleShape)
                                .background(colors.azulVariante),
                            contentAlignment = Alignment.Center
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.Person,
                                contentDescription = null,
                                tint = Color.White,
                                modifier = Modifier.size(24.dp)
                            )
                        }
                        Spacer(modifier = Modifier.width(12.dp))
                        Column(modifier = Modifier.weight(1f)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Text(
                                    text = nombreUsuario,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = colors.textoOscuro,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                    modifier = Modifier.weight(1f, fill = false)
                                )
                                Spacer(modifier = Modifier.width(8.dp))
                                Surface(
                                    shape = RoundedCornerShape(50),
                                    color = colors.azulVariante.copy(alpha = 0.2f),
                                    border = BorderStroke(1.dp, colors.azulVariante)
                                ) {
                                    Text(
                                        text = strings.nombreRol(rolUsuario),
                                        fontSize = 11.sp,
                                        fontWeight = FontWeight.Bold,
                                        color = colors.acentoBrillante,
                                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 2.dp)
                                    )
                                }
                            }
                            Text(
                                text = strings.configSubtitulo,
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = colors.textoSecundario
                            )
                        }
                    }

                    IconButton(onClick = onEditarPerfilClick) {
                        Icon(
                            imageVector = Icons.Rounded.Edit,
                            contentDescription = strings.editarPerfil,
                            tint = colors.azulVariante
                        )
                    }

                    IconButton(onClick = onCerrar) {
                        Icon(
                            imageVector = Icons.Rounded.Close,
                            contentDescription = strings.cancelar,
                            tint = colors.textoOscuro
                        )
                    }
                }

                HorizontalDivider(color = colors.borde)

                // Contenido con scroll fluido
                Column(
                    modifier = Modifier
                        .weight(1f)
                        .verticalScroll(rememberScrollState())
                        .padding(16.dp),
                    verticalArrangement = Arrangement.spacedBy(16.dp)
                ) {
                    // ==========================================
                    // 0. TIPO DE CUENTA / ROL ACTIVO
                    // ==========================================
                    SeccionConfigCard(
                        titulo = strings.seccionTipoUsuario,
                        icono = Icons.Rounded.ManageAccounts,
                        altoContraste = config.altoContraste
                    ) {
                        Text(
                            text = strings.subtituloTipoUsuario,
                            fontSize = 12.sp,
                            fontWeight = pesoNormal,
                            color = colors.textoSecundario
                        )

                        val opcionesRol = listOf(
                            OpcionRolUi(
                                rol = RolUsuario.CLIENTE,
                                titulo = strings.rolCliente,
                                descripcion = strings.rolClienteDesc,
                                icono = Icons.Rounded.Person
                            ),
                            OpcionRolUi(
                                rol = RolUsuario.TECNICO,
                                titulo = strings.rolTecnico,
                                descripcion = strings.rolTecnicoDesc,
                                icono = Icons.Rounded.Build
                            ),
                            OpcionRolUi(
                                rol = RolUsuario.RECEPCIONISTA,
                                titulo = strings.nombreRol(RolUsuario.RECEPCIONISTA),
                                descripcion = strings.subtituloRecepcionista,
                                icono = Icons.Rounded.Badge
                            ),
                            OpcionRolUi(
                                rol = RolUsuario.ADMINISTRADOR,
                                titulo = strings.rolAdministrador,
                                descripcion = strings.rolAdminDesc,
                                icono = Icons.Rounded.AdminPanelSettings
                            )
                        )

                        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            opcionesRol.forEach { opcion ->
                                val seleccionado = rolUsuario == opcion.rol
                                Surface(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .clip(RoundedCornerShape(12.dp))
                                        .clickable { onCambiarRol(opcion.rol) },
                                    shape = RoundedCornerShape(12.dp),
                                    color = if (seleccionado) colors.azulContenedor else colors.fondo,
                                    border = BorderStroke(
                                        width = if (seleccionado || config.altoContraste) 1.5.dp else 1.dp,
                                        color = if (seleccionado) colors.azulVariante else colors.borde
                                    )
                                ) {
                                    Row(
                                        modifier = Modifier.padding(12.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.SpaceBetween
                                    ) {
                                        Row(
                                            verticalAlignment = Alignment.CenterVertically,
                                            modifier = Modifier.weight(1f)
                                        ) {
                                            Box(
                                                modifier = Modifier
                                                    .size(32.dp)
                                                    .clip(CircleShape)
                                                    .background(
                                                        if (seleccionado) colors.azulVariante
                                                        else colors.superficie
                                                    ),
                                                contentAlignment = Alignment.Center
                                            ) {
                                                Icon(
                                                    imageVector = opcion.icono,
                                                    contentDescription = null,
                                                    tint = if (seleccionado) Color.White else colors.azulVariante,
                                                    modifier = Modifier.size(18.dp)
                                                )
                                            }
                                            Spacer(modifier = Modifier.width(12.dp))
                                            Column {
                                                Text(
                                                    text = opcion.titulo,
                                                    fontSize = 14.sp,
                                                    fontWeight = FontWeight.Bold,
                                                    color = colors.textoOscuro
                                                )
                                                Text(
                                                    text = opcion.descripcion,
                                                    fontSize = 12.sp,
                                                    fontWeight = pesoNormal,
                                                    color = colors.textoSecundario
                                                )
                                            }
                                        }
                                        RadioButton(
                                            selected = seleccionado,
                                            onClick = { onCambiarRol(opcion.rol) },
                                            colors = RadioButtonDefaults.colors(selectedColor = colors.azulVariante)
                                        )
                                    }
                                }
                            }
                        }
                    }

                    // ==========================================
                    // 1. IDIOMA DE LA APLICACIÓN
                    // ==========================================
                    SeccionConfigCard(
                        titulo = strings.seccionIdioma,
                        icono = Icons.Rounded.Language,
                        altoContraste = config.altoContraste
                    ) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            IdiomaApp.values().forEach { idiomaOpcion ->
                                val seleccionado = config.idioma == idiomaOpcion
                                OpcionSeleccionChip(
                                    titulo = idiomaOpcion.etiqueta,
                                    subtitulo = if (idiomaOpcion == IdiomaApp.ES) "CL / LATAM" else "US / INTL",
                                    seleccionado = seleccionado,
                                    altoContraste = config.altoContraste,
                                    textoNegrita = config.textoNegrita,
                                    onClick = { onCambiarIdioma(idiomaOpcion) },
                                    modifier = Modifier.weight(1f)
                                )
                            }
                        }
                    }

                    // ==========================================
                    // 2. APARIENCIA
                    // ==========================================
                    SeccionConfigCard(
                        titulo = strings.seccionApariencia,
                        icono = Icons.Rounded.Palette,
                        altoContraste = config.altoContraste
                    ) {
                        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                            val opcionesTema = listOf(
                                Triple(
                                    TemaApariencia.PREDETERMINADO,
                                    strings.temaPredeterminado,
                                    strings.temaPredeterminadoDesc to Color(0xFF299893)
                                ),
                                Triple(
                                    TemaApariencia.OSCURO,
                                    strings.temaOscuro,
                                    strings.temaOscuroDesc to Color(0xFF090B0E)
                                ),
                                Triple(
                                    TemaApariencia.CLARO,
                                    strings.temaClaro,
                                    strings.temaClaroDesc to Color(0xFFF1F5F9)
                                )
                            )

                            opcionesTema.forEach { (temaEnum, titulo, descYColor) ->
                                val seleccionado = config.tema == temaEnum
                                Surface(
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .clip(RoundedCornerShape(12.dp))
                                        .clickable { onCambiarTema(temaEnum) },
                                    shape = RoundedCornerShape(12.dp),
                                    color = if (seleccionado) colors.azulContenedor else colors.fondo,
                                    border = BorderStroke(
                                        width = if (seleccionado || config.altoContraste) 1.5.dp else 1.dp,
                                        color = if (seleccionado) colors.azulVariante else colors.borde
                                    )
                                ) {
                                    Row(
                                        modifier = Modifier.padding(12.dp),
                                        verticalAlignment = Alignment.CenterVertically,
                                        horizontalArrangement = Arrangement.SpaceBetween
                                    ) {
                                        Row(
                                            verticalAlignment = Alignment.CenterVertically,
                                            modifier = Modifier.weight(1f)
                                        ) {
                                            Box(
                                                modifier = Modifier
                                                    .size(24.dp)
                                                    .clip(CircleShape)
                                                    .background(descYColor.second)
                                                    .padding(2.dp)
                                            )
                                            Spacer(modifier = Modifier.width(12.dp))
                                            Column {
                                                Text(
                                                    text = titulo,
                                                    fontSize = 14.sp,
                                                    fontWeight = FontWeight.Bold,
                                                    color = colors.textoOscuro
                                                )
                                                Text(
                                                    text = descYColor.first,
                                                    fontSize = 12.sp,
                                                    fontWeight = pesoNormal,
                                                    color = colors.textoSecundario
                                                )
                                            }
                                        }
                                        RadioButton(
                                            selected = seleccionado,
                                            onClick = { onCambiarTema(temaEnum) },
                                            colors = RadioButtonDefaults.colors(selectedColor = colors.azulVariante)
                                        )
                                    }
                                }
                            }
                        }
                    }

                    // ==========================================
                    // 3. ACCESIBILIDAD
                    // ==========================================
                    SeccionConfigCard(
                        titulo = strings.seccionAccesibilidad,
                        icono = Icons.Rounded.AccessibilityNew,
                        altoContraste = config.altoContraste
                    ) {
                        Column(verticalArrangement = Arrangement.spacedBy(14.dp)) {
                            // 3A. Tamaño y grosor del texto
                            Text(
                                text = strings.subTamanoYGrosor,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.acentoBrillante
                            )

                            Text(
                                text = strings.labelTamanoLetra,
                                fontSize = 12.sp,
                                fontWeight = pesoMedio,
                                color = colors.textoSecundario
                            )

                            FlowRow(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                                verticalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                EscalaTexto.values().forEach { escalaOpcion ->
                                    val seleccionado = config.escalaTexto == escalaOpcion
                                    val nombreTamano = when (escalaOpcion) {
                                        EscalaTexto.NORMAL -> strings.tamanoNormal
                                        EscalaTexto.GRANDE -> strings.tamanoGrande
                                        EscalaTexto.MUY_GRANDE -> strings.tamanoMuyGrande
                                    }
                                    FilterChip(
                                        selected = seleccionado,
                                        onClick = { onCambiarEscalaTexto(escalaOpcion) },
                                        shape = RoundedCornerShape(10.dp),
                                        colors = FilterChipDefaults.filterChipColors(
                                            containerColor = colors.fondo,
                                            labelColor = colors.textoOscuro,
                                            selectedContainerColor = colors.azulContenedor,
                                            selectedLabelColor = colors.acentoBrillante
                                        ),
                                        border = FilterChipDefaults.filterChipBorder(
                                            enabled = true,
                                            selected = seleccionado,
                                            borderColor = colors.borde,
                                            selectedBorderColor = colors.azulVariante
                                        ),
                                        label = {
                                            Text(
                                                text = "$nombreTamano (${escalaOpcion.porcentaje})",
                                                fontSize = 12.sp,
                                                fontWeight = if (seleccionado || config.textoNegrita) FontWeight.Bold else FontWeight.Medium
                                            )
                                        }
                                    )
                                }
                            }

                            // Caja de vista previa de texto escalado
                            Surface(
                                shape = RoundedCornerShape(10.dp),
                                color = colors.fondo,
                                border = BorderStroke(1.dp, colors.borde),
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Text(
                                    text = strings.vistaPreviaTexto,
                                    fontSize = 13.sp,
                                    fontWeight = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal,
                                    color = colors.textoOscuro,
                                    modifier = Modifier.padding(10.dp)
                                )
                            }

                            InterruptorAccesibilidad(
                                titulo = strings.labelTextoNegrita,
                                descripcion = strings.descTextoNegrita,
                                checked = config.textoNegrita,
                                textoNegrita = config.textoNegrita,
                                onCheckedChange = onToggleTextoNegrita
                            )

                            HorizontalDivider(color = colors.borde.copy(alpha = 0.6f))

                            // 3B. Contraste y color
                            Text(
                                text = strings.subContrasteYColor,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.acentoBrillante
                            )

                            InterruptorAccesibilidad(
                                titulo = strings.labelAltoContraste,
                                descripcion = strings.descAltoContraste,
                                checked = config.altoContraste,
                                textoNegrita = config.textoNegrita,
                                onCheckedChange = onToggleAltoContraste
                            )

                            Text(
                                text = strings.labelFiltroDaltonismo,
                                fontSize = 12.sp,
                                fontWeight = pesoMedio,
                                color = colors.textoSecundario
                            )

                            Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                                FiltroDaltonismo.values().forEach { filtroOpcion ->
                                    val seleccionado = config.filtroDaltonismo == filtroOpcion
                                    val etiquetaFiltro = when (filtroOpcion) {
                                        FiltroDaltonismo.NINGUNO -> strings.daltonismoNinguno
                                        FiltroDaltonismo.PROTANOPIA_DEUTERANOPIA -> strings.daltonismoProtanopia
                                        FiltroDaltonismo.TRITANOPIA -> strings.daltonismoTritanopia
                                    }
                                    Surface(
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .clip(RoundedCornerShape(10.dp))
                                            .clickable { onCambiarFiltroDaltonismo(filtroOpcion) },
                                        shape = RoundedCornerShape(10.dp),
                                        color = if (seleccionado) colors.azulContenedor else colors.fondo,
                                        border = BorderStroke(
                                            width = if (seleccionado) 1.5.dp else 1.dp,
                                            color = if (seleccionado) colors.azulVariante else colors.borde
                                        )
                                    ) {
                                        Row(
                                            modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
                                            verticalAlignment = Alignment.CenterVertically
                                        ) {
                                            Icon(
                                                imageVector = if (seleccionado) Icons.Rounded.RadioButtonChecked else Icons.Rounded.RadioButtonUnchecked,
                                                contentDescription = null,
                                                tint = if (seleccionado) colors.azulVariante else colors.textoSecundario,
                                                modifier = Modifier.size(18.dp)
                                            )
                                            Spacer(modifier = Modifier.width(10.dp))
                                            Text(
                                                text = etiquetaFiltro,
                                                fontSize = 13.sp,
                                                fontWeight = if (seleccionado || config.textoNegrita) FontWeight.Bold else FontWeight.Normal,
                                                color = colors.textoOscuro
                                            )
                                        }
                                    }
                                }
                            }

                            InterruptorAccesibilidad(
                                titulo = strings.labelIndicadoresReforzados,
                                descripcion = strings.descIndicadoresReforzados,
                                checked = config.indicadoresReforzados,
                                textoNegrita = config.textoNegrita,
                                onCheckedChange = onToggleIndicadoresReforzados
                            )

                            HorizontalDivider(color = colors.borde.copy(alpha = 0.6f))

                            // 3C. Reducir movimiento
                            Text(
                                text = strings.subMovimiento,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.acentoBrillante
                            )

                            InterruptorAccesibilidad(
                                titulo = strings.labelReducirMovimiento,
                                descripcion = strings.descReducirMovimiento,
                                checked = config.reducirMovimiento,
                                textoNegrita = config.textoNegrita,
                                onCheckedChange = onToggleReducirMovimiento
                            )
                        }
                    }
                }

                HorizontalDivider(color = colors.borde)

                // Pie de acciones
                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 12.dp),
                    horizontalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    OutlinedButton(
                        onClick = onRestaurarDefecto,
                        shape = RoundedCornerShape(12.dp),
                        border = BorderStroke(1.dp, colors.borde),
                        modifier = Modifier.weight(1f)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.RestartAlt,
                            contentDescription = null,
                            tint = colors.textoOscuro,
                            modifier = Modifier.size(18.dp)
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(
                            text = strings.btnRestaurarDefecto,
                            fontSize = 13.sp,
                            fontWeight = FontWeight.SemiBold,
                            color = colors.textoOscuro
                        )
                    }

                    Button(
                        onClick = onCerrar,
                        shape = RoundedCornerShape(12.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = colors.azulVariante),
                        modifier = Modifier.weight(1.3f)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.Check,
                            contentDescription = null,
                            tint = Color.White,
                            modifier = Modifier.size(18.dp)
                        )
                        Spacer(modifier = Modifier.width(6.dp))
                        Text(
                            text = strings.btnListoConfig,
                            fontSize = 13.sp,
                            fontWeight = FontWeight.Bold,
                            color = Color.White
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun SeccionConfigCard(
    titulo: String,
    icono: ImageVector,
    altoContraste: Boolean,
    content: @Composable ColumnScope.() -> Unit
) {
    val colors = LocalAppColors.current
    Card(
        modifier = Modifier.fillMaxWidth(),
        shape = RoundedCornerShape(16.dp),
        border = BorderStroke(if (altoContraste) 1.5.dp else 1.dp, colors.borde),
        colors = CardDefaults.cardColors(containerColor = colors.superficie)
    ) {
        Column(
            modifier = Modifier.padding(14.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Icon(
                    imageVector = icono,
                    contentDescription = null,
                    tint = colors.azulVariante,
                    modifier = Modifier.size(20.dp)
                )
                Spacer(modifier = Modifier.width(8.dp))
                Text(
                    text = titulo,
                    fontSize = 15.sp,
                    fontWeight = FontWeight.Bold,
                    color = colors.textoOscuro
                )
            }
            content()
        }
    }
}

@Composable
private fun OpcionSeleccionChip(
    titulo: String,
    subtitulo: String,
    seleccionado: Boolean,
    altoContraste: Boolean,
    textoNegrita: Boolean,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    val colors = LocalAppColors.current
    Surface(
        modifier = modifier
            .clip(RoundedCornerShape(12.dp))
            .clickable { onClick() },
        shape = RoundedCornerShape(12.dp),
        color = if (seleccionado) colors.azulContenedor else colors.fondo,
        border = BorderStroke(
            width = if (seleccionado || altoContraste) 1.5.dp else 1.dp,
            color = if (seleccionado) colors.azulVariante else colors.borde
        )
    ) {
        Row(
            modifier = Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.SpaceBetween
        ) {
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    text = titulo,
                    fontSize = 14.sp,
                    fontWeight = FontWeight.Bold,
                    color = colors.textoOscuro
                )
                Text(
                    text = subtitulo,
                    fontSize = 11.sp,
                    fontWeight = if (textoNegrita) FontWeight.Bold else FontWeight.Normal,
                    color = colors.textoSecundario
                )
            }
            if (seleccionado) {
                Icon(
                    imageVector = Icons.Rounded.CheckCircle,
                    contentDescription = null,
                    tint = colors.azulVariante,
                    modifier = Modifier.size(18.dp)
                )
            }
        }
    }
}

@Composable
private fun InterruptorAccesibilidad(
    titulo: String,
    descripcion: String,
    checked: Boolean,
    textoNegrita: Boolean,
    onCheckedChange: (Boolean) -> Unit
) {
    val colors = LocalAppColors.current
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(10.dp))
            .clickable { onCheckedChange(!checked) }
            .padding(vertical = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.SpaceBetween
    ) {
        Column(
            modifier = Modifier
                .weight(1f)
                .padding(end = 12.dp)
        ) {
            Text(
                text = titulo,
                fontSize = 13.sp,
                fontWeight = FontWeight.Bold,
                color = colors.textoOscuro
            )
            Text(
                text = descripcion,
                fontSize = 12.sp,
                fontWeight = if (textoNegrita) FontWeight.Bold else FontWeight.Normal,
                color = colors.textoSecundario
            )
        }
        Switch(
            checked = checked,
            onCheckedChange = onCheckedChange,
            colors = SwitchDefaults.colors(
                checkedThumbColor = Color.White,
                checkedTrackColor = colors.azulVariante
            )
        )
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\components\TarjetaEquipo.kt ====================

package com.example.macmovilcare.ui.components

import androidx.compose.animation.animateContentSize
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.Build
import androidx.compose.material.icons.rounded.DateRange
import androidx.compose.material.icons.rounded.DeleteOutline
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.OrdenTrabajo
import com.example.macmovilcare.ui.theme.*

@Composable
fun TarjetaOrden(
    orden: OrdenTrabajo,
    nombreEquipo: String,
    onClick: () -> Unit,
    onEliminarClick: (() -> Unit)? = null
) {
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal

    val animacionModifier = if (config.reducirMovimiento) {
        Modifier
    } else {
        Modifier.animateContentSize()
    }

    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 5.dp)
            .then(animacionModifier)
            .clip(RoundedCornerShape(14.dp))
            .clickable { onClick() },
        shape = RoundedCornerShape(14.dp),
        border = BorderStroke(
            width = if (config.altoContraste) 1.5.dp else 1.dp,
            color = GrisBorde.copy(alpha = if (config.altoContraste) 1f else 0.75f)
        ),
        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
    ) {
        Column(modifier = Modifier.padding(14.dp)) {
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.weight(1f)
                ) {
                    Box(
                        modifier = Modifier
                            .size(34.dp)
                            .clip(RoundedCornerShape(9.dp))
                            .background(AzulContenedor),
                        contentAlignment = Alignment.Center
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.Build,
                            contentDescription = null,
                            tint = AzulVariante,
                            modifier = Modifier.size(16.dp)
                        )
                    }
                    Spacer(modifier = Modifier.width(10.dp))
                    Column {
                        Text(
                            text = "${strings.ordenLabel} #${orden.id}",
                            fontSize = 15.sp,
                            fontWeight = FontWeight.Bold,
                            color = TextoOscuro
                        )
                        Text(
                            text = nombreEquipo,
                            fontSize = 12.sp,
                            fontWeight = pesoNormal,
                            color = TextoSecundario,
                            maxLines = 2,
                            overflow = TextOverflow.Ellipsis
                        )
                    }
                }

                Spacer(modifier = Modifier.width(6.dp))

                Row(verticalAlignment = Alignment.CenterVertically) {
                    EstadoBadge(estado = orden.estado)
                    if (onEliminarClick != null) {
                        Spacer(modifier = Modifier.width(2.dp))
                        IconButton(
                            onClick = onEliminarClick,
                            modifier = Modifier.size(30.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.DeleteOutline,
                                contentDescription = strings.eliminar,
                                tint = MaterialTheme.colorScheme.error,
                                modifier = Modifier.size(18.dp)
                            )
                        }
                    }
                }
            }

            if (!orden.diagnostico.isNullOrBlank()) {
                Spacer(modifier = Modifier.height(8.dp))
                Text(
                    text = orden.diagnostico,
                    fontSize = 13.sp,
                    fontWeight = pesoNormal,
                    color = TextoOscuro.copy(alpha = 0.9f),
                    maxLines = if (config.escalaTexto.factor > 1.0f) 4 else 2,
                    overflow = TextOverflow.Ellipsis
                )
            }

            Spacer(modifier = Modifier.height(8.dp))
            HorizontalDivider(color = GrisBorde.copy(alpha = 0.5f))
            Spacer(modifier = Modifier.height(6.dp))

            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.SpaceBetween,
                verticalAlignment = Alignment.CenterVertically
            ) {
                Row(
                    verticalAlignment = Alignment.CenterVertically,
                    modifier = Modifier.weight(1f)
                ) {
                    Icon(
                        imageVector = Icons.Rounded.DateRange,
                        contentDescription = null,
                        tint = TextoSecundario,
                        modifier = Modifier.size(13.dp)
                    )
                    Spacer(modifier = Modifier.width(4.dp))
                    Text(
                        text = "${strings.ingresoLabel} ${orden.fechaIngreso}",
                        fontSize = 11.sp,
                        fontWeight = pesoNormal,
                        color = TextoSecundario
                    )
                }

                Text(
                    text = strings.verDetalle,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold,
                    color = AzulVariante
                )
            }
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\screens\CargarEvidenciaScreen.kt ====================

package com.example.macmovilcare.ui.screens

import android.graphics.Bitmap
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.Image
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.unit.dp
import com.example.macmovilcare.ui.components.CampoTextoCustom

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CargarEvidenciaScreen(
    ordenId: String,
    onGuardarEvidencia: (ordenId: String, uri: String, descripcion: String) -> Unit,
    onVolver: () -> Unit
) {
    var descripcion by remember { mutableStateOf("") }
    var imagenBitmap by remember { mutableStateOf<Bitmap?>(null) }
    var imagenUri by remember { mutableStateOf<Uri?>(null) }

    // 1. Captura Real con Cámara
    val cameraLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.TakePicturePreview()
    ) { bitmap: Bitmap? ->
        if (bitmap != null) {
            imagenBitmap = bitmap
            imagenUri = null
        }
    }

    // 2. Selección de Galería
    val galleryLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri: Uri? ->
        if (uri != null) {
            imagenUri = uri
            imagenBitmap = null
        }
    }

    Scaffold(
        topBar = {
            TopAppBar(
                title = { Text("Adjuntar Evidencia Nativa") },
                navigationIcon = {
                    TextButton(onClick = onVolver) {
                        Text("← Volver", color = MaterialTheme.colorScheme.primary)
                    }
                }
            )
        }
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Text(
                text = "Registro de Foto/Evidencia para la Orden #$ordenId",
                style = MaterialTheme.typography.bodyMedium
            )

            Spacer(modifier = Modifier.height(16.dp))

            // Botones nativos duales
            Row(
                modifier = Modifier.fillMaxWidth(),
                horizontalArrangement = Arrangement.spacedBy(8.dp)
            ) {
                OutlinedButton(
                    onClick = { cameraLauncher.launch(null) },
                    modifier = Modifier.weight(1f)
                ) {
                    Text("📷 Tomar Foto")
                }

                OutlinedButton(
                    onClick = { galleryLauncher.launch("image/*") },
                    modifier = Modifier.weight(1f)
                ) {
                    Text("🖼️ Galería")
                }
            }

            // Vista previa de la foto
            imagenBitmap?.let { bmp ->
                Spacer(modifier = Modifier.height(12.dp))
                Image(
                    bitmap = bmp.asImageBitmap(),
                    contentDescription = "Foto capturada",
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(180.dp)
                        .clip(RoundedCornerShape(8.dp))
                        .border(1.dp, MaterialTheme.colorScheme.primary, RoundedCornerShape(8.dp)),
                    contentScale = ContentScale.Crop
                )
            }

            imagenUri?.let { uri ->
                Spacer(modifier = Modifier.height(8.dp))
                Text(
                    text = "Foto de galería: ${uri.lastPathSegment}",
                    style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.primary
                )
            }

            Spacer(modifier = Modifier.height(16.dp))

            CampoTextoCustom(
                valor = descripcion,
                onValueChange = { descripcion = it },
                label = "Descripción de la evidencia técnica",
                singleLine = false,
                minLines = 3
            )

            Spacer(modifier = Modifier.height(24.dp))

            Button(
                onClick = {
                    val identificadorFoto = when {
                        imagenBitmap != null -> "camara_${System.currentTimeMillis()}.jpg"
                        imagenUri != null -> imagenUri.toString()
                        else -> "sin_foto"
                    }
                    onGuardarEvidencia(ordenId, identificadorFoto, descripcion)
                },
                enabled = (imagenBitmap != null || imagenUri != null) && descripcion.isNotBlank(),
                modifier = Modifier.fillMaxWidth()
            ) {
                Text("Guardar Evidencia")
            }
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\screens\CrearSolicitudesScreen.kt ====================

package com.example.macmovilcare.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.rounded.Devices
import androidx.compose.material.icons.rounded.Send
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.SolicitudUiState
import com.example.macmovilcare.ui.components.CampoTextoCustom
import com.example.macmovilcare.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun CrearSolicitudScreen(
    state: SolicitudUiState,
    onEquipoIdChange: (String) -> Unit,
    onDescripcionChange: (String) -> Unit,
    onEnviarSolicitud: () -> Unit,
    onVolver: () -> Unit
) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
    val esAltoContrasteOscuro = config.altoContraste && !colors.esModoClaro
    val textoSobreGradiente = if (esAltoContrasteOscuro && colors.azulVariante.luminance() > 0.5f) {
        Color.Black
    } else {
        Color.White
    }
    val fondoBotonPrincipal = if (esAltoContrasteOscuro) {
        Modifier.background(colors.azulVariante)
    } else {
        Modifier.background(
            brush = Brush.horizontalGradient(
                colors = listOf(colors.azulVariante, colors.topBarFin)
            )
        )
    }

    Scaffold(
        containerColor = GrisFondo,
        topBar = {
            TopAppBar(
                colors = TopAppBarDefaults.topAppBarColors(containerColor = colors.topBarInicio),
                title = {
                    Text(
                        strings.solicitudTitulo,
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        color = colors.topBarTexto
                    )
                },
                navigationIcon = {
                    IconButton(onClick = onVolver) {
                        Icon(
                            Icons.AutoMirrored.Rounded.ArrowBack,
                            contentDescription = strings.volver,
                            tint = colors.topBarTexto
                        )
                    }
                }
            )
        }
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
                .verticalScroll(rememberScrollState())
                .padding(16.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(18.dp),
                border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
            ) {
                Column(modifier = Modifier.padding(18.dp)) {
                    Text(
                        text = strings.solicitudDatosEquipo,
                        fontSize = 16.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextoOscuro
                    )
                    Text(
                        text = strings.solicitudSubtituloEquipo,
                        fontSize = 12.sp,
                        fontWeight = pesoNormal,
                        color = TextoSecundario
                    )

                    Spacer(modifier = Modifier.height(16.dp))

                    CampoTextoCustom(
                        valor = state.equipoId,
                        onValueChange = onEquipoIdChange,
                        label = strings.solicitudEquipoIdLabel,
                        error = state.errores.equipoId,
                        leadingIcon = {
                            Icon(
                                Icons.Rounded.Devices,
                                contentDescription = null,
                                tint = AzulVariante,
                                modifier = Modifier.size(20.dp)
                            )
                        }
                    )

                    Spacer(modifier = Modifier.height(10.dp))

                    CampoTextoCustom(
                        valor = state.descripcionProblema,
                        onValueChange = onDescripcionChange,
                        label = strings.solicitudDescripcionLabel,
                        error = state.errores.descripcionProblema,
                        singleLine = false,
                        minLines = 4
                    )

                    Spacer(modifier = Modifier.height(20.dp))

                    Button(
                        onClick = onEnviarSolicitud,
                        enabled = !state.cargando,
                        shape = RoundedCornerShape(12.dp),
                        contentPadding = PaddingValues(0.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                        modifier = Modifier
                            .fillMaxWidth()
                            .defaultMinSize(minHeight = 46.dp)
                            .clip(RoundedCornerShape(12.dp))
                            .then(fondoBotonPrincipal)
                    ) {
                        if (state.cargando) {
                            CircularProgressIndicator(
                                color = textoSobreGradiente,
                                strokeWidth = 2.dp,
                                modifier = Modifier.size(20.dp)
                            )
                        } else {
                            Icon(
                                Icons.Rounded.Send,
                                contentDescription = null,
                                modifier = Modifier.size(16.dp),
                                tint = textoSobreGradiente
                            )
                            Spacer(modifier = Modifier.width(8.dp))
                            Text(
                                strings.solicitudBtnEnviar,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold,
                                color = textoSobreGradiente
                            )
                        }
                    }
                }
            }

            state.mensajeExito?.let { mensaje ->
                Spacer(modifier = Modifier.height(14.dp))
                Card(
                    shape = RoundedCornerShape(14.dp),
                    colors = CardDefaults.cardColors(containerColor = AzulContenedor),
                    border = BorderStroke(
                        width = if (config.altoContraste) 1.5.dp else 1.dp,
                        color = AzulVariante.copy(alpha = if (config.altoContraste) 1f else 0.6f)
                    ),
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Text(
                        text = mensaje,
                        modifier = Modifier.padding(12.dp),
                        color = TextoOscuro,
                        fontWeight = FontWeight.Medium,
                        fontSize = 13.sp
                    )
                }
            }
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\screens\DetalleOrdenScreen.kt ====================

package com.example.macmovilcare.ui.screens

import android.Manifest
import android.content.Context
import android.content.pm.PackageManager
import android.graphics.Bitmap
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.automirrored.rounded.ReceiptLong
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import coil.compose.AsyncImage
import com.example.macmovilcare.model.EstadoOrden
import com.example.macmovilcare.model.IdiomaApp
import com.example.macmovilcare.model.OrdenTrabajo
import com.example.macmovilcare.model.RolUsuario
import com.example.macmovilcare.ui.components.CampoTextoCustom
import com.example.macmovilcare.ui.components.EstadoBadge
import com.example.macmovilcare.ui.theme.*
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.io.File
import java.io.FileOutputStream
import java.text.NumberFormat
import java.util.Locale

@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
@Composable
fun DetalleOrdenScreen(
    orden: OrdenTrabajo?,
    rolUsuario: RolUsuario = RolUsuario.CLIENTE,
    valorDolar: Double = 950.0,
    urlQrRetiro: String? = null,
    onAprobarCotizacion: () -> Unit,
    onRechazarCotizacion: () -> Unit,
    onResponderComoTecnico: (ordenId: String, comentarios: String, monto: Double, detalleCotizacion: String, uriFoto: String?) -> Unit,
    onCambiarEstadoAdmin: (ordenId: String, nuevoEstado: EstadoOrden) -> Unit = { _, _ -> },
    onEliminarOrdenAdmin: (ordenId: String) -> Unit = {},
    onVolver: () -> Unit
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val esIngles = config.idioma == IdiomaApp.EN
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
    val esAltoContrasteOscuro = config.altoContraste && !colors.esModoClaro
    val textoSobreAcento = if (colors.azulVariante.luminance() > 0.5f) Color.Black else Color.White
    val fondoGradienteBoton = if (esAltoContrasteOscuro) {
        Modifier.background(colors.azulVariante)
    } else {
        Modifier.background(
            brush = Brush.horizontalGradient(
                colors = listOf(colors.azulVariante, colors.topBarFin)
            )
        )
    }
    val textoSobreGradiente = if (esAltoContrasteOscuro) textoSobreAcento else Color.White

    var respuestaTecnica by remember(orden?.id) { mutableStateOf("") }
    var montoTexto by remember(orden?.id) { mutableStateOf("") }
    var detalleCotizacionTexto by remember(orden?.id) { mutableStateOf("") }

    var fotoBitmap by remember(orden?.id) { mutableStateOf<Bitmap?>(null) }
    var fotoUri by remember(orden?.id) { mutableStateOf<Uri?>(null) }
    var guardandoFoto by remember(orden?.id) { mutableStateOf(false) }

    var errorGeneral by remember(orden?.id) { mutableStateOf<String?>(null) }
    var mensajeExitoTecnico by remember(orden?.id) { mutableStateOf<String?>(null) }
    var reintentoQr by remember(orden?.id, urlQrRetiro) { mutableIntStateOf(0) }
    var errorCargaQr by remember(orden?.id, urlQrRetiro, reintentoQr) { mutableStateOf(false) }

    val formatoMoneda = remember {
        NumberFormat.getIntegerInstance(Locale.forLanguageTag("es-CL"))
    }

    val cameraLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.TakePicturePreview()
    ) { bitmap: Bitmap? ->
        if (bitmap != null) {
            fotoBitmap = bitmap
            fotoUri = null
            errorGeneral = null
        }
    }

    val permissionLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.RequestPermission()
    ) { concedido: Boolean ->
        if (concedido) {
            try {
                cameraLauncher.launch(null)
            } catch (_: Exception) {
                errorGeneral = if (esIngles) {
                    "Could not start the camera on this device."
                } else {
                    "No se pudo iniciar la cámara en este equipo."
                }
            }
        } else {
            errorGeneral = if (esIngles) {
                "Camera permission is required to take photos."
            } else {
                "Debes autorizar el permiso de la cámara para tomar fotos."
            }
        }
    }

    val galleryLauncher = rememberLauncherForActivityResult(
        contract = ActivityResultContracts.GetContent()
    ) { uri: Uri? ->
        if (uri != null) {
            fotoUri = uri
            fotoBitmap = null
            errorGeneral = null
        }
    }

    fun abrirCamaraConPermiso() {
        val permiso = Manifest.permission.CAMERA
        val tienePermiso = ContextCompat.checkSelfPermission(context, permiso) == PackageManager.PERMISSION_GRANTED
        if (tienePermiso) {
            try {
                cameraLauncher.launch(null)
            } catch (_: Exception) {
                errorGeneral = if (esIngles) {
                    "Could not open the camera."
                } else {
                    "No se pudo abrir la cámara."
                }
            }
        } else {
            permissionLauncher.launch(permiso)
        }
    }

    Scaffold(
        containerColor = GrisFondo,
        topBar = {
            TopAppBar(
                colors = TopAppBarDefaults.topAppBarColors(containerColor = colors.topBarInicio),
                title = {
                    Text(
                        text = if (orden != null) "${strings.ordenLabel} #${orden.id}" else strings.detalleOrdenDefault,
                        fontSize = 18.sp,
                        fontWeight = FontWeight.Bold,
                        color = colors.topBarTexto
                    )
                },
                navigationIcon = {
                    IconButton(onClick = onVolver) {
                        Icon(
                            Icons.AutoMirrored.Rounded.ArrowBack,
                            contentDescription = strings.volver,
                            tint = colors.topBarTexto
                        )
                    }
                }
            )
        }
    ) { innerPadding ->
        if (orden == null) {
            Box(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(innerPadding),
                contentAlignment = Alignment.Center
            ) {
                CircularProgressIndicator(color = AzulVariante)
            }
        } else {
            Column(
                modifier = Modifier
                    .fillMaxSize()
                    .padding(innerPadding)
                    .padding(16.dp)
                    .verticalScroll(rememberScrollState()),
                verticalArrangement = Arrangement.spacedBy(12.dp)
            ) {
                // Tarjeta principal de la Orden
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(16.dp),
                    border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                    colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                ) {
                    Column(modifier = Modifier.padding(16.dp)) {
                        Row(
                            modifier = Modifier.fillMaxWidth(),
                            horizontalArrangement = Arrangement.SpaceBetween,
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Column(modifier = Modifier.weight(1f)) {
                                Text(
                                    text = "${strings.equipoLabel} #${orden.equipoId}",
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                                Text(
                                    text = "${strings.ingresoLabel} ${orden.fechaIngreso}",
                                    fontSize = 12.sp,
                                    fontWeight = pesoNormal,
                                    color = TextoSecundario
                                )
                            }
                            Spacer(modifier = Modifier.width(8.dp))
                            EstadoBadge(estado = orden.estado)
                        }

                        Spacer(modifier = Modifier.height(12.dp))
                        HorizontalDivider(color = GrisBorde.copy(alpha = 0.6f))
                        Spacer(modifier = Modifier.height(10.dp))

                        Text(
                            text = strings.diagnosticoYComentarios,
                            fontSize = 12.sp,
                            fontWeight = FontWeight.Bold,
                            color = TextoSecundario
                        )
                        Spacer(modifier = Modifier.height(4.dp))
                        Text(
                            text = orden.diagnostico ?: strings.pendienteRevisionTecnica,
                            fontSize = 14.sp,
                            fontWeight = pesoNormal,
                            color = TextoOscuro
                        )
                    }
                }

                // Confirmación persistente tras enviar la cotización (visible aunque cambie el estado)
                if (rolUsuario == RolUsuario.TECNICO && mensajeExitoTecnico != null) {
                    Surface(
                        shape = RoundedCornerShape(14.dp),
                        color = colors.estadoVerdeFondo,
                        border = BorderStroke(
                            width = if (config.altoContraste) 1.5.dp else 1.dp,
                            color = colors.estadoVerde
                        ),
                        modifier = Modifier.fillMaxWidth()
                    ) {
                        Row(
                            modifier = Modifier.padding(14.dp),
                            verticalAlignment = Alignment.CenterVertically
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.CheckCircle,
                                contentDescription = null,
                                tint = colors.estadoVerde,
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(modifier = Modifier.width(10.dp))
                            Text(
                                text = mensajeExitoTecnico.orEmpty(),
                                color = colors.textoOscuro,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold
                            )
                        }
                    }
                }

                // TARJETA QR EN TIEMPO REAL (exclusiva del CLIENTE)
                if (rolUsuario == RolUsuario.CLIENTE && urlQrRetiro != null && (
                            orden.estado == EstadoOrden.APROBADO ||
                                    orden.estado == EstadoOrden.EN_REPARACION ||
                                    orden.estado == EstadoOrden.LISTO_PARA_ENTREGA ||
                                    orden.estado == EstadoOrden.ENTREGADO
                            )
                ) {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(1.5.dp, AzulVariante),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(18.dp),
                            horizontalAlignment = Alignment.CenterHorizontally
                        ) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(
                                    imageVector = Icons.Rounded.QrCode2,
                                    contentDescription = null,
                                    tint = colors.acentoBrillante,
                                    modifier = Modifier.size(22.dp)
                                )
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    text = strings.paseDigitalQrTitulo,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = colors.acentoBrillante
                                )
                            }

                            Spacer(modifier = Modifier.height(6.dp))

                            Text(
                                text = if (orden.estado == EstadoOrden.ENTREGADO) {
                                    strings.qrRetiradoExito
                                } else {
                                    strings.qrPresentarEnTaller
                                },
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario,
                                textAlign = TextAlign.Center
                            )

                            Spacer(modifier = Modifier.height(14.dp))

                            Surface(
                                shape = RoundedCornerShape(14.dp),
                                color = Color.White,
                                border = BorderStroke(1.dp, GrisBorde),
                                modifier = Modifier.size(200.dp)
                            ) {
                                if (errorCargaQr) {
                                    Column(
                                        modifier = Modifier
                                            .fillMaxSize()
                                            .padding(14.dp),
                                        verticalArrangement = Arrangement.Center,
                                        horizontalAlignment = Alignment.CenterHorizontally
                                    ) {
                                        Icon(
                                            imageVector = Icons.Rounded.CloudOff,
                                            contentDescription = null,
                                            tint = Color(0xFF475569),
                                            modifier = Modifier.size(34.dp)
                                        )
                                        Spacer(modifier = Modifier.height(6.dp))
                                        Text(
                                            text = if (esIngles) {
                                                "Could not load QR code. Check connection."
                                            } else {
                                                "No se pudo cargar el QR. Revisa tu conexión."
                                            },
                                            fontSize = 11.sp,
                                            color = Color(0xFF334155),
                                            textAlign = TextAlign.Center
                                        )
                                        TextButton(onClick = { reintentoQr++ }) {
                                            Text(
                                                text = if (esIngles) "Retry" else "Reintentar",
                                                fontSize = 12.sp,
                                                fontWeight = FontWeight.Bold,
                                                color = Color(0xFF0F766E)
                                            )
                                        }
                                    }
                                } else {
                                    key(reintentoQr) {
                                        AsyncImage(
                                            model = urlQrRetiro,
                                            contentDescription = "QR #${orden.id}",
                                            contentScale = ContentScale.Fit,
                                            onError = { errorCargaQr = true },
                                            modifier = Modifier
                                                .fillMaxSize()
                                                .padding(10.dp)
                                        )
                                    }
                                }
                            }

                            Spacer(modifier = Modifier.height(10.dp))

                            Text(
                                text = "${strings.ordenLabel.uppercase()} #${orden.id} · ${strings.qrSincronizadoNube}",
                                fontSize = 11.sp,
                                fontWeight = FontWeight.Bold,
                                color = AzulVariante
                            )
                        }
                    }
                }

                // Vista Técnico: Elaborar Cotización
                if (rolUsuario == RolUsuario.TECNICO && (orden.estado == EstadoOrden.INGRESADO || orden.estado == EstadoOrden.EN_DIAGNOSTICO)) {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(1.dp, AzulVariante.copy(alpha = 0.65f)),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(modifier = Modifier.padding(16.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(Icons.Rounded.Build, contentDescription = null, tint = AzulVariante, modifier = Modifier.size(19.dp))
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    strings.elaborarCotizacionTitulo,
                                    fontSize = 15.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                            }
                            Text(
                                strings.elaborarCotizacionSubtitulo,
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario
                            )

                            Spacer(modifier = Modifier.height(12.dp))

                            CampoTextoCustom(
                                valor = respuestaTecnica,
                                onValueChange = {
                                    respuestaTecnica = it
                                    errorGeneral = null
                                },
                                label = strings.labelDiagnosticoTecnico,
                                singleLine = false,
                                minLines = 2
                            )

                            Spacer(modifier = Modifier.height(10.dp))

                            OutlinedTextField(
                                value = montoTexto,
                                onValueChange = {
                                    montoTexto = it
                                    errorGeneral = null
                                },
                                label = { Text(strings.labelMontoCotizacion, fontSize = 13.sp) },
                                textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                                placeholder = { Text("Ej: 89000", fontSize = 13.sp) },
                                leadingIcon = {
                                    Icon(
                                        Icons.Rounded.AttachMoney,
                                        contentDescription = null,
                                        tint = AzulVariante,
                                        modifier = Modifier.size(20.dp)
                                    )
                                },
                                singleLine = true,
                                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                                shape = RoundedCornerShape(12.dp),
                                colors = OutlinedTextFieldDefaults.colors(
                                    focusedBorderColor = AzulVariante,
                                    unfocusedBorderColor = GrisBorde,
                                    focusedLabelColor = AzulVariante,
                                    unfocusedLabelColor = TextoSecundario,
                                    focusedContainerColor = colors.inputFondo,
                                    unfocusedContainerColor = colors.inputFondo,
                                    errorContainerColor = colors.inputFondo,
                                    cursorColor = AzulVariante
                                ),
                                modifier = Modifier.fillMaxWidth()
                            )

                            val montoNumPreview = parsearMontoClp(montoTexto) ?: 0.0
                            val enDolaresPreview = if (valorDolar > 0) montoNumPreview / valorDolar else 0.0
                            Spacer(modifier = Modifier.height(6.dp))
                            Surface(
                                shape = RoundedCornerShape(9.dp),
                                color = AzulContenedor,
                                modifier = Modifier.fillMaxWidth()
                            ) {
                                Text(
                                    text = "${strings.dolarHoy} $${valorDolar.toInt()} CLP  ·  ${strings.equivalenteUsd} US$ ${String.format(Locale.US, "%.2f", enDolaresPreview)}",
                                    fontSize = 12.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = colors.acentoBrillante,
                                    modifier = Modifier.padding(horizontal = 12.dp, vertical = 7.dp)
                                )
                            }

                            Spacer(modifier = Modifier.height(10.dp))

                            CampoTextoCustom(
                                valor = detalleCotizacionTexto,
                                onValueChange = {
                                    detalleCotizacionTexto = it
                                    errorGeneral = null
                                },
                                label = strings.labelDetalleRepuestos,
                                singleLine = false,
                                minLines = 2
                            )

                            Spacer(modifier = Modifier.height(12.dp))

                            Text(
                                strings.evidenciaFotografica,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextoSecundario
                            )
                            Spacer(modifier = Modifier.height(6.dp))

                            Row(
                                modifier = Modifier.fillMaxWidth(),
                                horizontalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                OutlinedButton(
                                    onClick = { abrirCamaraConPermiso() },
                                    enabled = !guardandoFoto,
                                    shape = RoundedCornerShape(10.dp),
                                    border = BorderStroke(1.dp, GrisBorde),
                                    colors = ButtonDefaults.outlinedButtonColors(containerColor = colors.inputFondo),
                                    modifier = Modifier
                                        .weight(1f)
                                        .defaultMinSize(minHeight = 40.dp)
                                ) {
                                    Icon(Icons.Rounded.CameraAlt, contentDescription = null, modifier = Modifier.size(16.dp), tint = TextoOscuro)
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(strings.btnCamara, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = TextoOscuro)
                                }

                                OutlinedButton(
                                    onClick = { galleryLauncher.launch("image/*") },
                                    enabled = !guardandoFoto,
                                    shape = RoundedCornerShape(10.dp),
                                    border = BorderStroke(1.dp, GrisBorde),
                                    colors = ButtonDefaults.outlinedButtonColors(containerColor = colors.inputFondo),
                                    modifier = Modifier
                                        .weight(1f)
                                        .defaultMinSize(minHeight = 40.dp)
                                ) {
                                    Icon(Icons.Rounded.PhotoLibrary, contentDescription = null, modifier = Modifier.size(16.dp), tint = TextoOscuro)
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(strings.btnGaleria, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = TextoOscuro)
                                }
                            }

                            fotoBitmap?.let { bmp ->
                                Spacer(modifier = Modifier.height(10.dp))
                                Box(modifier = Modifier.fillMaxWidth()) {
                                    Image(
                                        bitmap = bmp.asImageBitmap(),
                                        contentDescription = strings.evidenciaFotografica,
                                        modifier = Modifier
                                            .fillMaxWidth()
                                            .height(170.dp)
                                            .clip(RoundedCornerShape(12.dp))
                                            .border(1.dp, GrisBorde, RoundedCornerShape(12.dp)),
                                        contentScale = ContentScale.Crop
                                    )
                                    BotonQuitarFoto(
                                        descripcion = if (esIngles) "Remove photo" else "Quitar foto",
                                        onClick = {
                                            fotoBitmap = null
                                            errorGeneral = null
                                        },
                                        modifier = Modifier
                                            .align(Alignment.TopEnd)
                                            .padding(8.dp)
                                    )
                                }
                            }

                            fotoUri?.let { uri ->
                                Spacer(modifier = Modifier.height(10.dp))
                                EvidenciaImagen(
                                    model = uri,
                                    descripcion = strings.evidenciaFotografica,
                                    esIngles = esIngles,
                                    onQuitar = {
                                        fotoUri = null
                                        errorGeneral = null
                                    }
                                )
                                Spacer(modifier = Modifier.height(4.dp))
                                Text(
                                    text = "${strings.archivoAdjunto} ${uri.lastPathSegment ?: uri.toString()}",
                                    fontSize = 12.sp,
                                    color = AzulVariante
                                )
                            }

                            errorGeneral?.let {
                                Spacer(modifier = Modifier.height(6.dp))
                                Text(it, color = MaterialTheme.colorScheme.error, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                            }

                            Spacer(modifier = Modifier.height(16.dp))

                            Button(
                                onClick = {
                                    val montoNum = parsearMontoClp(montoTexto)
                                    if (respuestaTecnica.isBlank() || detalleCotizacionTexto.isBlank() || montoNum == null) {
                                        errorGeneral = strings.errorCamposCotizacion
                                        return@Button
                                    }

                                    scope.launch {
                                        guardandoFoto = true
                                        val bmpActual = fotoBitmap
                                        val uriActual = fotoUri
                                        val hayFoto = bmpActual != null || uriActual != null
                                        val fotoReferencia = if (hayFoto) {
                                            withContext(Dispatchers.IO) {
                                                guardarEvidenciaEnArchivos(context, orden.id, bmpActual, uriActual)
                                            }
                                        } else {
                                            null
                                        }
                                        guardandoFoto = false

                                        if (hayFoto && fotoReferencia == null) {
                                            errorGeneral = if (esIngles) {
                                                "Could not save the selected photo. Try again or remove it."
                                            } else {
                                                "No se pudo guardar la foto seleccionada. Intenta nuevamente o quítala."
                                            }
                                            return@launch
                                        }

                                        onResponderComoTecnico(
                                            orden.id,
                                            respuestaTecnica,
                                            montoNum,
                                            detalleCotizacionTexto,
                                            fotoReferencia
                                        )
                                        fotoBitmap = null
                                        fotoUri = null
                                        mensajeExitoTecnico = strings.exitoCotizacionEnviada
                                    }
                                },
                                enabled = !guardandoFoto,
                                shape = RoundedCornerShape(12.dp),
                                contentPadding = PaddingValues(0.dp),
                                colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .defaultMinSize(minHeight = 46.dp)
                                    .clip(RoundedCornerShape(12.dp))
                                    .then(fondoGradienteBoton)
                            ) {
                                if (guardandoFoto) {
                                    CircularProgressIndicator(
                                        color = textoSobreGradiente,
                                        strokeWidth = 2.dp,
                                        modifier = Modifier.size(20.dp)
                                    )
                                } else {
                                    Text(
                                        strings.btnEnviarCotizacion,
                                        fontSize = 14.sp,
                                        fontWeight = FontWeight.Bold,
                                        color = textoSobreGradiente
                                    )
                                }
                            }
                        }
                    }
                }

                // Vista Técnico: Avanzar estado tras aprobación del cliente
                if (rolUsuario == RolUsuario.TECNICO && (
                            orden.estado == EstadoOrden.APROBADO ||
                                    orden.estado == EstadoOrden.EN_REPARACION
                            )
                ) {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, AzulVariante.copy(alpha = 0.7f)),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(
                            modifier = Modifier.padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(10.dp)
                        ) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(
                                    imageVector = Icons.Rounded.Engineering,
                                    contentDescription = null,
                                    tint = AzulVariante,
                                    modifier = Modifier.size(20.dp)
                                )
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    text = if (esIngles) "Repair Progress" else "Avance de Reparación",
                                    fontSize = 15.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                            }
                            Text(
                                text = if (esIngles) {
                                    "Update the workshop progress so the client knows when to pick up the device."
                                } else {
                                    "Actualiza el avance del taller para avisar al cliente cuándo puede retirar el equipo."
                                },
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario
                            )

                            if (orden.estado == EstadoOrden.APROBADO) {
                                Button(
                                    onClick = { onCambiarEstadoAdmin(orden.id, EstadoOrden.EN_REPARACION) },
                                    shape = RoundedCornerShape(10.dp),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = AzulVariante,
                                        contentColor = textoSobreAcento
                                    ),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 42.dp)
                                ) {
                                    Icon(Icons.Rounded.PlayArrow, contentDescription = null, modifier = Modifier.size(18.dp))
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(
                                        text = if (esIngles) "Start Repair" else "Iniciar Reparación",
                                        fontSize = 13.sp,
                                        fontWeight = FontWeight.Bold
                                    )
                                }

                                OutlinedButton(
                                    onClick = { onCambiarEstadoAdmin(orden.id, EstadoOrden.LISTO_PARA_ENTREGA) },
                                    shape = RoundedCornerShape(10.dp),
                                    border = BorderStroke(1.dp, GrisBorde),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 42.dp)
                                ) {
                                    Icon(Icons.Rounded.TaskAlt, contentDescription = null, modifier = Modifier.size(17.dp), tint = TextoOscuro)
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(
                                        text = if (esIngles) "Mark Ready for Pickup" else "Marcar Listo para Entrega",
                                        fontSize = 13.sp,
                                        fontWeight = FontWeight.SemiBold,
                                        color = TextoOscuro
                                    )
                                }
                            } else {
                                Button(
                                    onClick = { onCambiarEstadoAdmin(orden.id, EstadoOrden.LISTO_PARA_ENTREGA) },
                                    shape = RoundedCornerShape(10.dp),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = AzulVariante,
                                        contentColor = textoSobreAcento
                                    ),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 42.dp)
                                ) {
                                    Icon(Icons.Rounded.TaskAlt, contentDescription = null, modifier = Modifier.size(18.dp))
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(
                                        text = if (esIngles) "Mark Ready for Pickup" else "Marcar Listo para Entrega",
                                        fontSize = 13.sp,
                                        fontWeight = FontWeight.Bold
                                    )
                                }
                            }
                        }
                    }
                }

                // Cotización y botones Aprobar / Rechazar del Cliente
                orden.cotizacion?.let { cotizacion ->
                    val montoFormateado = formatoMoneda.format(cotizacion.montoTotal)
                    val montoEnUsd = if (valorDolar > 0) cotizacion.montoTotal / valorDolar else 0.0
                    val estadoAutorizacionTraducido = when (cotizacion.estadoAutorizacion.uppercase(Locale.ROOT)) {
                        "PENDIENTE" -> if (esIngles) "PENDING" else "PENDIENTE"
                        "APROBADO" -> if (esIngles) "APPROVED" else "APROBADO"
                        "RECHAZADO" -> if (esIngles) "REJECTED" else "RECHAZADO"
                        else -> cotizacion.estadoAutorizacion
                    }

                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(modifier = Modifier.padding(16.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(Icons.AutoMirrored.Rounded.ReceiptLong, contentDescription = null, tint = AzulVariante, modifier = Modifier.size(19.dp))
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    strings.presupuestoReparacionTitulo,
                                    fontSize = 15.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                            }

                            Spacer(modifier = Modifier.height(10.dp))

                            Text(
                                text = "$$montoFormateado CLP",
                                fontSize = 20.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.acentoBrillante
                            )
                            Text(
                                text = "${strings.referenciaUsd} US$ ${String.format(Locale.US, "%.2f", montoEnUsd)} (${strings.dolarHoy} $${valorDolar.toInt()} CLP)",
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario
                            )

                            Spacer(modifier = Modifier.height(8.dp))
                            Text(
                                text = cotizacion.detalleServicios,
                                fontSize = 14.sp,
                                fontWeight = pesoNormal,
                                color = TextoOscuro
                            )

                            Spacer(modifier = Modifier.height(8.dp))
                            Text(
                                text = "${strings.autorizacionLabel} $estadoAutorizacionTraducido",
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextoSecundario
                            )

                            if (rolUsuario == RolUsuario.CLIENTE && cotizacion.estadoAutorizacion == "PENDIENTE") {
                                Spacer(modifier = Modifier.height(12.dp))
                                Row(
                                    modifier = Modifier.fillMaxWidth(),
                                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                                ) {
                                    Button(
                                        onClick = onAprobarCotizacion,
                                        shape = RoundedCornerShape(10.dp),
                                        colors = ButtonDefaults.buttonColors(
                                            containerColor = AzulVariante,
                                            contentColor = textoSobreAcento
                                        ),
                                        modifier = Modifier
                                            .weight(1.2f)
                                            .defaultMinSize(minHeight = 42.dp)
                                    ) {
                                        Icon(Icons.Rounded.CheckCircle, contentDescription = null, modifier = Modifier.size(16.dp))
                                        Spacer(modifier = Modifier.width(6.dp))
                                        Text(strings.btnAprobarYGenerarQr, fontSize = 12.sp, fontWeight = FontWeight.Bold)
                                    }
                                    OutlinedButton(
                                        onClick = onRechazarCotizacion,
                                        shape = RoundedCornerShape(10.dp),
                                        border = BorderStroke(1.dp, GrisBorde),
                                        modifier = Modifier
                                            .weight(0.8f)
                                            .defaultMinSize(minHeight = 42.dp)
                                    ) {
                                        Text(strings.btnRechazar, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, color = TextoOscuro)
                                    }
                                }
                            } else if (rolUsuario != RolUsuario.CLIENTE) {
                                Spacer(modifier = Modifier.height(6.dp))
                                Text(
                                    text = strings.soloClientePuedeAutorizar,
                                    fontSize = 12.sp,
                                    fontWeight = pesoNormal,
                                    color = TextoSecundario
                                )
                            }
                        }
                    }
                }

                // Evidencias fotográficas adjuntas a la orden
                if (orden.evidencias.isNotEmpty()) {
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(
                            modifier = Modifier.padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(12.dp)
                        ) {
                            Text(
                                text = strings.evidenciaFotografica,
                                fontSize = 15.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextoOscuro
                            )
                            orden.evidencias.forEach { ev ->
                                Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                    EvidenciaImagen(
                                        model = ev.urlImagenOPathLocal,
                                        descripcion = ev.descripcion,
                                        esIngles = esIngles
                                    )
                                    Text(
                                        text = "${ev.descripcion} · ${ev.fechaRegistro}",
                                        fontSize = 12.sp,
                                        fontWeight = pesoNormal,
                                        color = TextoSecundario
                                    )
                                }
                            }
                        }
                    }
                }

                if (rolUsuario == RolUsuario.ADMINISTRADOR) {
                    var menuEstadosExpandido by remember(orden.id) { mutableStateOf(false) }
                    var confirmarBorradoDetalle by remember(orden.id) { mutableStateOf(false) }

                    if (confirmarBorradoDetalle) {
                        AlertDialog(
                            onDismissRequest = { confirmarBorradoDetalle = false },
                            containerColor = GrisSuperficie,
                            shape = RoundedCornerShape(18.dp),
                            title = {
                                Text(
                                    "${strings.eliminarOrdenTitulo} #${orden.id}",
                                    fontSize = 17.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                            },
                            text = {
                                Text(
                                    strings.confirmarEliminarDetalleMsg,
                                    fontSize = 13.sp,
                                    fontWeight = pesoNormal,
                                    color = TextoSecundario
                                )
                            },
                            confirmButton = {
                                Button(
                                    onClick = {
                                        confirmarBorradoDetalle = false
                                        onEliminarOrdenAdmin(orden.id)
                                        onVolver()
                                    },
                                    shape = RoundedCornerShape(10.dp),
                                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.error)
                                ) {
                                    Text(strings.btnSiEliminar, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                                }
                            },
                            dismissButton = {
                                TextButton(onClick = { confirmarBorradoDetalle = false }) {
                                    Text(strings.cancelar, fontSize = 13.sp, color = TextoSecundario)
                                }
                            }
                        )
                    }

                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(modifier = Modifier.padding(16.dp)) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(Icons.Rounded.AdminPanelSettings, contentDescription = null, tint = AzulVariante, modifier = Modifier.size(19.dp))
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    strings.controlAdminTitulo,
                                    fontSize = 15.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                            }
                            Text(
                                text = strings.controlAdminSubtitulo,
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario
                            )

                            Spacer(modifier = Modifier.height(12.dp))

                            Box(modifier = Modifier.fillMaxWidth()) {
                                OutlinedButton(
                                    onClick = { menuEstadosExpandido = true },
                                    shape = RoundedCornerShape(10.dp),
                                    border = BorderStroke(1.dp, AzulVariante.copy(alpha = 0.7f)),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 42.dp)
                                ) {
                                    Text(
                                        "${strings.estadoActualLabel} ${strings.nombreEstado(orden.estado, esIngles)}",
                                        fontSize = 13.sp,
                                        fontWeight = FontWeight.Bold,
                                        color = colors.acentoBrillante
                                    )
                                }

                                DropdownMenu(
                                    expanded = menuEstadosExpandido,
                                    onDismissRequest = { menuEstadosExpandido = false }
                                ) {
                                    EstadoOrden.values().forEach { estadoOpcion ->
                                        DropdownMenuItem(
                                            text = {
                                                Text(
                                                    strings.nombreEstado(estadoOpcion, esIngles),
                                                    fontSize = 13.sp
                                                )
                                            },
                                            onClick = {
                                                menuEstadosExpandido = false
                                                onCambiarEstadoAdmin(orden.id, estadoOpcion)
                                            }
                                        )
                                    }
                                }
                            }

                            Spacer(modifier = Modifier.height(8.dp))

                            OutlinedButton(
                                onClick = { confirmarBorradoDetalle = true },
                                shape = RoundedCornerShape(10.dp),
                                border = BorderStroke(1.dp, MaterialTheme.colorScheme.error.copy(alpha = 0.7f)),
                                colors = ButtonDefaults.outlinedButtonColors(contentColor = MaterialTheme.colorScheme.error),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .defaultMinSize(minHeight = 42.dp)
                            ) {
                                Icon(Icons.Rounded.DeleteOutline, contentDescription = null, modifier = Modifier.size(17.dp))
                                Spacer(modifier = Modifier.width(6.dp))
                                Text(strings.btnEliminarOrdenYEstado, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                            }
                        }
                    }
                }

                if (rolUsuario == RolUsuario.RECEPCIONISTA) {
                    val estadosMesa = listOf(
                        EstadoOrden.INGRESADO,
                        EstadoOrden.EN_DIAGNOSTICO,
                        EstadoOrden.LISTO_PARA_ENTREGA,
                        EstadoOrden.ENTREGADO
                    )
                    Card(
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp),
                        border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
                    ) {
                        Column(
                            modifier = Modifier.padding(16.dp),
                            verticalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(
                                    imageVector = Icons.Rounded.SupportAgent,
                                    contentDescription = null,
                                    tint = AzulVariante,
                                    modifier = Modifier.size(19.dp)
                                )
                                Spacer(modifier = Modifier.width(8.dp))
                                Text(
                                    text = strings.controlRecepcionistaTitulo,
                                    fontWeight = FontWeight.Bold,
                                    fontSize = 15.sp,
                                    color = TextoOscuro
                                )
                            }
                            Text(
                                text = strings.controlRecepcionistaSubtitulo,
                                fontSize = 12.sp,
                                fontWeight = pesoNormal,
                                color = TextoSecundario
                            )
                            FlowRow(
                                horizontalArrangement = Arrangement.spacedBy(8.dp),
                                verticalArrangement = Arrangement.spacedBy(8.dp)
                            ) {
                                estadosMesa.forEach { estadoOpcion ->
                                    val activo = orden.estado == estadoOpcion
                                    FilterChip(
                                        selected = activo,
                                        onClick = { onCambiarEstadoAdmin(orden.id, estadoOpcion) },
                                        shape = RoundedCornerShape(50),
                                        colors = FilterChipDefaults.filterChipColors(
                                            containerColor = GrisFondo,
                                            labelColor = TextoSecundario,
                                            selectedContainerColor = AzulContenedor,
                                            selectedLabelColor = colors.acentoBrillante
                                        ),
                                        border = FilterChipDefaults.filterChipBorder(
                                            enabled = true,
                                            selected = activo,
                                            borderColor = GrisBorde,
                                            selectedBorderColor = AzulVariante
                                        ),
                                        label = {
                                            Text(
                                                text = strings.nombreEstado(estadoOpcion, esIngles),
                                                fontSize = 11.sp,
                                                fontWeight = if (activo || config.textoNegrita) FontWeight.Bold else FontWeight.Medium
                                            )
                                        }
                                    )
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun EvidenciaImagen(
    model: Any,
    descripcion: String,
    esIngles: Boolean,
    onQuitar: (() -> Unit)? = null
) {
    val colors = LocalAppColors.current
    var errorCarga by remember(model) { mutableStateOf(false) }

    Box(modifier = Modifier.fillMaxWidth()) {
        if (errorCarga) {
            Surface(
                shape = RoundedCornerShape(12.dp),
                color = colors.inputFondo,
                border = BorderStroke(1.dp, colors.borde),
                modifier = Modifier
                    .fillMaxWidth()
                    .height(140.dp)
            ) {
                Column(
                    modifier = Modifier.fillMaxSize(),
                    verticalArrangement = Arrangement.Center,
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Icon(
                        imageVector = Icons.Rounded.BrokenImage,
                        contentDescription = null,
                        tint = colors.textoSecundario,
                        modifier = Modifier.size(30.dp)
                    )
                    Spacer(modifier = Modifier.height(6.dp))
                    Text(
                        text = if (esIngles) "Image unavailable" else "Imagen no disponible",
                        fontSize = 12.sp,
                        color = colors.textoSecundario
                    )
                }
            }
        } else {
            AsyncImage(
                model = model,
                contentDescription = descripcion,
                contentScale = ContentScale.Crop,
                onError = { errorCarga = true },
                modifier = Modifier
                    .fillMaxWidth()
                    .height(170.dp)
                    .clip(RoundedCornerShape(12.dp))
                    .border(1.dp, GrisBorde, RoundedCornerShape(12.dp))
            )
        }

        onQuitar?.let { quitar ->
            BotonQuitarFoto(
                descripcion = if (esIngles) "Remove photo" else "Quitar foto",
                onClick = quitar,
                modifier = Modifier
                    .align(Alignment.TopEnd)
                    .padding(8.dp)
            )
        }
    }
}

@Composable
private fun BotonQuitarFoto(
    descripcion: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier
) {
    Surface(
        shape = CircleShape,
        color = Color.Black.copy(alpha = 0.7f),
        modifier = modifier.size(30.dp)
    ) {
        IconButton(onClick = onClick) {
            Icon(
                imageVector = Icons.Rounded.Close,
                contentDescription = descripcion,
                tint = Color.White,
                modifier = Modifier.size(16.dp)
            )
        }
    }
}

private fun parsearMontoClp(texto: String): Double? {
    val limpio = texto
        .replace("$", "")
        .replace(Regex("\\s+"), "")
        .replace(".", "")
        .replace(",", "")
        .trim()
    if (limpio.isEmpty() || !limpio.all { it.isDigit() }) return null
    return limpio.toDoubleOrNull()?.takeIf { it > 0.0 }
}

private fun guardarEvidenciaEnArchivos(
    context: Context,
    ordenId: String,
    bitmap: Bitmap?,
    uri: Uri?
): String? {
    return try {
        val dir = File(context.filesDir, "evidencias").apply {
            if (!exists()) mkdirs()
        }
        val idSeguro = ordenId.replace(Regex("[^A-Za-z0-9_-]"), "_")
        val extension = when {
            bitmap != null -> "jpg"
            uri != null -> when (context.contentResolver.getType(uri)?.lowercase(Locale.ROOT)) {
                "image/png" -> "png"
                "image/webp" -> "webp"
                else -> "jpg"
            }
            else -> return null
        }
        val archivo = File(dir, "evidencia_${idSeguro}_${System.currentTimeMillis()}.$extension")

        when {
            bitmap != null -> {
                FileOutputStream(archivo).use { out ->
                    if (!bitmap.compress(Bitmap.CompressFormat.JPEG, 85, out)) {
                        return null
                    }
                }
            }
            uri != null -> {
                val input = context.contentResolver.openInputStream(uri) ?: return null
                input.use { stream ->
                    FileOutputStream(archivo).use { out ->
                        stream.copyTo(out)
                    }
                }
            }
        }

        if (!archivo.exists() || archivo.length() == 0L) {
            archivo.delete()
            null
        } else {
            Uri.fromFile(archivo).toString()
        }
    } catch (e: Exception) {
        e.printStackTrace()
        null
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\screens\HomeScreen.kt ====================

package com.example.macmovilcare.ui.screens

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.expandVertically
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.shrinkVertically
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ExitToApp
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.*
import com.example.macmovilcare.ui.components.EscanerQrDialog
import com.example.macmovilcare.ui.components.PanelConfiguracionDialog
import com.example.macmovilcare.ui.components.TarjetaOrden
import com.example.macmovilcare.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun HomeScreen(
    ordenes: List<OrdenTrabajo>,
    rolUsuario: RolUsuario = RolUsuario.CLIENTE,
    nombreUsuario: String = "Usuario",
    esPantallaAncha: Boolean = false,
    mensajeNotificacion: String? = null,
    resultadoEscaneoQr: String? = null,
    configActual: ConfiguracionApp = ConfiguracionApp(),
    onCambiarRol: (RolUsuario) -> Unit = {},
    onEditarPerfilClick: () -> Unit = {},
    onCambiarIdioma: (IdiomaApp) -> Unit = {},
    onCambiarTema: (TemaApariencia) -> Unit = {},
    onCambiarEscalaTexto: (EscalaTexto) -> Unit = {},
    onToggleTextoNegrita: (Boolean) -> Unit = {},
    onToggleAltoContraste: (Boolean) -> Unit = {},
    onCambiarFiltroDaltonismo: (FiltroDaltonismo) -> Unit = {},
    onToggleIndicadoresReforzados: (Boolean) -> Unit = {},
    onToggleReducirMovimiento: (Boolean) -> Unit = {},
    onRestaurarConfigDefecto: () -> Unit = {},
    onDescartarNotificacion: () -> Unit = {},
    onQrEscaneadoPorTecnico: (String) -> Unit = {},
    onLimpiarResultadoQr: () -> Unit = {},
    onOrdenClick: (String) -> Unit,
    onNuevaSolicitudClick: () -> Unit,
    onEliminarOrden: (String) -> Unit = {},
    onCerrarSesion: () -> Unit
) {
    val colors = LocalAppColors.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (configActual.textoNegrita) FontWeight.Bold else FontWeight.Normal

    var ordenAEliminar by remember { mutableStateOf<OrdenTrabajo?>(null) }
    var filtroEstadoAdmin by remember { mutableStateOf<EstadoOrden?>(null) }
    var mostrarEscanerQr by remember { mutableStateOf(false) }
    var mostrarPanelPerfil by remember { mutableStateOf(false) }

    if (mostrarPanelPerfil) {
        PanelConfiguracionDialog(
            onEditarPerfilClick = {
                mostrarPanelPerfil = false
                onEditarPerfilClick()
            },
            nombreUsuario = nombreUsuario,
            rolUsuario = rolUsuario,
            config = configActual,
            onCambiarRol = onCambiarRol,
            onCambiarIdioma = onCambiarIdioma,
            onCambiarTema = onCambiarTema,
            onCambiarEscalaTexto = onCambiarEscalaTexto,
            onToggleTextoNegrita = onToggleTextoNegrita,
            onToggleAltoContraste = onToggleAltoContraste,
            onCambiarFiltroDaltonismo = onCambiarFiltroDaltonismo,
            onToggleIndicadoresReforzados = onToggleIndicadoresReforzados,
            onToggleReducirMovimiento = onToggleReducirMovimiento,
            onRestaurarDefecto = onRestaurarConfigDefecto,
            onCerrar = { mostrarPanelPerfil = false }
        )
    }

    if (mostrarEscanerQr) {
        EscanerQrDialog(
            onQrDetectado = { codigoLeido ->
                mostrarEscanerQr = false
                onQrEscaneadoPorTecnico(codigoLeido)
            },
            onCerrar = { mostrarEscanerQr = false }
        )
    }

    resultadoEscaneoQr?.let { mensajeResultado ->
        AlertDialog(
            onDismissRequest = onLimpiarResultadoQr,
            containerColor = GrisSuperficie,
            shape = RoundedCornerShape(18.dp),
            title = {
                Text(
                    text = strings.validacionRetiroTitulo,
                    fontSize = 17.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextoOscuro
                )
            },
            text = {
                Text(
                    text = mensajeResultado,
                    fontSize = 13.sp,
                    fontWeight = pesoNormal,
                    color = if (mensajeResultado.startsWith("Error")) EstadoRojo else colors.acentoBrillante
                )
            },
            confirmButton = {
                Button(
                    onClick = onLimpiarResultadoQr,
                    colors = ButtonDefaults.buttonColors(containerColor = AzulVariante)
                ) {
                    Text(strings.aceptar, fontWeight = FontWeight.Bold)
                }
            }
        )
    }

    ordenAEliminar?.let { orden ->
        AlertDialog(
            onDismissRequest = { ordenAEliminar = null },
            containerColor = GrisSuperficie,
            shape = RoundedCornerShape(18.dp),
            title = {
                Text(
                    "${strings.eliminarOrdenTitulo} #${orden.id}",
                    fontSize = 17.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextoOscuro
                )
            },
            text = {
                Text(
                    "${strings.eliminarOrdenMensaje} (${strings.nombreEstado(orden.estado, configActual.idioma == IdiomaApp.EN)})",
                    fontSize = 13.sp,
                    fontWeight = pesoNormal,
                    color = TextoSecundario
                )
            },
            confirmButton = {
                Button(
                    onClick = {
                        onEliminarOrden(orden.id)
                        ordenAEliminar = null
                    },
                    shape = RoundedCornerShape(10.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = MaterialTheme.colorScheme.error)
                ) {
                    Text(strings.eliminar, fontSize = 13.sp, fontWeight = FontWeight.Bold)
                }
            },
            dismissButton = {
                TextButton(onClick = { ordenAEliminar = null }) {
                    Text(strings.cancelar, fontSize = 13.sp, color = TextoSecundario)
                }
            }
        )
    }

    val ordenesFiltradas = when (rolUsuario) {
        RolUsuario.RECEPCIONISTA -> ordenes
        RolUsuario.CLIENTE -> ordenes
        RolUsuario.TECNICO -> ordenes.filter {
            it.estado == EstadoOrden.INGRESADO ||
                    it.estado == EstadoOrden.EN_DIAGNOSTICO ||
                    it.estado == EstadoOrden.EN_REPARACION ||
                    it.estado == EstadoOrden.COTIZADO_PENDIENTE ||
                    it.estado == EstadoOrden.APROBADO ||
                    it.estado == EstadoOrden.LISTO_PARA_ENTREGA
        }
        RolUsuario.ADMINISTRADOR -> {
            if (filtroEstadoAdmin == null) ordenes else ordenes.filter { it.estado == filtroEstadoAdmin }
        }
    }

    val pendientesCliente = ordenesFiltradas.filter { it.estado == EstadoOrden.COTIZADO_PENDIENTE }
    val otrasOrdenesCliente = ordenesFiltradas.filter { it.estado != EstadoOrden.COTIZADO_PENDIENTE }

    val (tituloPantalla, subtituloRol) = when (rolUsuario) {
        RolUsuario.CLIENTE -> strings.tituloCliente to strings.subtituloCliente
        RolUsuario.TECNICO -> strings.tituloTecnico to strings.subtituloTecnico
        RolUsuario.ADMINISTRADOR -> strings.tituloAdmin to strings.subtituloAdmin
        RolUsuario.RECEPCIONISTA -> strings.tituloRecepcionista to strings.subtituloRecepcionista
    }

    Scaffold(
        containerColor = GrisFondo,
        topBar = {
            Box(
                modifier = Modifier
                    .fillMaxWidth()
                    .background(
                        brush = Brush.horizontalGradient(
                            colors = listOf(colors.topBarInicio, colors.topBarFin)
                        )
                    )
            ) {
                TopAppBar(
                    colors = TopAppBarDefaults.topAppBarColors(
                        containerColor = Color.Transparent
                    ),
                    title = {
                        Column {
                            Text(
                                text = tituloPantalla,
                                fontSize = 18.sp,
                                fontWeight = FontWeight.Bold,
                                color = colors.topBarTexto,
                                maxLines = 1,
                                overflow = TextOverflow.Ellipsis
                            )
                            Text(
                                text = subtituloRol,
                                fontSize = 11.sp,
                                fontWeight = pesoNormal,
                                color = colors.topBarSubtitulo,
                                maxLines = 1
                            )
                        }
                    },
                    actions = {
                        // Chip compacto de usuario (también abre el panel de configuración)
                        Surface(
                            shape = RoundedCornerShape(50),
                            color = colors.chipPerfilFondo,
                            border = BorderStroke(
                                width = if (configActual.altoContraste) 1.5.dp else 1.dp,
                                color = colors.topBarTexto.copy(alpha = 0.7f)
                            ),
                            modifier = Modifier
                                .padding(end = 2.dp)
                                .clip(RoundedCornerShape(50))
                                .clickable { mostrarPanelPerfil = true }
                        ) {
                            Row(
                                verticalAlignment = Alignment.CenterVertically,
                                modifier = Modifier.padding(horizontal = 9.dp, vertical = 6.dp)
                            ) {
                                Icon(
                                    imageVector = Icons.Rounded.Person,
                                    contentDescription = strings.configurarPerfilHint,
                                    tint = colors.topBarTexto,
                                    modifier = Modifier.size(15.dp)
                                )
                                Spacer(modifier = Modifier.width(4.dp))
                                Text(
                                    text = nombreUsuario,
                                    fontSize = 11.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = colors.topBarTexto,
                                    maxLines = 1,
                                    overflow = TextOverflow.Ellipsis,
                                    modifier = Modifier.widthIn(max = 95.dp)
                                )
                            }
                        }

                        // Tuerca de configuración (selección de rol, idioma, apariencia y accesibilidad)
                        IconButton(onClick = { mostrarPanelPerfil = true }) {
                            Icon(
                                imageVector = Icons.Rounded.Settings,
                                contentDescription = strings.configurarPerfilHint,
                                tint = colors.topBarTexto,
                                modifier = Modifier.size(22.dp)
                            )
                        }

                        IconButton(onClick = onCerrarSesion) {
                            Icon(
                                imageVector = Icons.AutoMirrored.Rounded.ExitToApp,
                                contentDescription = strings.cerrarSesion,
                                tint = colors.topBarTexto,
                                modifier = Modifier.size(21.dp)
                            )
                        }
                    }
                )
            }
        },
        floatingActionButton = {
            when (rolUsuario) {
                RolUsuario.CLIENTE -> {
                    ExtendedFloatingActionButton(
                        onClick = onNuevaSolicitudClick,
                        shape = RoundedCornerShape(14.dp),
                        containerColor = AzulVariante,
                        contentColor = Color.White,
                        modifier = Modifier.defaultMinSize(minHeight = 46.dp),
                        icon = { Icon(Icons.Rounded.Add, contentDescription = null, modifier = Modifier.size(19.dp)) },
                        text = { Text(strings.fabNuevaSolicitud, fontSize = 13.sp, fontWeight = FontWeight.Bold) }
                    )
                }
                RolUsuario.TECNICO -> {
                    ExtendedFloatingActionButton(
                        onClick = { mostrarEscanerQr = true },
                        shape = RoundedCornerShape(14.dp),
                        containerColor = AzulVariante,
                        contentColor = Color.White,
                        modifier = Modifier.defaultMinSize(minHeight = 46.dp),
                        icon = { Icon(Icons.Rounded.QrCodeScanner, contentDescription = null, modifier = Modifier.size(19.dp)) },
                        text = { Text(strings.fabEscanearQr, fontSize = 13.sp, fontWeight = FontWeight.Bold) }
                    )
                }
                RolUsuario.RECEPCIONISTA -> {
                    Column(
                        horizontalAlignment = Alignment.End,
                        verticalArrangement = Arrangement.spacedBy(10.dp)
                    ) {
                        ExtendedFloatingActionButton(
                            onClick = onNuevaSolicitudClick,
                            shape = RoundedCornerShape(14.dp),
                            containerColor = AzulContenedor,
                            contentColor = colors.acentoBrillante,
                            modifier = Modifier.defaultMinSize(minHeight = 44.dp),
                            icon = { Icon(Icons.Rounded.Add, contentDescription = null, modifier = Modifier.size(18.dp)) },
                            text = { Text(strings.fabNuevaSolicitud, fontSize = 13.sp, fontWeight = FontWeight.Bold) }
                        )
                        ExtendedFloatingActionButton(
                            onClick = { mostrarEscanerQr = true },
                            shape = RoundedCornerShape(14.dp),
                            containerColor = AzulVariante,
                            contentColor = Color.White,
                            modifier = Modifier.defaultMinSize(minHeight = 46.dp),
                            icon = { Icon(Icons.Rounded.QrCodeScanner, contentDescription = null, modifier = Modifier.size(19.dp)) },
                            text = { Text(strings.fabEscanearQr, fontSize = 13.sp, fontWeight = FontWeight.Bold) }
                        )
                    }
                }
                RolUsuario.ADMINISTRADOR -> {}
            }
        }
    ) { innerPadding ->
        Column(
            modifier = Modifier
                .fillMaxSize()
                .padding(innerPadding)
        ) {
            if (rolUsuario == RolUsuario.ADMINISTRADOR) {
                val total = ordenes.size
                val pendientes = ordenes.count {
                    it.estado == EstadoOrden.INGRESADO ||
                            it.estado == EstadoOrden.EN_DIAGNOSTICO ||
                            it.estado == EstadoOrden.COTIZADO_PENDIENTE
                }
                val enTaller = ordenes.count {
                    it.estado == EstadoOrden.APROBADO ||
                            it.estado == EstadoOrden.EN_REPARACION
                }
                val finalizados = ordenes.count {
                    it.estado == EstadoOrden.LISTO_PARA_ENTREGA ||
                            it.estado == EstadoOrden.ENTREGADO ||
                            it.estado == EstadoOrden.RECHAZADO
                }

                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 16.dp, vertical = 10.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    KpiCard(
                        titulo = strings.kpiTotal,
                        valor = "$total",
                        color = EstadoAzul,
                        icono = Icons.Rounded.Assignment,
                        simboloForma = "●",
                        reforzado = configActual.indicadoresReforzados,
                        altoContraste = configActual.altoContraste,
                        modifier = Modifier.weight(1f)
                    )
                    KpiCard(
                        titulo = strings.kpiPendientes,
                        valor = "$pendientes",
                        color = EstadoRojo,
                        icono = Icons.Rounded.WarningAmber,
                        simboloForma = "▲",
                        reforzado = configActual.indicadoresReforzados,
                        altoContraste = configActual.altoContraste,
                        modifier = Modifier.weight(1f)
                    )
                    KpiCard(
                        titulo = strings.kpiEnTaller,
                        valor = "$enTaller",
                        color = EstadoAzul,
                        icono = Icons.Rounded.Build,
                        simboloForma = "⚙",
                        reforzado = configActual.indicadoresReforzados,
                        altoContraste = configActual.altoContraste,
                        modifier = Modifier.weight(1f)
                    )
                    KpiCard(
                        titulo = strings.kpiListos,
                        valor = "$finalizados",
                        color = EstadoVerde,
                        icono = Icons.Rounded.CheckCircle,
                        simboloForma = "✓",
                        reforzado = configActual.indicadoresReforzados,
                        altoContraste = configActual.altoContraste,
                        modifier = Modifier.weight(1f)
                    )
                }

                Row(
                    modifier = Modifier
                        .fillMaxWidth()
                        .horizontalScroll(rememberScrollState())
                        .padding(horizontal = 16.dp, vertical = 2.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)
                ) {
                    FilterChip(
                        selected = filtroEstadoAdmin == null,
                        onClick = { filtroEstadoAdmin = null },
                        shape = RoundedCornerShape(50),
                        colors = FilterChipDefaults.filterChipColors(
                            containerColor = GrisSuperficie,
                            labelColor = TextoSecundario,
                            selectedContainerColor = AzulContenedor,
                            selectedLabelColor = colors.acentoBrillante
                        ),
                        border = FilterChipDefaults.filterChipBorder(
                            enabled = true,
                            selected = filtroEstadoAdmin == null,
                            borderColor = GrisBorde,
                            selectedBorderColor = AzulVariante
                        ),
                        label = {
                            Text(
                                "${strings.filtroTodos} (${ordenes.size})",
                                fontSize = 12.sp,
                                fontWeight = if (configActual.textoNegrita) FontWeight.Bold else FontWeight.Medium
                            )
                        }
                    )
                    EstadoOrden.values().forEach { estadoOpcion ->
                        val cantidad = ordenes.count { it.estado == estadoOpcion }
                        if (cantidad > 0) {
                            val seleccionado = filtroEstadoAdmin == estadoOpcion
                            val nombreEstado = strings.nombreEstado(
                                estadoOpcion,
                                configActual.idioma == IdiomaApp.EN
                            )
                            FilterChip(
                                selected = seleccionado,
                                onClick = {
                                    filtroEstadoAdmin = if (seleccionado) null else estadoOpcion
                                },
                                shape = RoundedCornerShape(50),
                                colors = FilterChipDefaults.filterChipColors(
                                    containerColor = GrisSuperficie,
                                    labelColor = TextoSecundario,
                                    selectedContainerColor = AzulContenedor,
                                    selectedLabelColor = colors.acentoBrillante
                                ),
                                border = FilterChipDefaults.filterChipBorder(
                                    enabled = true,
                                    selected = seleccionado,
                                    borderColor = GrisBorde,
                                    selectedBorderColor = AzulVariante
                                ),
                                label = {
                                    Text(
                                        "$nombreEstado ($cantidad)",
                                        fontSize = 12.sp,
                                        fontWeight = if (configActual.textoNegrita) FontWeight.Bold else FontWeight.Medium
                                    )
                                }
                            )
                        }
                    }
                }
            }

            // Banner de notificación para el Técnico (respeta Reducir Movimiento)
            val mostrarBanner = rolUsuario == RolUsuario.TECNICO && mensajeNotificacion != null
            if (configActual.reducirMovimiento) {
                if (mostrarBanner) {
                    mensajeNotificacion?.let { textoNotif ->
                        BannerNotificacionTecnico(
                            textoNotif = textoNotif,
                            altoContraste = configActual.altoContraste,
                            textoNegrita = configActual.textoNegrita,
                            onDescartar = onDescartarNotificacion
                        )
                    }
                }
            } else {
                AnimatedVisibility(
                    visible = mostrarBanner,
                    enter = fadeIn() + expandVertically(),
                    exit = fadeOut() + shrinkVertically()
                ) {
                    mensajeNotificacion?.let { textoNotif ->
                        BannerNotificacionTecnico(
                            textoNotif = textoNotif,
                            altoContraste = configActual.altoContraste,
                            textoNegrita = configActual.textoNegrita,
                            onDescartar = onDescartarNotificacion
                        )
                    }
                }
            }

            if (ordenesFiltradas.isEmpty()) {
                Box(
                    modifier = Modifier.fillMaxSize(),
                    contentAlignment = Alignment.Center
                ) {
                    Text(
                        text = strings.sinOrdenesEnVista,
                        fontSize = 13.sp,
                        fontWeight = pesoNormal,
                        color = TextoSecundario
                    )
                }
            } else {
                LazyColumn(
                    contentPadding = PaddingValues(
                        bottom = if (rolUsuario == RolUsuario.RECEPCIONISTA) 136.dp else 86.dp,
                        top = 6.dp
                    ),
                    modifier = Modifier
                        .fillMaxSize()
                        .padding(horizontal = 16.dp)
                ) {
                    if (rolUsuario == RolUsuario.CLIENTE && pendientesCliente.isNotEmpty()) {
                        item {
                            Card(
                                colors = CardDefaults.cardColors(
                                    containerColor = EstadoRojoFondo.copy(alpha = 0.85f)
                                ),
                                border = BorderStroke(
                                    width = if (configActual.altoContraste) 1.5.dp else 1.dp,
                                    color = EstadoRojo.copy(alpha = 0.65f)
                                ),
                                shape = RoundedCornerShape(14.dp),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(vertical = 6.dp)
                            ) {
                                Row(
                                    modifier = Modifier.padding(12.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        imageVector = Icons.Rounded.WarningAmber,
                                        contentDescription = null,
                                        tint = EstadoRojo,
                                        modifier = Modifier.size(22.dp)
                                    )
                                    Spacer(modifier = Modifier.width(10.dp))
                                    Column {
                                        val prefijoAlerta = if (configActual.indicadoresReforzados) "▲ " else ""
                                        Text(
                                            text = "$prefijoAlerta${strings.alertaCotizacionesTitulo} (${pendientesCliente.size})",
                                            fontSize = 13.sp,
                                            fontWeight = FontWeight.Bold,
                                            color = EstadoRojo
                                        )
                                        Text(
                                            text = strings.alertaCotizacionesSubtitulo,
                                            fontSize = 12.sp,
                                            fontWeight = pesoNormal,
                                            color = TextoOscuro
                                        )
                                    }
                                }
                            }
                        }

                        items(pendientesCliente, key = { it.id }) { orden ->
                            TarjetaOrden(
                                orden = orden,
                                nombreEquipo = "${strings.equipoLabel} #${orden.equipoId} · ${strings.requiereAprobacion}",
                                onClick = { onOrdenClick(orden.id) }
                            )
                        }

                        item {
                            Spacer(modifier = Modifier.height(12.dp))
                            Text(
                                text = strings.historialOrdenes,
                                fontSize = 13.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextoSecundario
                            )
                            Spacer(modifier = Modifier.height(4.dp))
                        }

                        items(otrasOrdenesCliente, key = { it.id }) { orden ->
                            TarjetaOrden(
                                orden = orden,
                                nombreEquipo = "${strings.equipoLabel} #${orden.equipoId}",
                                onClick = { onOrdenClick(orden.id) }
                            )
                        }
                    } else {
                        items(ordenesFiltradas, key = { it.id }) { orden ->
                            TarjetaOrden(
                                orden = orden,
                                nombreEquipo = if (orden.estado == EstadoOrden.INGRESADO && rolUsuario == RolUsuario.TECNICO) {
                                    "${strings.nuevaSolicitudTag} · ${strings.equipoLabel} #${orden.equipoId}"
                                } else {
                                    "${strings.equipoLabel} #${orden.equipoId}"
                                },
                                onClick = { onOrdenClick(orden.id) },
                                onEliminarClick = if (rolUsuario == RolUsuario.ADMINISTRADOR) {
                                    { ordenAEliminar = orden }
                                } else null
                            )
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun BannerNotificacionTecnico(
    textoNotif: String,
    altoContraste: Boolean,
    textoNegrita: Boolean,
    onDescartar: () -> Unit
) {
    val strings = LocalAppStrings.current
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 16.dp, vertical = 8.dp),
        colors = CardDefaults.cardColors(containerColor = AzulContenedor),
        border = BorderStroke(
            width = if (altoContraste) 1.5.dp else 1.dp,
            color = AzulVariante.copy(alpha = 0.7f)
        ),
        shape = RoundedCornerShape(14.dp)
    ) {
        Row(
            modifier = Modifier.padding(12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Icon(
                imageVector = Icons.Rounded.NotificationsActive,
                contentDescription = null,
                tint = AzulVariante,
                modifier = Modifier.size(20.dp)
            )
            Spacer(modifier = Modifier.width(10.dp))
            Column(modifier = Modifier.weight(1f)) {
                Text(
                    strings.bannerNuevaSolicitudTitulo,
                    fontSize = 13.sp,
                    fontWeight = FontWeight.Bold,
                    color = TextoOscuro
                )
                Text(
                    textoNotif,
                    fontSize = 12.sp,
                    fontWeight = if (textoNegrita) FontWeight.Bold else FontWeight.Normal,
                    color = TextoSecundario
                )
            }
            TextButton(onClick = onDescartar) {
                Text(
                    strings.bannerListoBtn,
                    fontSize = 12.sp,
                    fontWeight = FontWeight.Bold,
                    color = AzulVariante
                )
            }
        }
    }
}

@Composable
private fun KpiCard(
    titulo: String,
    valor: String,
    color: Color,
    icono: ImageVector,
    simboloForma: String,
    reforzado: Boolean,
    altoContraste: Boolean,
    modifier: Modifier = Modifier
) {
    Card(
        modifier = modifier,
        shape = RoundedCornerShape(12.dp),
        border = BorderStroke(if (altoContraste) 1.5.dp else 1.dp, GrisBorde),
        colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
    ) {
        Column(
            modifier = Modifier.padding(vertical = 10.dp, horizontal = 8.dp),
            horizontalAlignment = Alignment.Start
        ) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                if (reforzado) {
                    Icon(
                        imageVector = icono,
                        contentDescription = null,
                        tint = color,
                        modifier = Modifier.size(16.dp)
                    )
                    Spacer(modifier = Modifier.width(4.dp))
                }
                Text(
                    text = if (reforzado) "$simboloForma $valor" else valor,
                    fontSize = 17.sp,
                    fontWeight = FontWeight.Bold,
                    color = color
                )
            }
            Text(
                text = titulo,
                fontSize = 11.sp,
                lineHeight = 13.sp,
                fontWeight = FontWeight.SemiBold,
                color = TextoSecundario,
                maxLines = 2,
                overflow = TextOverflow.Ellipsis
            )
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\screens\LoginScreen.kt ====================

package com.example.macmovilcare.ui.screens

import androidx.compose.animation.AnimatedVisibility
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.LoginUiState
import com.example.macmovilcare.ui.theme.*

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun LoginScreen(
    state: LoginUiState,
    onCorreoChange: (String) -> Unit,
    onClaveChange: (String) -> Unit,
    onValidarLogin: () -> Unit,
    onLoginGoogleClick: () -> Unit = {},
    onIrARegistro: () -> Unit = {},
    onIrARecuperarClave: () -> Unit = {}
) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
    val esAltoContrasteOscuro = config.altoContraste && !colors.esModoClaro
    val textoSobreAcento = if (esAltoContrasteOscuro && colors.azulVariante.luminance() > 0.5f) {
        Color.Black
    } else {
        Color.White
    }
    val fondoBotonPrincipal = if (esAltoContrasteOscuro) {
        Modifier.background(colors.azulVariante)
    } else {
        Modifier.background(
            brush = Brush.horizontalGradient(
                colors = listOf(colors.azulVariante, colors.topBarFin)
            )
        )
    }

    var claveVisible by remember { mutableStateOf(false) }
    val ocupado = state.cargando || state.cargandoGoogle

    val coloresCampo = OutlinedTextFieldDefaults.colors(
        focusedBorderColor = AzulVariante,
        unfocusedBorderColor = GrisBorde,
        focusedLabelColor = AzulVariante,
        unfocusedLabelColor = TextoSecundario,
        focusedContainerColor = colors.inputFondo,
        unfocusedContainerColor = colors.inputFondo,
        errorContainerColor = colors.inputFondo,
        cursorColor = AzulVariante
    )

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(GrisFondo)
    ) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(250.dp)
                .clip(RoundedCornerShape(bottomStart = 28.dp, bottomEnd = 28.dp))
                .background(
                    brush = Brush.verticalGradient(
                        colors = listOf(colors.topBarInicio, colors.topBarFin)
                    )
                )
        )

        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 20.dp, vertical = 36.dp),
            horizontalAlignment = Alignment.CenterHorizontally
        ) {
            Spacer(modifier = Modifier.height(14.dp))

            Surface(
                modifier = Modifier.size(64.dp),
                shape = RoundedCornerShape(18.dp),
                color = colors.chipPerfilFondo,
                border = BorderStroke(
                    width = if (config.altoContraste) 1.5.dp else 1.dp,
                    color = colors.topBarTexto.copy(alpha = 0.45f)
                )
            ) {
                Box(contentAlignment = Alignment.Center) {
                    Icon(
                        imageVector = Icons.Rounded.Build,
                        contentDescription = strings.loginLogoDesc,
                        tint = colors.topBarTexto,
                        modifier = Modifier.size(30.dp)
                    )
                }
            }

            Spacer(modifier = Modifier.height(12.dp))

            Text(
                text = "MCmovil Care",
                color = colors.topBarTexto,
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold
            )
            Text(
                text = strings.loginSubtituloApp,
                color = colors.topBarSubtitulo,
                fontSize = 13.sp,
                fontWeight = pesoNormal
            )

            Spacer(modifier = Modifier.height(24.dp))

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(22.dp),
                border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                elevation = CardDefaults.cardElevation(defaultElevation = 8.dp),
                colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
            ) {
                Column(
                    modifier = Modifier.padding(24.dp),
                    horizontalAlignment = Alignment.CenterHorizontally
                ) {
                    Text(
                        text = strings.loginTitulo,
                        fontSize = 20.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextoOscuro
                    )
                    Text(
                        text = strings.loginSubtituloCard,
                        fontSize = 12.sp,
                        fontWeight = pesoNormal,
                        color = TextoSecundario
                    )

                    Spacer(modifier = Modifier.height(20.dp))

                    OutlinedTextField(
                        value = state.correo,
                        onValueChange = onCorreoChange,
                        label = { Text(strings.campoCorreo, fontSize = 13.sp) },
                        placeholder = {
                            Text(
                                strings.loginCorreoPlaceholder,
                                fontSize = 13.sp,
                                color = TextoSecundario.copy(alpha = 0.6f)
                            )
                        },
                        isError = state.errores.correo != null,
                        supportingText = state.errores.correo?.let { msg ->
                            {
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Icon(
                                        imageVector = Icons.Rounded.ErrorOutline,
                                        contentDescription = null,
                                        tint = MaterialTheme.colorScheme.error,
                                        modifier = Modifier.size(14.dp)
                                    )
                                    Spacer(modifier = Modifier.width(4.dp))
                                    Text(msg, fontSize = 11.sp)
                                }
                            }
                        },
                        textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                        leadingIcon = {
                            Icon(
                                imageVector = Icons.Rounded.Email,
                                contentDescription = null,
                                tint = if (state.errores.correo != null) MaterialTheme.colorScheme.error else AzulVariante,
                                modifier = Modifier.size(20.dp)
                            )
                        },
                        trailingIcon = if (state.errores.correo != null) {
                            {
                                Icon(
                                    imageVector = Icons.Rounded.ErrorOutline,
                                    contentDescription = strings.errorCorreoDesc,
                                    tint = MaterialTheme.colorScheme.error,
                                    modifier = Modifier.size(20.dp)
                                )
                            }
                        } else null,
                        singleLine = true,
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email),
                        shape = RoundedCornerShape(12.dp),
                        colors = coloresCampo,
                        modifier = Modifier.fillMaxWidth()
                    )

                    Spacer(modifier = Modifier.height(10.dp))

                    OutlinedTextField(
                        value = state.clave,
                        onValueChange = onClaveChange,
                        label = { Text(strings.campoClave, fontSize = 13.sp) },
                        isError = state.errores.clave != null,
                        supportingText = state.errores.clave?.let { msg ->
                            {
                                Row(verticalAlignment = Alignment.CenterVertically) {
                                    Icon(
                                        imageVector = Icons.Rounded.ErrorOutline,
                                        contentDescription = null,
                                        tint = MaterialTheme.colorScheme.error,
                                        modifier = Modifier.size(14.dp)
                                    )
                                    Spacer(modifier = Modifier.width(4.dp))
                                    Text(msg, fontSize = 11.sp)
                                }
                            }
                        },
                        textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                        leadingIcon = {
                            Icon(
                                imageVector = Icons.Rounded.Lock,
                                contentDescription = null,
                                tint = if (state.errores.clave != null) MaterialTheme.colorScheme.error else AzulVariante,
                                modifier = Modifier.size(20.dp)
                            )
                        },
                        trailingIcon = {
                            IconButton(onClick = { claveVisible = !claveVisible }) {
                                Icon(
                                    imageVector = if (claveVisible) Icons.Rounded.VisibilityOff else Icons.Rounded.Visibility,
                                    contentDescription = strings.mostrarClaveDesc,
                                    tint = AzulVariante,
                                    modifier = Modifier.size(20.dp)
                                )
                            }
                        },
                        singleLine = true,
                        visualTransformation = if (claveVisible) VisualTransformation.None else PasswordVisualTransformation(),
                        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                        shape = RoundedCornerShape(12.dp),
                        colors = coloresCampo,
                        modifier = Modifier.fillMaxWidth()
                    )

                    Box(modifier = Modifier.fillMaxWidth(), contentAlignment = Alignment.CenterEnd) {
                        TextButton(
                            onClick = onIrARecuperarClave,
                            enabled = !ocupado,
                            contentPadding = PaddingValues(horizontal = 6.dp, vertical = 2.dp)
                        ) {
                            Icon(
                                imageVector = Icons.Rounded.LockReset,
                                contentDescription = null,
                                tint = AzulVariante,
                                modifier = Modifier.size(16.dp)
                            )
                            Spacer(modifier = Modifier.width(4.dp))
                            Text(
                                text = strings.loginOlvideClave,
                                color = AzulVariante,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Medium
                            )
                        }
                    }

                    AnimatedVisibility(visible = state.errorGoogle != null) {
                        state.errorGoogle?.let { errorTexto ->
                            Surface(
                                shape = RoundedCornerShape(10.dp),
                                color = MaterialTheme.colorScheme.errorContainer.copy(alpha = 0.9f),
                                border = BorderStroke(1.dp, MaterialTheme.colorScheme.error.copy(alpha = 0.6f)),
                                modifier = Modifier
                                    .fillMaxWidth()
                                    .padding(top = 6.dp)
                            ) {
                                Row(
                                    modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        imageVector = Icons.Rounded.ErrorOutline,
                                        contentDescription = null,
                                        tint = MaterialTheme.colorScheme.error,
                                        modifier = Modifier.size(16.dp)
                                    )
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Text(
                                        text = errorTexto,
                                        color = MaterialTheme.colorScheme.error,
                                        fontSize = 12.sp,
                                        fontWeight = pesoNormal
                                    )
                                }
                            }
                        }
                    }

                    Spacer(modifier = Modifier.height(14.dp))

                    Button(
                        onClick = onValidarLogin,
                        enabled = !ocupado,
                        shape = RoundedCornerShape(14.dp),
                        contentPadding = PaddingValues(0.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                        modifier = Modifier
                            .fillMaxWidth()
                            .defaultMinSize(minHeight = 48.dp)
                            .clip(RoundedCornerShape(14.dp))
                            .then(fondoBotonPrincipal)
                    ) {
                        if (state.cargando) {
                            CircularProgressIndicator(
                                color = textoSobreAcento,
                                strokeWidth = 2.dp,
                                modifier = Modifier.size(20.dp)
                            )
                        } else {
                            Text(
                                text = strings.loginBtnIngresar,
                                color = textoSobreAcento,
                                fontSize = 15.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }
                    }

                    Spacer(modifier = Modifier.height(10.dp))

                    OutlinedButton(
                        onClick = onIrARegistro,
                        enabled = !ocupado,
                        shape = RoundedCornerShape(14.dp),
                        border = BorderStroke(
                            width = if (config.altoContraste) 1.5.dp else 1.dp,
                            color = AzulVariante.copy(alpha = if (config.altoContraste) 1f else 0.7f)
                        ),
                        colors = ButtonDefaults.outlinedButtonColors(contentColor = AzulVariante),
                        modifier = Modifier
                            .fillMaxWidth()
                            .defaultMinSize(minHeight = 46.dp)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.PersonAdd,
                            contentDescription = null,
                            modifier = Modifier.size(18.dp)
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(
                            text = strings.loginBtnCrearCuenta,
                            fontSize = 14.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                    }

                    Spacer(modifier = Modifier.height(16.dp))

                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        HorizontalDivider(modifier = Modifier.weight(1f), color = GrisBorde)
                        Text(
                            text = strings.loginSeparadorGoogle,
                            fontSize = 12.sp,
                            fontWeight = pesoNormal,
                            color = TextoSecundario,
                            modifier = Modifier.padding(horizontal = 12.dp)
                        )
                        HorizontalDivider(modifier = Modifier.weight(1f), color = GrisBorde)
                    }

                    Spacer(modifier = Modifier.height(14.dp))

                    OutlinedButton(
                        onClick = onLoginGoogleClick,
                        enabled = !ocupado,
                        shape = RoundedCornerShape(14.dp),
                        border = BorderStroke(
                            width = if (config.altoContraste) 1.5.dp else 1.dp,
                            color = if (config.altoContraste) colors.borde else Color(0xFFCBD5E1)
                        ),
                        colors = ButtonDefaults.outlinedButtonColors(
                            containerColor = Color.White,
                            contentColor = Color(0xFF1F2937),
                            disabledContainerColor = Color.White.copy(alpha = 0.7f),
                            disabledContentColor = Color(0xFF6B7280)
                        ),
                        modifier = Modifier
                            .fillMaxWidth()
                            .defaultMinSize(minHeight = 48.dp)
                    ) {
                        if (state.cargandoGoogle) {
                            CircularProgressIndicator(
                                color = Color(0xFF4285F4),
                                strokeWidth = 2.dp,
                                modifier = Modifier.size(20.dp)
                            )
                            Spacer(modifier = Modifier.width(10.dp))
                            Text(
                                text = strings.loginConectandoGoogle,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        } else {
                            GoogleLogoIcon(modifier = Modifier.size(20.dp))
                            Spacer(modifier = Modifier.width(12.dp))
                            Text(
                                text = strings.loginBtnGoogle,
                                fontSize = 14.sp,
                                fontWeight = FontWeight.SemiBold
                            )
                        }
                    }

                    Spacer(modifier = Modifier.height(12.dp))

                    Text(
                        text = strings.loginPerfilesDemo,
                        fontSize = 11.sp,
                        fontWeight = pesoNormal,
                        color = TextoSecundario,
                        textAlign = TextAlign.Center
                    )
                }
            }
        }
    }
}

@Composable
private fun GoogleLogoIcon(modifier: Modifier = Modifier) {
    Canvas(modifier = modifier) {
        val strokeWidth = size.width * 0.19f
        val pad = strokeWidth / 2f
        val diameter = size.width - strokeWidth
        val arcTopLeft = Offset(pad, pad)
        val arcSize = Size(diameter, diameter)
        val arcStyle = Stroke(width = strokeWidth, cap = StrokeCap.Butt)

        drawArc(Color(0xFFEA4335), 205f, 115f, false, arcTopLeft, arcSize, style = arcStyle)
        drawArc(Color(0xFFFBBC05), 145f, 62f, false, arcTopLeft, arcSize, style = arcStyle)
        drawArc(Color(0xFF34A853), 40f, 107f, false, arcTopLeft, arcSize, style = arcStyle)
        drawArc(Color(0xFF4285F4), -6f, 48f, false, arcTopLeft, arcSize, style = arcStyle)
        drawLine(
            color = Color(0xFF4285F4),
            start = Offset(center.x, center.y),
            end = Offset(size.width - size.width * 0.01f, center.y),
            strokeWidth = strokeWidth,
            cap = StrokeCap.Butt
        )
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\screens\RecuperarClaveScreen.kt ====================

package com.example.macmovilcare.ui.screens

import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.RecuperacionUiState
import com.example.macmovilcare.ui.theme.*

@Composable
fun RecuperarClaveScreen(
    state: RecuperacionUiState,
    onCorreoChange: (String) -> Unit,
    onCodigoChange: (String) -> Unit,
    onNuevaClaveChange: (String) -> Unit,
    onConfirmarClaveChange: (String) -> Unit,
    onSolicitarCodigo: () -> Unit,
    onConfirmarCambio: () -> Unit,
    onVolverALogin: () -> Unit
) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
    val textoSobreAcento = if (colors.azulVariante.luminance() > 0.5f) Color.Black else Color.White

    val coloresCampo = OutlinedTextFieldDefaults.colors(
        focusedBorderColor = AzulVariante,
        unfocusedBorderColor = GrisBorde,
        focusedLabelColor = AzulVariante,
        unfocusedLabelColor = TextoSecundario,
        focusedContainerColor = colors.inputFondo,
        unfocusedContainerColor = colors.inputFondo,
        errorContainerColor = colors.inputFondo,
        cursorColor = AzulVariante
    )

    var claveVisible by remember { mutableStateOf(false) }
    var confirmarVisible by remember { mutableStateOf(false) }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(GrisFondo)
    ) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(180.dp)
                .clip(RoundedCornerShape(bottomStart = 28.dp, bottomEnd = 28.dp))
                .background(
                    brush = Brush.verticalGradient(
                        colors = listOf(colors.topBarInicio, colors.topBarFin)
                    )
                )
        )

        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 20.dp, vertical = 20.dp)
        ) {
            IconButton(onClick = onVolverALogin) {
                Icon(
                    imageVector = Icons.AutoMirrored.Rounded.ArrowBack,
                    contentDescription = strings.volver,
                    tint = colors.topBarTexto
                )
            }

            Text(
                text = strings.recuperarTitulo,
                color = colors.topBarTexto,
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.padding(horizontal = 8.dp)
            )
            Text(
                text = strings.recuperarSubtitulo,
                color = colors.topBarSubtitulo,
                fontSize = 13.sp,
                fontWeight = pesoNormal,
                modifier = Modifier.padding(horizontal = 8.dp)
            )

            Spacer(modifier = Modifier.height(22.dp))

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(22.dp),
                border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
            ) {
                AnimatedContent(
                    targetState = when {
                        state.completado -> 3
                        state.paso == 2 -> 2
                        else -> 1
                    },
                    transitionSpec = { fadeIn() togetherWith fadeOut() },
                    label = "recuperacion_pasos"
                ) { etapa ->
                    Column(
                        modifier = Modifier.padding(22.dp),
                        verticalArrangement = Arrangement.spacedBy(12.dp)
                    ) {
                        when (etapa) {
                            1 -> {
                                Text(
                                    text = strings.recuperarPaso1Titulo,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )
                                Text(
                                    text = strings.recuperarPaso1Desc,
                                    fontSize = 12.sp,
                                    fontWeight = pesoNormal,
                                    color = TextoSecundario
                                )

                                OutlinedTextField(
                                    value = state.correo,
                                    onValueChange = onCorreoChange,
                                    label = { Text(strings.campoCorreo, fontSize = 13.sp) },
                                    isError = state.errores.correo != null,
                                    supportingText = state.errores.correo?.let { msg ->
                                        {
                                            Row(verticalAlignment = Alignment.CenterVertically) {
                                                Icon(
                                                    imageVector = Icons.Rounded.ErrorOutline,
                                                    contentDescription = null,
                                                    tint = MaterialTheme.colorScheme.error,
                                                    modifier = Modifier.size(14.dp)
                                                )
                                                Spacer(modifier = Modifier.width(4.dp))
                                                Text(msg, fontSize = 11.sp)
                                            }
                                        }
                                    },
                                    leadingIcon = {
                                        Icon(
                                            imageVector = Icons.Rounded.Email,
                                            contentDescription = null,
                                            tint = if (state.errores.correo != null) MaterialTheme.colorScheme.error else AzulVariante
                                        )
                                    },
                                    singleLine = true,
                                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email),
                                    textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                                    shape = RoundedCornerShape(12.dp),
                                    colors = coloresCampo,
                                    modifier = Modifier.fillMaxWidth()
                                )

                                Button(
                                    onClick = onSolicitarCodigo,
                                    shape = RoundedCornerShape(14.dp),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = AzulVariante,
                                        contentColor = textoSobreAcento
                                    ),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 48.dp)
                                ) {
                                    Icon(Icons.Rounded.LockReset, contentDescription = null)
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Text(strings.recuperarBtnEnviarCodigo, fontWeight = FontWeight.SemiBold)
                                }
                            }

                            2 -> {
                                Text(
                                    text = strings.recuperarPaso2Titulo,
                                    fontSize = 16.sp,
                                    fontWeight = FontWeight.Bold,
                                    color = TextoOscuro
                                )

                                state.mensajeInfo?.let { info ->
                                    Surface(
                                        shape = RoundedCornerShape(10.dp),
                                        color = colors.azulContenedor,
                                        border = BorderStroke(
                                            width = if (config.altoContraste) 1.5.dp else 1.dp,
                                            color = colors.azulVariante.copy(alpha = 0.7f)
                                        ),
                                        modifier = Modifier.fillMaxWidth()
                                    ) {
                                        Row(
                                            modifier = Modifier.padding(12.dp),
                                            verticalAlignment = Alignment.CenterVertically
                                        ) {
                                            Icon(
                                                Icons.Rounded.Info,
                                                contentDescription = null,
                                                tint = colors.acentoBrillante,
                                                modifier = Modifier.size(18.dp)
                                            )
                                            Spacer(modifier = Modifier.width(8.dp))
                                            Text(
                                                info,
                                                fontSize = 12.sp,
                                                color = colors.textoOscuro,
                                                fontWeight = FontWeight.Medium
                                            )
                                        }
                                    }
                                }

                                OutlinedTextField(
                                    value = state.codigoIngresado,
                                    onValueChange = onCodigoChange,
                                    label = { Text(strings.recuperarCodigoLabel, fontSize = 13.sp) },
                                    isError = state.errores.codigo != null,
                                    supportingText = state.errores.codigo?.let { msg ->
                                        {
                                            Row(verticalAlignment = Alignment.CenterVertically) {
                                                Icon(Icons.Rounded.ErrorOutline, contentDescription = null, tint = MaterialTheme.colorScheme.error, modifier = Modifier.size(14.dp))
                                                Spacer(modifier = Modifier.width(4.dp))
                                                Text(msg, fontSize = 11.sp)
                                            }
                                        }
                                    },
                                    leadingIcon = { Icon(Icons.Rounded.VpnKey, contentDescription = null, tint = AzulVariante) },
                                    singleLine = true,
                                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Number),
                                    textStyle = TextStyle(fontSize = 15.sp, color = TextoOscuro, fontWeight = pesoNormal),
                                    shape = RoundedCornerShape(12.dp),
                                    colors = coloresCampo,
                                    modifier = Modifier.fillMaxWidth()
                                )

                                OutlinedTextField(
                                    value = state.nuevaClave,
                                    onValueChange = onNuevaClaveChange,
                                    label = { Text(strings.campoNuevaClave, fontSize = 13.sp) },
                                    isError = state.errores.nuevaClave != null,
                                    supportingText = state.errores.nuevaClave?.let { msg ->
                                        {
                                            Row(verticalAlignment = Alignment.CenterVertically) {
                                                Icon(Icons.Rounded.ErrorOutline, contentDescription = null, tint = MaterialTheme.colorScheme.error, modifier = Modifier.size(14.dp))
                                                Spacer(modifier = Modifier.width(4.dp))
                                                Text(msg, fontSize = 11.sp)
                                            }
                                        }
                                    },
                                    leadingIcon = { Icon(Icons.Rounded.Lock, contentDescription = null, tint = AzulVariante) },
                                    trailingIcon = {
                                        IconButton(onClick = { claveVisible = !claveVisible }) {
                                            Icon(
                                                imageVector = if (claveVisible) Icons.Rounded.VisibilityOff else Icons.Rounded.Visibility,
                                                contentDescription = strings.mostrarClaveDesc,
                                                tint = AzulVariante
                                            )
                                        }
                                    },
                                    singleLine = true,
                                    visualTransformation = if (claveVisible) VisualTransformation.None else PasswordVisualTransformation(),
                                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                                    textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                                    shape = RoundedCornerShape(12.dp),
                                    colors = coloresCampo,
                                    modifier = Modifier.fillMaxWidth()
                                )

                                OutlinedTextField(
                                    value = state.confirmarNuevaClave,
                                    onValueChange = onConfirmarClaveChange,
                                    label = { Text(strings.campoConfirmarNuevaClave, fontSize = 13.sp) },
                                    isError = state.errores.confirmarNuevaClave != null,
                                    supportingText = state.errores.confirmarNuevaClave?.let { msg ->
                                        {
                                            Row(verticalAlignment = Alignment.CenterVertically) {
                                                Icon(Icons.Rounded.ErrorOutline, contentDescription = null, tint = MaterialTheme.colorScheme.error, modifier = Modifier.size(14.dp))
                                                Spacer(modifier = Modifier.width(4.dp))
                                                Text(msg, fontSize = 11.sp)
                                            }
                                        }
                                    },
                                    leadingIcon = { Icon(Icons.Rounded.Lock, contentDescription = null, tint = AzulVariante) },
                                    trailingIcon = {
                                        IconButton(onClick = { confirmarVisible = !confirmarVisible }) {
                                            Icon(
                                                imageVector = if (confirmarVisible) Icons.Rounded.VisibilityOff else Icons.Rounded.Visibility,
                                                contentDescription = strings.mostrarClaveDesc,
                                                tint = AzulVariante
                                            )
                                        }
                                    },
                                    singleLine = true,
                                    visualTransformation = if (confirmarVisible) VisualTransformation.None else PasswordVisualTransformation(),
                                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                                    textStyle = TextStyle(fontSize = 14.sp, color = TextoOscuro, fontWeight = pesoNormal),
                                    shape = RoundedCornerShape(12.dp),
                                    colors = coloresCampo,
                                    modifier = Modifier.fillMaxWidth()
                                )

                                Button(
                                    onClick = onConfirmarCambio,
                                    shape = RoundedCornerShape(14.dp),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = AzulVariante,
                                        contentColor = textoSobreAcento
                                    ),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 48.dp)
                                ) {
                                    Icon(Icons.Rounded.CheckCircle, contentDescription = null)
                                    Spacer(modifier = Modifier.width(8.dp))
                                    Text(strings.recuperarBtnActualizar, fontWeight = FontWeight.SemiBold)
                                }
                            }

                            else -> {
                                Surface(
                                    shape = RoundedCornerShape(12.dp),
                                    color = colors.estadoVerdeFondo,
                                    border = BorderStroke(
                                        width = if (config.altoContraste) 1.5.dp else 1.dp,
                                        color = colors.estadoVerde
                                    ),
                                    modifier = Modifier.fillMaxWidth()
                                ) {
                                    Row(
                                        modifier = Modifier.padding(14.dp),
                                        verticalAlignment = Alignment.CenterVertically
                                    ) {
                                        Icon(
                                            imageVector = Icons.Rounded.CheckCircle,
                                            contentDescription = null,
                                            tint = colors.estadoVerde,
                                            modifier = Modifier.size(22.dp)
                                        )
                                        Spacer(modifier = Modifier.width(10.dp))
                                        Text(
                                            text = state.mensajeExito ?: strings.recuperarExitoDefault,
                                            fontSize = 13.sp,
                                            color = colors.textoOscuro,
                                            fontWeight = FontWeight.Medium
                                        )
                                    }
                                }

                                Button(
                                    onClick = onVolverALogin,
                                    shape = RoundedCornerShape(14.dp),
                                    colors = ButtonDefaults.buttonColors(
                                        containerColor = AzulVariante,
                                        contentColor = textoSobreAcento
                                    ),
                                    modifier = Modifier
                                        .fillMaxWidth()
                                        .defaultMinSize(minHeight = 48.dp)
                                ) {
                                    Text(strings.recuperarBtnVolverLogin, fontWeight = FontWeight.SemiBold)
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\screens\RegistroScreen.kt ====================

package com.example.macmovilcare.ui.screens

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.rounded.ArrowBack
import androidx.compose.material.icons.rounded.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.luminance
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.example.macmovilcare.model.RegistroUiState
import com.example.macmovilcare.model.RolUsuario
import com.example.macmovilcare.ui.theme.*

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun RegistroScreen(
    state: RegistroUiState,
    onNombreChange: (String) -> Unit,
    onCorreoChange: (String) -> Unit,
    onTelefonoChange: (String) -> Unit,
    onEmpresaChange: (String) -> Unit,
    onRolChange: (RolUsuario) -> Unit,
    onClaveChange: (String) -> Unit,
    onConfirmarClaveChange: (String) -> Unit,
    onRegistrar: () -> Unit,
    onVolver: () -> Unit
) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current
    val pesoNormal = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
    val esAltoContrasteOscuro = config.altoContraste && !colors.esModoClaro
    val textoSobreAcento = if (esAltoContrasteOscuro && colors.azulVariante.luminance() > 0.5f) {
        Color.Black
    } else {
        Color.White
    }
    val fondoBotonPrincipal = if (esAltoContrasteOscuro) {
        Modifier.background(colors.azulVariante)
    } else {
        Modifier.background(
            brush = Brush.horizontalGradient(
                colors = listOf(colors.azulVariante, colors.topBarFin)
            )
        )
    }

    var claveVisible by remember { mutableStateOf(false) }
    var confirmarVisible by remember { mutableStateOf(false) }

    val rolesDisponibles = listOf(
        Triple(RolUsuario.CLIENTE, strings.rolClienteNombre, Icons.Rounded.Person),
        Triple(RolUsuario.RECEPCIONISTA, strings.rolRecepcionistaNombre, Icons.Rounded.SupportAgent),
        Triple(RolUsuario.TECNICO, strings.rolTecnicoNombre, Icons.Rounded.Build),
        Triple(RolUsuario.ADMINISTRADOR, strings.rolAdminNombre, Icons.Rounded.AdminPanelSettings)
    )

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(GrisFondo)
    ) {
        Box(
            modifier = Modifier
                .fillMaxWidth()
                .height(170.dp)
                .clip(RoundedCornerShape(bottomStart = 28.dp, bottomEnd = 28.dp))
                .background(
                    brush = Brush.verticalGradient(
                        colors = listOf(colors.topBarInicio, colors.topBarFin)
                    )
                )
        )

        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 20.dp, vertical = 20.dp)
        ) {
            IconButton(onClick = onVolver) {
                Icon(
                    imageVector = Icons.AutoMirrored.Rounded.ArrowBack,
                    contentDescription = strings.volver,
                    tint = colors.topBarTexto
                )
            }

            Text(
                text = strings.registroTitulo,
                color = colors.topBarTexto,
                fontSize = 24.sp,
                fontWeight = FontWeight.Bold,
                modifier = Modifier.padding(horizontal = 8.dp)
            )
            Text(
                text = strings.registroSubtitulo,
                color = colors.topBarSubtitulo,
                fontSize = 13.sp,
                fontWeight = pesoNormal,
                modifier = Modifier.padding(horizontal = 8.dp)
            )

            Spacer(modifier = Modifier.height(18.dp))

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(22.dp),
                border = BorderStroke(if (config.altoContraste) 1.5.dp else 1.dp, GrisBorde),
                colors = CardDefaults.cardColors(containerColor = GrisSuperficie)
            ) {
                Column(
                    modifier = Modifier.padding(20.dp),
                    verticalArrangement = Arrangement.spacedBy(10.dp)
                ) {
                    CampoRegistro(
                        valor = state.nombre,
                        onValorChange = onNombreChange,
                        etiqueta = "${strings.campoNombreCompleto} *",
                        icono = Icons.Rounded.Person,
                        error = state.errores.nombre
                    )

                    CampoRegistro(
                        valor = state.correo,
                        onValorChange = onCorreoChange,
                        etiqueta = "${strings.campoCorreo} *",
                        icono = Icons.Rounded.Email,
                        keyboardType = KeyboardType.Email,
                        error = state.errores.correo
                    )

                    CampoRegistro(
                        valor = state.telefono,
                        onValorChange = onTelefonoChange,
                        etiqueta = strings.campoTelefonoOpcional,
                        icono = Icons.Rounded.Phone,
                        keyboardType = KeyboardType.Phone,
                        error = state.errores.telefono
                    )

                    CampoRegistro(
                        valor = state.empresa,
                        onValorChange = onEmpresaChange,
                        etiqueta = strings.campoEmpresaOpcional,
                        icono = Icons.Rounded.Business
                    )

                    Text(
                        text = strings.registroTipoPerfil,
                        fontSize = 13.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = TextoOscuro,
                        modifier = Modifier.padding(top = 4.dp)
                    )

                    FlowRow(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalArrangement = Arrangement.spacedBy(8.dp)
                    ) {
                        rolesDisponibles.forEach { (rol, etiqueta, icono) ->
                            val activo = state.rol == rol
                            Surface(
                                shape = RoundedCornerShape(10.dp),
                                color = if (activo) colors.azulContenedor else colors.inputFondo,
                                border = BorderStroke(
                                    width = if (activo || config.altoContraste) 1.5.dp else 1.dp,
                                    color = if (activo) AzulVariante else GrisBorde
                                ),
                                modifier = Modifier
                                    .clip(RoundedCornerShape(10.dp))
                                    .clickable { onRolChange(rol) }
                            ) {
                                Row(
                                    modifier = Modifier.padding(horizontal = 12.dp, vertical = 8.dp),
                                    verticalAlignment = Alignment.CenterVertically
                                ) {
                                    Icon(
                                        imageVector = icono,
                                        contentDescription = null,
                                        tint = if (activo) colors.acentoBrillante else TextoSecundario,
                                        modifier = Modifier.size(16.dp)
                                    )
                                    Spacer(modifier = Modifier.width(6.dp))
                                    Text(
                                        text = etiqueta,
                                        fontSize = 12.sp,
                                        fontWeight = if (activo || config.textoNegrita) FontWeight.Bold else FontWeight.Medium,
                                        color = if (activo) colors.acentoBrillante else TextoSecundario
                                    )
                                }
                            }
                        }
                    }

                    CampoRegistro(
                        valor = state.clave,
                        onValorChange = onClaveChange,
                        etiqueta = strings.registroClaveLabel,
                        icono = Icons.Rounded.Lock,
                        keyboardType = KeyboardType.Password,
                        ocultarTexto = !claveVisible,
                        onToggleVisibilidad = { claveVisible = !claveVisible },
                        error = state.errores.clave
                    )

                    CampoRegistro(
                        valor = state.confirmarClave,
                        onValorChange = onConfirmarClaveChange,
                        etiqueta = "${strings.campoConfirmarClave} *",
                        icono = Icons.Rounded.Lock,
                        keyboardType = KeyboardType.Password,
                        ocultarTexto = !confirmarVisible,
                        onToggleVisibilidad = { confirmarVisible = !confirmarVisible },
                        error = state.errores.confirmarClave
                    )

                    Spacer(modifier = Modifier.height(6.dp))

                    Button(
                        onClick = onRegistrar,
                        enabled = !state.cargando,
                        shape = RoundedCornerShape(14.dp),
                        contentPadding = PaddingValues(0.dp),
                        colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                        modifier = Modifier
                            .fillMaxWidth()
                            .defaultMinSize(minHeight = 48.dp)
                            .clip(RoundedCornerShape(14.dp))
                            .then(fondoBotonPrincipal)
                    ) {
                        Icon(
                            imageVector = Icons.Rounded.PersonAdd,
                            contentDescription = null,
                            tint = textoSobreAcento,
                            modifier = Modifier.size(18.dp)
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(
                            text = strings.registroBtnSubmit,
                            color = textoSobreAcento,
                            fontSize = 15.sp,
                            fontWeight = FontWeight.SemiBold
                        )
                    }

                    TextButton(
                        onClick = onVolver,
                        modifier = Modifier.align(Alignment.CenterHorizontally)
                    ) {
                        Text(
                            text = strings.registroYaTienesCuenta,
                            color = AzulVariante,
                            fontSize = 13.sp,
                            fontWeight = if (config.textoNegrita) FontWeight.Bold else FontWeight.Medium
                        )
                    }
                }
            }
        }
    }
}

@Composable
private fun CampoRegistro(
    valor: String,
    onValorChange: (String) -> Unit,
    etiqueta: String,
    icono: ImageVector,
    keyboardType: KeyboardType = KeyboardType.Text,
    ocultarTexto: Boolean = false,
    onToggleVisibilidad: (() -> Unit)? = null,
    error: String? = null
) {
    val colors = LocalAppColors.current
    val config = LocalAppConfig.current
    val strings = LocalAppStrings.current

    OutlinedTextField(
        value = valor,
        onValueChange = onValorChange,
        label = { Text(etiqueta, fontSize = 13.sp) },
        isError = error != null,
        supportingText = error?.let { msg ->
            {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Rounded.ErrorOutline,
                        contentDescription = null,
                        tint = MaterialTheme.colorScheme.error,
                        modifier = Modifier.size(14.dp)
                    )
                    Spacer(modifier = Modifier.width(4.dp))
                    Text(msg, fontSize = 11.sp)
                }
            }
        },
        leadingIcon = {
            Icon(
                imageVector = icono,
                contentDescription = null,
                tint = if (error != null) MaterialTheme.colorScheme.error else AzulVariante,
                modifier = Modifier.size(20.dp)
            )
        },
        trailingIcon = when {
            onToggleVisibilidad != null -> {
                {
                    IconButton(onClick = onToggleVisibilidad) {
                        Icon(
                            imageVector = if (ocultarTexto) Icons.Rounded.Visibility else Icons.Rounded.VisibilityOff,
                            contentDescription = strings.mostrarClaveDesc,
                            tint = AzulVariante,
                            modifier = Modifier.size(20.dp)
                        )
                    }
                }
            }
            error != null -> {
                {
                    Icon(
                        imageVector = Icons.Rounded.ErrorOutline,
                        contentDescription = strings.errorIconoDesc,
                        tint = MaterialTheme.colorScheme.error,
                        modifier = Modifier.size(20.dp)
                    )
                }
            }
            else -> null
        },
        singleLine = true,
        visualTransformation = if (ocultarTexto) PasswordVisualTransformation() else VisualTransformation.None,
        keyboardOptions = KeyboardOptions(keyboardType = keyboardType),
        textStyle = TextStyle(
            fontSize = 14.sp,
            color = TextoOscuro,
            fontWeight = if (config.textoNegrita) FontWeight.Bold else FontWeight.Normal
        ),
        shape = RoundedCornerShape(12.dp),
        colors = OutlinedTextFieldDefaults.colors(
            focusedBorderColor = AzulVariante,
            unfocusedBorderColor = GrisBorde,
            focusedLabelColor = AzulVariante,
            unfocusedLabelColor = TextoSecundario,
            focusedContainerColor = colors.inputFondo,
            unfocusedContainerColor = colors.inputFondo,
            errorContainerColor = colors.inputFondo,
            cursorColor = AzulVariante
        ),
        modifier = Modifier.fillMaxWidth()
    )
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\theme\AppStrings.kt ====================

package com.example.macmovilcare.ui.theme

import androidx.compose.runtime.staticCompositionLocalOf
import com.example.macmovilcare.model.EstadoOrden
import com.example.macmovilcare.model.IdiomaApp
import com.example.macmovilcare.model.RolUsuario

data class AppStrings(
    // Roles y Bienvenida
    val bienvenido: String,
    val configurarPerfilHint: String,
    val cerrarSesion: String,
    val rolCliente: String,
    val rolRecepcionista: String,
    val rolTecnico: String,
    val rolAdministrador: String,

    // HomeScreen
    val tituloCliente: String,
    val subtituloCliente: String,
    val tituloRecepcionista: String,
    val subtituloRecepcionista: String,
    val tituloTecnico: String,
    val subtituloTecnico: String,
    val tituloAdmin: String,
    val subtituloAdmin: String,
    val kpiTotal: String,
    val kpiPendientes: String,
    val kpiEnTaller: String,
    val kpiListos: String,
    val filtroTodos: String,
    val fabNuevaSolicitud: String,
    val fabEscanearQr: String,
    val bannerNuevaSolicitudTitulo: String,
    val bannerListoBtn: String,
    val sinOrdenesEnVista: String,
    val alertaCotizacionesTitulo: String,
    val alertaCotizacionesSubtitulo: String,
    val historialOrdenes: String,
    val requiereAprobacion: String,
    val nuevaSolicitudTag: String,
    val verDetalle: String,
    val ingresoLabel: String,
    val ordenLabel: String,
    val equipoLabel: String,

    // Diálogos HomeScreen
    val validacionRetiroTitulo: String,
    val aceptar: String,
    val cancelar: String,
    val eliminar: String,
    val eliminarOrdenTitulo: String,
    val eliminarOrdenMensaje: String,

    // DetalleOrdenScreen
    val detalleOrdenDefault: String,
    val volver: String,
    val diagnosticoYComentarios: String,
    val pendienteRevisionTecnica: String,
    val paseDigitalQrTitulo: String,
    val qrRetiradoExito: String,
    val qrPresentarEnTaller: String,
    val qrSincronizadoNube: String,
    val elaborarCotizacionTitulo: String,
    val elaborarCotizacionSubtitulo: String,
    val labelDiagnosticoTecnico: String,
    val labelMontoCotizacion: String,
    val dolarHoy: String,
    val equivalenteUsd: String,
    val labelDetalleRepuestos: String,
    val evidenciaFotografica: String,
    val btnCamara: String,
    val btnGaleria: String,
    val archivoAdjunto: String,
    val errorCamposCotizacion: String,
    val btnEnviarCotizacion: String,
    val exitoCotizacionEnviada: String,
    val presupuestoReparacionTitulo: String,
    val referenciaUsd: String,
    val autorizacionLabel: String,
    val btnAprobarYGenerarQr: String,
    val btnRechazar: String,
    val soloClientePuedeAutorizar: String,
    val controlRecepcionistaTitulo: String,
    val controlRecepcionistaSubtitulo: String,
    val controlAdminTitulo: String,
    val controlAdminSubtitulo: String,
    val estadoActualLabel: String,
    val btnEliminarOrdenYEstado: String,
    val confirmarEliminarDetalleMsg: String,
    val btnSiEliminar: String,

    // Panel de Configuración y Perfil
    val configTitulo: String,
    val configSubtitulo: String,
    val editarPerfil: String,
    val editarPerfilTitulo: String,
    val editarPerfilSubtitulo: String,
    val btnGuardarCambios: String,
    val cambiarClaveOpcional: String,
    val seccionTipoUsuario: String,
    val subtituloTipoUsuario: String,
    val rolClienteDesc: String,
    val rolRecepcionistaDesc: String,
    val rolTecnicoDesc: String,
    val rolAdminDesc: String,
    val seccionIdioma: String,
    val seccionApariencia: String,
    val temaPredeterminado: String,
    val temaPredeterminadoDesc: String,
    val temaOscuro: String,
    val temaOscuroDesc: String,
    val temaClaro: String,
    val temaClaroDesc: String,
    val seccionAccesibilidad: String,
    val subTamanoYGrosor: String,
    val labelTamanoLetra: String,
    val tamanoNormal: String,
    val tamanoGrande: String,
    val tamanoMuyGrande: String,
    val vistaPreviaTexto: String,
    val labelTextoNegrita: String,
    val descTextoNegrita: String,
    val subContrasteYColor: String,
    val labelAltoContraste: String,
    val descAltoContraste: String,
    val labelFiltroDaltonismo: String,
    val daltonismoNinguno: String,
    val daltonismoProtanopia: String,
    val daltonismoTritanopia: String,
    val labelIndicadoresReforzados: String,
    val descIndicadoresReforzados: String,
    val subMovimiento: String,
    val labelReducirMovimiento: String,
    val descReducirMovimiento: String,
    val btnRestaurarDefecto: String,
    val btnListoConfig: String,

    // Campos compartidos Auth / Perfil
    val campoCorreo: String,
    val campoClave: String,
    val campoNombreCompleto: String,
    val campoTelefonoOpcional: String,
    val campoEmpresaOpcional: String,
    val campoClaveActual: String,
    val campoNuevaClave: String,
    val campoConfirmarClave: String,
    val campoConfirmarNuevaClave: String,
    val mostrarClaveDesc: String,
    val errorIconoDesc: String,
    val errorCorreoDesc: String,

    // Nombres cortos de rol
    val rolClienteNombre: String,
    val rolRecepcionistaNombre: String,
    val rolTecnicoNombre: String,
    val rolAdminNombre: String,

    // LoginScreen
    val loginLogoDesc: String,
    val loginSubtituloApp: String,
    val loginTitulo: String,
    val loginSubtituloCard: String,
    val loginCorreoPlaceholder: String,
    val loginOlvideClave: String,
    val loginBtnIngresar: String,
    val loginBtnCrearCuenta: String,
    val loginSeparadorGoogle: String,
    val loginConectandoGoogle: String,
    val loginBtnGoogle: String,
    val loginPerfilesDemo: String,

    // RegistroScreen
    val registroTitulo: String,
    val registroSubtitulo: String,
    val registroTipoPerfil: String,
    val registroClaveLabel: String,
    val registroBtnSubmit: String,
    val registroYaTienesCuenta: String,

    // RecuperarClaveScreen
    val recuperarTitulo: String,
    val recuperarSubtitulo: String,
    val recuperarPaso1Titulo: String,
    val recuperarPaso1Desc: String,
    val recuperarBtnEnviarCodigo: String,
    val recuperarPaso2Titulo: String,
    val recuperarCodigoLabel: String,
    val recuperarBtnActualizar: String,
    val recuperarExitoDefault: String,
    val recuperarBtnVolverLogin: String,

    // CrearSolicitudScreen
    val solicitudTitulo: String,
    val solicitudDatosEquipo: String,
    val solicitudSubtituloEquipo: String,
    val solicitudEquipoIdLabel: String,
    val solicitudDescripcionLabel: String,
    val solicitudBtnEnviar: String
) {
    fun nombreRol(rol: RolUsuario): String = when (rol) {
        RolUsuario.CLIENTE -> rolCliente
        RolUsuario.RECEPCIONISTA -> rolRecepcionista
        RolUsuario.TECNICO -> rolTecnico
        RolUsuario.ADMINISTRADOR -> rolAdministrador
    }

    fun nombreEstado(estado: EstadoOrden, esIngles: Boolean): String = if (esIngles) {
        when (estado) {
            EstadoOrden.INGRESADO -> "RECEIVED"
            EstadoOrden.EN_DIAGNOSTICO -> "IN DIAGNOSIS"
            EstadoOrden.COTIZADO_PENDIENTE -> "QUOTE PENDING"
            EstadoOrden.APROBADO -> "APPROVED"
            EstadoOrden.RECHAZADO -> "REJECTED"
            EstadoOrden.EN_REPARACION -> "IN REPAIR"
            EstadoOrden.LISTO_PARA_ENTREGA -> "READY FOR PICKUP"
            EstadoOrden.ENTREGADO -> "DELIVERED"
        }
    } else {
        estado.name.replace("_", " ")
    }
}

val StringsEspanol = AppStrings(
    bienvenido = "Bienvenido",
    configurarPerfilHint = "Configuración y tipo de usuario",
    cerrarSesion = "Cerrar sesión",
    rolCliente = "Cliente",
    rolRecepcionista = "Recepcionista",
    rolTecnico = "Técnico",
    rolAdministrador = "Administrador",

    tituloCliente = "Mis Equipos",
    subtituloCliente = "Portal de Cliente",
    tituloRecepcionista = "Mesón de Atención",
    subtituloRecepcionista = "Recepción y Entregas",
    tituloTecnico = "Taller Técnico",
    subtituloTecnico = "Órdenes Asignadas",
    tituloAdmin = "Panel Global",
    subtituloAdmin = "Administración de Taller",
    kpiTotal = "Total",
    kpiPendientes = "Pendientes",
    kpiEnTaller = "En Taller",
    kpiListos = "Listos",
    filtroTodos = "Todos",
    fabNuevaSolicitud = "Nueva Solicitud",
    fabEscanearQr = "Escanear QR Retiro",
    bannerNuevaSolicitudTitulo = "Nueva Solicitud Recibida",
    bannerListoBtn = "Listo",
    sinOrdenesEnVista = "No hay órdenes registradas en esta vista.",
    alertaCotizacionesTitulo = "Cotizaciones por Autorizar",
    alertaCotizacionesSubtitulo = "Revisa el diagnóstico técnico y aprueba el presupuesto.",
    historialOrdenes = "Historial de Órdenes",
    requiereAprobacion = "Requiere aprobación",
    nuevaSolicitudTag = "Nueva solicitud",
    verDetalle = "Ver detalle →",
    ingresoLabel = "Ingreso:",
    ordenLabel = "Orden",
    equipoLabel = "Equipo",

    validacionRetiroTitulo = "Validación de Retiro",
    aceptar = "Aceptar",
    cancelar = "Cancelar",
    eliminar = "Eliminar",
    eliminarOrdenTitulo = "Eliminar Orden",
    eliminarOrdenMensaje = "¿Deseas eliminar permanentemente esta orden y su estado actual?",

    detalleOrdenDefault = "Detalle de la Orden",
    volver = "Volver",
    diagnosticoYComentarios = "Diagnóstico y Comentarios",
    pendienteRevisionTecnica = "Pendiente de revisión técnica.",
    paseDigitalQrTitulo = "Pase Digital QR de Retiro",
    qrRetiradoExito = "Equipo retirado y validado exitosamente por el técnico.",
    qrPresentarEnTaller = "Presenta este código QR en el taller para que el técnico autorice el retiro de tu equipo.",
    qrSincronizadoNube = "SINCRONIZADO EN NUBE",
    elaborarCotizacionTitulo = "Elaborar Cotización y Diagnóstico",
    elaborarCotizacionSubtitulo = "Completa el informe técnico, presupuesto y evidencia fotográfica.",
    labelDiagnosticoTecnico = "Diagnóstico técnico de la falla",
    labelMontoCotizacion = "Monto de la Cotización ($ CLP)",
    dolarHoy = "Dólar hoy:",
    equivalenteUsd = "Equivalente:",
    labelDetalleRepuestos = "Detalle de repuestos y servicios",
    evidenciaFotografica = "Evidencia Fotográfica",
    btnCamara = "Cámara",
    btnGaleria = "Galería",
    archivoAdjunto = "Archivo adjunto:",
    errorCamposCotizacion = "Completa el diagnóstico, detalle y un monto válido.",
    btnEnviarCotizacion = "Enviar Cotización al Cliente",
    exitoCotizacionEnviada = "Cotización enviada al cliente.",
    presupuestoReparacionTitulo = "Presupuesto de Reparación",
    referenciaUsd = "Referencia USD:",
    autorizacionLabel = "Autorización:",
    btnAprobarYGenerarQr = "Aprobar y Generar QR",
    btnRechazar = "Rechazar",
    soloClientePuedeAutorizar = "Solo el cliente puede autorizar o rechazar este presupuesto.",
    controlRecepcionistaTitulo = "Control de Recepción",
    controlRecepcionistaSubtitulo = "Actualiza el avance de ingreso o entrega del equipo en mesón.",
    controlAdminTitulo = "Control de Administrador",
    controlAdminSubtitulo = "Gestiona manualmente el estado de la orden o elimínala del registro.",
    estadoActualLabel = "Estado actual:",
    btnEliminarOrdenYEstado = "Eliminar Orden y Estado",
    confirmarEliminarDetalleMsg = "Esta acción eliminará la orden y su historial de estados. ¿Continuar?",
    btnSiEliminar = "Sí, eliminar",

    configTitulo = "Preferencias de Perfil",
    configSubtitulo = "Edita tus datos, cambia rol, idioma, apariencia y accesibilidad",
    editarPerfil = "Editar perfil",
    editarPerfilTitulo = "Modificar Perfil",
    editarPerfilSubtitulo = "Actualiza tus datos personales y opcionalmente tu contraseña",
    btnGuardarCambios = "Guardar cambios",
    cambiarClaveOpcional = "Cambiar contraseña (opcional)",
    seccionTipoUsuario = "Tipo de cuenta / Rol activo",
    subtituloTipoUsuario = "Selecciona la vista entre Cliente, Recepcionista, Técnico y Administrador",
    rolClienteDesc = "Solicitar reparaciones y aprobar cotizaciones",
    rolRecepcionistaDesc = "Ingresar equipos en mesón, coordinar estados y validar QR",
    rolTecnicoDesc = "Diagnosticar equipos, cotizar y escanear QR",
    rolAdminDesc = "Panel global, KPIs y gestión de órdenes",
    seccionIdioma = "Idioma de la aplicación",
    seccionApariencia = "Apariencia",
    temaPredeterminado = "Predeterminado",
    temaPredeterminadoDesc = "Colores originales de la app",
    temaOscuro = "Modo Oscuro",
    temaOscuroDesc = "Fondo oscuro profundo",
    temaClaro = "Modo Claro",
    temaClaroDesc = "Fondo claro de día",
    seccionAccesibilidad = "Accesibilidad",
    subTamanoYGrosor = "Tamaño y grosor del texto",
    labelTamanoLetra = "Escalado de letras (sin cortar elementos)",
    tamanoNormal = "Normal",
    tamanoGrande = "Grande",
    tamanoMuyGrande = "Muy Grande",
    vistaPreviaTexto = "Vista previa: Diagnóstico técnico y estado de orden #101",
    labelTextoNegrita = "Activar texto en negrita",
    descTextoNegrita = "Aumenta el grosor de las fuentes para facilitar la lectura",
    subContrasteYColor = "Contraste y color",
    labelAltoContraste = "Aumentar contraste",
    descAltoContraste = "Maximiza el contraste entre texto, bordes y fondo",
    labelFiltroDaltonismo = "Filtro de color para daltonismo",
    daltonismoNinguno = "Sin filtro",
    daltonismoProtanopia = "Protanopía / Deuteranopía (Rojo-Verde)",
    daltonismoTritanopia = "Tritanopía (Azul-Amarillo)",
    labelIndicadoresReforzados = "No depender solo del color",
    descIndicadoresReforzados = "Agrega formas geométricas e íconos en estados y alertas",
    subMovimiento = "Reducir movimiento",
    labelReducirMovimiento = "Limitar animaciones y transiciones",
    descReducirMovimiento = "Evita transiciones bruscas que puedan distraer o marear",
    btnRestaurarDefecto = "Restaurar",
    btnListoConfig = "Guardar y Cerrar",
    campoCorreo = "Correo electrónico",
    campoClave = "Contraseña",
    campoNombreCompleto = "Nombre completo",
    campoTelefonoOpcional = "Teléfono (opcional)",
    campoEmpresaOpcional = "Empresa / Organización (opcional)",
    campoClaveActual = "Contraseña actual",
    campoNuevaClave = "Nueva contraseña",
    campoConfirmarClave = "Confirmar contraseña",
    campoConfirmarNuevaClave = "Confirmar nueva contraseña",
    mostrarClaveDesc = "Mostrar contraseña",
    errorIconoDesc = "Error",
    errorCorreoDesc = "Error en correo",

    rolClienteNombre = "Cliente",
    rolRecepcionistaNombre = "Recepcionista",
    rolTecnicoNombre = "Técnico",
    rolAdminNombre = "Administrador",

    loginLogoDesc = "Logo MCmovil Care",
    loginSubtituloApp = "Soporte Técnico Especializado",
    loginTitulo = "Iniciar Sesión",
    loginSubtituloCard = "Ingresa tus credenciales o crea una cuenta",
    loginCorreoPlaceholder = "nombre@cliente.com",
    loginOlvideClave = "¿Olvidaste tu contraseña?",
    loginBtnIngresar = "Ingresar al Sistema",
    loginBtnCrearCuenta = "Crear cuenta nueva",
    loginSeparadorGoogle = "o continúa con",
    loginConectandoGoogle = "Conectando con Google...",
    loginBtnGoogle = "Continuar con Google",
    loginPerfilesDemo = "Perfiles demo: @cliente.com · @recepcion.com · @tecnico.com · @admin.com",

    registroTitulo = "Crear Cuenta",
    registroSubtitulo = "Completa tus datos para ingresar a MCmovil Care",
    registroTipoPerfil = "Tipo de perfil",
    registroClaveLabel = "Contraseña (mín. 6 caracteres) *",
    registroBtnSubmit = "Registrarme e Ingresar",
    registroYaTienesCuenta = "¿Ya tienes cuenta? Inicia sesión",

    recuperarTitulo = "Recuperar Contraseña",
    recuperarSubtitulo = "Restablece tu acceso en 2 pasos",
    recuperarPaso1Titulo = "Paso 1 de 2 · Verifica tu correo",
    recuperarPaso1Desc = "Ingresa el correo de tu cuenta registrada o de un perfil demo (@cliente.com, @recepcion.com, @tecnico.com, @admin.com).",
    recuperarBtnEnviarCodigo = "Enviar código de verificación",
    recuperarPaso2Titulo = "Paso 2 de 2 · Nueva contraseña",
    recuperarCodigoLabel = "Código de 6 dígitos",
    recuperarBtnActualizar = "Actualizar contraseña",
    recuperarExitoDefault = "Contraseña restablecida.",
    recuperarBtnVolverLogin = "Volver a Iniciar Sesión",
    solicitudTitulo = "Nueva Solicitud",
    solicitudDatosEquipo = "Datos del Equipo",
    solicitudSubtituloEquipo = "Detalla el equipo y la falla que presenta para asignarlo a un técnico.",
    solicitudEquipoIdLabel = "ID o N° de Serie del Equipo",
    solicitudDescripcionLabel = "Descripción del problema o falla",
    solicitudBtnEnviar = "Enviar Solicitud a Taller"
)

val StringsEnglish = AppStrings(
    bienvenido = "Welcome",
    configurarPerfilHint = "Settings and account role",
    cerrarSesion = "Sign out",
    rolCliente = "Client",
    rolRecepcionista = "Receptionist",
    rolTecnico = "Technician",
    rolAdministrador = "Administrator",

    tituloCliente = "My Devices",
    subtituloCliente = "Client Portal",
    tituloRecepcionista = "Front Desk",
    subtituloRecepcionista = "Check-in & Pickups",
    tituloTecnico = "Tech Workshop",
    subtituloTecnico = "Assigned Orders",
    tituloAdmin = "Global Dashboard",
    subtituloAdmin = "Workshop Management",
    kpiTotal = "Total",
    kpiPendientes = "Pending",
    kpiEnTaller = "In Workshop",
    kpiListos = "Ready",
    filtroTodos = "All",
    fabNuevaSolicitud = "New Request",
    fabEscanearQr = "Scan Pickup QR",
    bannerNuevaSolicitudTitulo = "New Request Received",
    bannerListoBtn = "Done",
    sinOrdenesEnVista = "No orders registered in this view.",
    alertaCotizacionesTitulo = "Quotes Pending Approval",
    alertaCotizacionesSubtitulo = "Review the technical diagnosis and approve the budget.",
    historialOrdenes = "Order History",
    requiereAprobacion = "Approval required",
    nuevaSolicitudTag = "New request",
    verDetalle = "View details →",
    ingresoLabel = "Check-in:",
    ordenLabel = "Order",
    equipoLabel = "Device",

    validacionRetiroTitulo = "Pickup Validation",
    aceptar = "Accept",
    cancelar = "Cancel",
    eliminar = "Delete",
    eliminarOrdenTitulo = "Delete Order",
    eliminarOrdenMensaje = "Do you want to permanently delete this order and its current status?",

    detalleOrdenDefault = "Order Details",
    volver = "Back",
    diagnosticoYComentarios = "Diagnosis & Comments",
    pendienteRevisionTecnica = "Pending technical review.",
    paseDigitalQrTitulo = "Digital Pickup QR Pass",
    qrRetiradoExito = "Device picked up and validated successfully by the technician.",
    qrPresentarEnTaller = "Show this QR code at the workshop so the technician can authorize device pickup.",
    qrSincronizadoNube = "SYNCED IN CLOUD",
    elaborarCotizacionTitulo = "Create Quote & Diagnosis",
    elaborarCotizacionSubtitulo = "Complete the technical report, budget, and photo evidence.",
    labelDiagnosticoTecnico = "Technical fault diagnosis",
    labelMontoCotizacion = "Quote Amount ($ CLP)",
    dolarHoy = "USD today:",
    equivalenteUsd = "Equivalent:",
    labelDetalleRepuestos = "Parts and services details",
    evidenciaFotografica = "Photo Evidence",
    btnCamara = "Camera",
    btnGaleria = "Gallery",
    archivoAdjunto = "Attached file:",
    errorCamposCotizacion = "Complete the diagnosis, details, and a valid amount.",
    btnEnviarCotizacion = "Send Quote to Client",
    exitoCotizacionEnviada = "Quote sent to client.",
    presupuestoReparacionTitulo = "Repair Budget",
    referenciaUsd = "USD Reference:",
    autorizacionLabel = "Authorization:",
    btnAprobarYGenerarQr = "Approve & Generate QR",
    btnRechazar = "Reject",
    soloClientePuedeAutorizar = "Only the client can approve or reject this budget.",
    controlRecepcionistaTitulo = "Reception Control",
    controlRecepcionistaSubtitulo = "Update device check-in or front-desk pickup status.",
    controlAdminTitulo = "Administrator Control",
    controlAdminSubtitulo = "Manually manage the order status or remove it from records.",
    estadoActualLabel = "Current status:",
    btnEliminarOrdenYEstado = "Delete Order & Status",
    confirmarEliminarDetalleMsg = "This action will delete the order and its status history. Continue?",
    btnSiEliminar = "Yes, delete",

    configTitulo = "Profile Preferences",
    configSubtitulo = "Edit profile, switch role, language, appearance, and accessibility",
    editarPerfil = "Edit profile",
    editarPerfilTitulo = "Edit Profile",
    editarPerfilSubtitulo = "Update your personal details and optionally your password",
    btnGuardarCambios = "Save changes",
    cambiarClaveOpcional = "Change password (optional)",
    seccionTipoUsuario = "Account Type / Active Role",
    subtituloTipoUsuario = "Switch view between Client, Receptionist, Technician, and Administrator",
    rolClienteDesc = "Request repairs and approve quotes",
    rolRecepcionistaDesc = "Log front-desk check-ins, update status, and scan QR",
    rolTecnicoDesc = "Diagnose devices, quote, and scan QR",
    rolAdminDesc = "Global dashboard, KPIs, and order management",
    seccionIdioma = "App Language",
    seccionApariencia = "Appearance",
    temaPredeterminado = "Default",
    temaPredeterminadoDesc = "Original app colors",
    temaOscuro = "Dark Mode",
    temaOscuroDesc = "Deep dark background",
    temaClaro = "Light Mode",
    temaClaroDesc = "Bright daylight theme",
    seccionAccesibilidad = "Accessibility",
    subTamanoYGrosor = "Text Size & Weight",
    labelTamanoLetra = "Font scaling (without clipping elements)",
    tamanoNormal = "Normal",
    tamanoGrande = "Large",
    tamanoMuyGrande = "Extra Large",
    vistaPreviaTexto = "Preview: Technical diagnosis & status for Order #101",
    labelTextoNegrita = "Enable bold text",
    descTextoNegrita = "Increases font weight for easier reading",
    subContrasteYColor = "Contrast & Color",
    labelAltoContraste = "Increase contrast",
    descAltoContraste = "Maximizes contrast between text, borders, and background",
    labelFiltroDaltonismo = "Colorblind filter",
    daltonismoNinguno = "No filter",
    daltonismoProtanopia = "Protanopia / Deuteranopia (Red-Green)",
    daltonismoTritanopia = "Tritanopia (Blue-Yellow)",
    labelIndicadoresReforzados = "Do not rely on color alone",
    descIndicadoresReforzados = "Adds geometric shapes & icons to statuses and alerts",
    subMovimiento = "Reduce Motion",
    labelReducirMovimiento = "Limit animations & transitions",
    descReducirMovimiento = "Prevents abrupt transitions that may distract or cause discomfort",
    btnRestaurarDefecto = "Reset",
    btnListoConfig = "Save & Close",
    campoCorreo = "Email address",
    campoClave = "Password",
    campoNombreCompleto = "Full name",
    campoTelefonoOpcional = "Phone (optional)",
    campoEmpresaOpcional = "Company / Organization (optional)",
    campoClaveActual = "Current password",
    campoNuevaClave = "New password",
    campoConfirmarClave = "Confirm password",
    campoConfirmarNuevaClave = "Confirm new password",
    mostrarClaveDesc = "Show password",
    errorIconoDesc = "Error",
    errorCorreoDesc = "Email error",

    rolClienteNombre = "Client",
    rolRecepcionistaNombre = "Receptionist",
    rolTecnicoNombre = "Technician",
    rolAdminNombre = "Administrator",

    loginLogoDesc = "MCmovil Care logo",
    loginSubtituloApp = "Specialized Technical Support",
    loginTitulo = "Sign In",
    loginSubtituloCard = "Enter your credentials or create an account",
    loginCorreoPlaceholder = "name@cliente.com",
    loginOlvideClave = "Forgot your password?",
    loginBtnIngresar = "Sign In",
    loginBtnCrearCuenta = "Create new account",
    loginSeparadorGoogle = "or continue with",
    loginConectandoGoogle = "Connecting to Google...",
    loginBtnGoogle = "Continue with Google",
    loginPerfilesDemo = "Demo profiles: @cliente.com · @recepcion.com · @tecnico.com · @admin.com",

    registroTitulo = "Create Account",
    registroSubtitulo = "Fill in your details to access MCmovil Care",
    registroTipoPerfil = "Profile type",
    registroClaveLabel = "Password (min. 6 characters) *",
    registroBtnSubmit = "Sign Up & Enter",
    registroYaTienesCuenta = "Already have an account? Sign in",

    recuperarTitulo = "Reset Password",
    recuperarSubtitulo = "Restore your access in 2 steps",
    recuperarPaso1Titulo = "Step 1 of 2 · Verify your email",
    recuperarPaso1Desc = "Enter your registered email or a demo profile (@cliente.com, @recepcion.com, @tecnico.com, @admin.com).",
    recuperarBtnEnviarCodigo = "Send verification code",
    recuperarPaso2Titulo = "Step 2 of 2 · New password",
    recuperarCodigoLabel = "6-digit code",
    recuperarBtnActualizar = "Update password",
    recuperarExitoDefault = "Password reset.",
    recuperarBtnVolverLogin = "Back to Sign In",
    solicitudTitulo = "New Request",
    solicitudDatosEquipo = "Device Details",
    solicitudSubtituloEquipo = "Describe the device and the issue so it can be assigned to a technician.",
    solicitudEquipoIdLabel = "Device ID or Serial Number",
    solicitudDescripcionLabel = "Problem or fault description",
    solicitudBtnEnviar = "Send Request to Workshop"
)

fun obtenerStringsParaIdioma(idioma: IdiomaApp): AppStrings = when (idioma) {
    IdiomaApp.ES -> StringsEspanol
    IdiomaApp.EN -> StringsEnglish
}

val LocalAppStrings = staticCompositionLocalOf { StringsEspanol }

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\theme\Color.kt ====================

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

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\theme\MacmovilcareTheme.kt ====================

package com.example.macmovilcare.ui.theme

annotation class MacmovilcareTheme

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\theme\Theme.kt ====================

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

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\ui\theme\Type.kt ====================

package com.example.macmovilcare.ui.theme

import androidx.compose.material3.Typography
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.sp

// Set of Material typography styles to start with
val Typography = Typography(
    bodyLarge = TextStyle(
        fontFamily = FontFamily.Default,
        fontWeight = FontWeight.Normal,
        fontSize = 16.sp,
        lineHeight = 24.sp,
        letterSpacing = 0.5.sp
    )
    /* Other default text styles to override
    titleLarge = TextStyle(
        fontFamily = FontFamily.Default,
        fontWeight = FontWeight.Normal,
        fontSize = 22.sp,
        lineHeight = 28.sp,
        letterSpacing = 0.sp
    ),
    labelSmall = TextStyle(
        fontFamily = FontFamily.Default,
        fontWeight = FontWeight.Medium,
        fontSize = 11.sp,
        lineHeight = 16.sp,
        letterSpacing = 0.5.sp
    )
    */
)

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\viewmodel\AuthViewModel.kt ====================

package com.example.macmovilcare.viewmodel

import android.content.Context
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.example.macmovilcare.data.local.CuentaLocal
import com.example.macmovilcare.data.local.UserPreferences
import com.example.macmovilcare.model.*
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.UUID

class AuthViewModel(
    private val userPreferences: UserPreferences? = null
) : ViewModel() {

    private var preferenciasActivas: UserPreferences? = userPreferences
    private val emailRegex = Regex("^[A-Za-z0-9+_.-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$")
    private val cuentasLocales = mutableListOf<CuentaLocal>()
    private val random = SecureRandom()

    private val _uiState = MutableStateFlow(LoginUiState())
    val uiState: StateFlow<LoginUiState> = _uiState.asStateFlow()

    private val _registroState = MutableStateFlow(RegistroUiState())
    val registroState: StateFlow<RegistroUiState> = _registroState.asStateFlow()

    private val _recuperacionState = MutableStateFlow(RecuperacionUiState())
    val recuperacionState: StateFlow<RecuperacionUiState> = _recuperacionState.asStateFlow()

    private val _perfilState = MutableStateFlow(PerfilUiState())
    val perfilState: StateFlow<PerfilUiState> = _perfilState.asStateFlow()

    private val _rolActivo = MutableStateFlow(RolUsuario.CLIENTE)
    val rolActivo: StateFlow<RolUsuario> = _rolActivo.asStateFlow()

    private val _usuarioActual = MutableStateFlow<Usuario?>(null)
    val usuarioActual: StateFlow<Usuario?> = _usuarioActual.asStateFlow()

    private val _esSesionGoogle = MutableStateFlow(false)
    val esSesionGoogle: StateFlow<Boolean> = _esSesionGoogle.asStateFlow()

    init {
        preferenciasActivas?.let { prefs ->
            viewModelScope.launch {
                cargarCuentasDesdePreferencias(prefs)
            }
        }
    }

    fun inicializarPreferencias(context: Context) {
        if (preferenciasActivas == null) {
            val prefs = UserPreferences(context.applicationContext)
            preferenciasActivas = prefs
            viewModelScope.launch {
                cargarCuentasDesdePreferencias(prefs)
            }
        }
    }

    private suspend fun cargarCuentasDesdePreferencias(prefs: UserPreferences) {
        val guardadas = prefs.obtenerCuentas()
        if (guardadas.isNotEmpty()) {
            guardadas.forEach { cuenta ->
                val yaExiste = cuentasLocales.any {
                    it.id == cuenta.id || it.correo.equals(cuenta.correo, ignoreCase = true)
                }
                if (!yaExiste) {
                    cuentasLocales.add(cuenta)
                }
            }
        }
    }

    // ---------------------------------------------------------
    // HELPERS DE SEGURIDAD Y VALIDACIÓN (100% compatibles JVM)
    // ---------------------------------------------------------
    private fun generarSalt(): String {
        val bytes = ByteArray(16)
        random.nextBytes(bytes)
        return bytes.joinToString("") { "%02x".format(it) }
    }

    private fun hashearClave(clave: String, salt: String): String {
        val digest = MessageDigest.getInstance("SHA-256")
        val bytes = digest.digest("$salt:$clave".toByteArray(Charsets.UTF_8))
        return bytes.joinToString("") { "%02x".format(it) }
    }

    private fun esCorreoValido(correo: String): Boolean =
        emailRegex.matches(correo.trim())

    private fun esTelefonoValido(telefono: String): Boolean {
        val limpio = telefono.trim()
        if (limpio.isEmpty()) return true
        val soloDigitos = limpio.replace(" ", "").replace("-", "").replace("+", "")
        return soloDigitos.all { it.isDigit() } && soloDigitos.length in 8..15
    }

    private fun inferirCuentaDemoPorDominio(correoLimpio: String): Pair<RolUsuario, String>? = when {
        correoLimpio.endsWith("@cliente.com") -> RolUsuario.CLIENTE to "cliente123"
        correoLimpio.endsWith("@recepcion.com") -> RolUsuario.RECEPCIONISTA to "recepcion123"
        correoLimpio.endsWith("@tecnico.com") -> RolUsuario.TECNICO to "tecnico123"
        correoLimpio.endsWith("@admin.com") -> RolUsuario.ADMINISTRADOR to "admin123"
        else -> null
    }

    private fun capitalizarNombreDesdeCorreo(correo: String): String =
        correo.substringBefore("@")
            .replace(".", " ")
            .replace("_", " ")
            .split(" ")
            .filter { it.isNotBlank() }
            .joinToString(" ") { palabra -> palabra.replaceFirstChar { it.uppercase() } }
            .ifBlank { "Usuario" }

    private fun persistirCuentasAsync() {
        val snapshot = cuentasLocales.toList()
        viewModelScope.launch {
            preferenciasActivas?.guardarCuentas(snapshot)
        }
    }

    private fun cuentaAUsuario(cuenta: CuentaLocal): Usuario = Usuario(
        id = cuenta.id,
        nombre = cuenta.nombre,
        correo = cuenta.correo,
        rol = runCatching { RolUsuario.valueOf(cuenta.rol) }.getOrDefault(RolUsuario.CLIENTE),
        empresa = cuenta.empresa,
        telefono = cuenta.telefono
    )

    // ---------------------------------------------------------
    // LOGIN
    // ---------------------------------------------------------
    fun onCorreoChange(nuevoCorreo: String) {
        _uiState.update { estado ->
            estado.copy(
                correo = nuevoCorreo,
                errorGoogle = null,
                errores = estado.errores.copy(correo = null)
            )
        }
    }

    fun onClaveChange(nuevaClave: String) {
        _uiState.update { estado ->
            estado.copy(
                clave = nuevaClave,
                errorGoogle = null,
                errores = estado.errores.copy(clave = null)
            )
        }
    }

    fun seleccionarRolPrueba(rol: RolUsuario) {
        _rolActivo.value = rol
    }

    fun cambiarRolActivo(nuevoRol: RolUsuario) {
        // Cambia solo la vista activa sin sobrescribir el rol real de la cuenta guardada
        _rolActivo.value = nuevoRol
        val idSesion = _usuarioActual.value?.id ?: "USER-101"
        viewModelScope.launch {
            preferenciasActivas?.guardarSesion(usuarioId = idSesion, rol = nuevoRol.name)
        }
    }

    fun setCargandoGoogle(cargando: Boolean) {
        _uiState.update {
            it.copy(
                cargandoGoogle = cargando,
                errorGoogle = if (cargando) null else it.errorGoogle,
                errores = if (cargando) LoginErrores() else it.errores
            )
        }
    }

    fun setErrorGoogle(mensaje: String) {
        _uiState.update {
            it.copy(
                cargandoGoogle = false,
                errorGoogle = mensaje
            )
        }
    }

    fun completarLoginGoogle(
        correo: String,
        nombre: String,
        idToken: String,
        onLoginExitoso: (RolUsuario, String) -> Unit
    ) {
        val correoLimpio = correo.trim().lowercase()
        val idGoogle = "GOOGLE-$correoLimpio"
        val existente = cuentasLocales.find {
            it.id == idGoogle || it.correo.equals(correoLimpio, ignoreCase = true)
        }

        val usuario = if (existente != null) {
            cuentaAUsuario(existente)
        } else {
            val nuevo = Usuario(
                id = idGoogle,
                nombre = nombre.ifBlank { capitalizarNombreDesdeCorreo(correoLimpio) },
                correo = correoLimpio,
                rol = RolUsuario.CLIENTE
            )
            cuentasLocales.add(
                CuentaLocal(
                    id = nuevo.id,
                    nombre = nuevo.nombre,
                    correo = nuevo.correo,
                    rol = nuevo.rol.name,
                    claveHash = "",
                    salt = "",
                    esGoogle = true
                )
            )
            persistirCuentasAsync()
            nuevo
        }

        _rolActivo.value = usuario.rol
        _usuarioActual.value = usuario
        _esSesionGoogle.value = true
        _uiState.update {
            it.copy(
                correo = usuario.correo,
                clave = "",
                cargando = false,
                cargandoGoogle = false,
                errorGoogle = null,
                errores = LoginErrores()
            )
        }
        viewModelScope.launch {
            preferenciasActivas?.guardarSesionCompleta(usuario)
        }
        onLoginExitoso(usuario.rol, usuario.nombre)
    }

    fun validarYEntrar(onLoginExitoso: (RolUsuario, String) -> Unit) {
        val correoLimpio = _uiState.value.correo.trim().lowercase()
        val claveLimpia = _uiState.value.clave.trim()

        if (!esCorreoValido(correoLimpio)) {
            _uiState.update {
                it.copy(
                    errorGoogle = null,
                    errores = LoginErrores(correo = "Ingresa un correo válido (ej. nombre@cliente.com)")
                )
            }
            return
        }

        if (claveLimpia.isBlank()) {
            _uiState.update {
                it.copy(
                    errorGoogle = null,
                    errores = LoginErrores(clave = "Ingresa tu contraseña")
                )
            }
            return
        }

        // 1) Priorizar cuentas registradas localmente, Google o modificadas
        val cuentaGuardada = cuentasLocales.find { it.correo.equals(correoLimpio, ignoreCase = true) }
        if (cuentaGuardada != null) {
            if (cuentaGuardada.esGoogle) {
                _uiState.update {
                    it.copy(
                        errorGoogle = null,
                        errores = LoginErrores(
                            correo = "Esta cuenta está vinculada a Google. Usa \"Continuar con Google\"."
                        )
                    )
                }
                return
            }

            val hashIngresado = hashearClave(claveLimpia, cuentaGuardada.salt)
            if (hashIngresado == cuentaGuardada.claveHash) {
                val usuario = cuentaAUsuario(cuentaGuardada)
                _rolActivo.value = usuario.rol
                _usuarioActual.value = usuario
                _esSesionGoogle.value = false
                _uiState.update { it.copy(errorGoogle = null, errores = LoginErrores()) }
                viewModelScope.launch {
                    preferenciasActivas?.guardarSesionCompleta(usuario)
                }
                onLoginExitoso(usuario.rol, usuario.nombre)
            } else {
                _uiState.update {
                    it.copy(
                        errorGoogle = null,
                        errores = LoginErrores(clave = "Contraseña incorrecta para esta cuenta")
                    )
                }
            }
            return
        }

        // 2) Fallback institucional para los 4 dominios de prueba
        val demo = inferirCuentaDemoPorDominio(correoLimpio)
        if (demo == null) {
            _uiState.update {
                it.copy(
                    errorGoogle = null,
                    errores = LoginErrores(
                        correo = "Usa @cliente.com, @recepcion.com, @tecnico.com, @admin.com o regístrate"
                    )
                )
            }
            return
        }

        val (rolDemo, claveDemo) = demo
        if (claveLimpia != claveDemo) {
            val etiqueta = rolDemo.name.lowercase().replaceFirstChar { it.uppercase() }
            _uiState.update {
                it.copy(
                    errorGoogle = null,
                    errores = LoginErrores(clave = "Contraseña incorrecta para perfil $etiqueta")
                )
            }
            return
        }

        val usuarioDemo = Usuario(
            id = "USER-${correoLimpio.substringBefore("@").uppercase()}",
            nombre = capitalizarNombreDesdeCorreo(correoLimpio),
            correo = correoLimpio,
            rol = rolDemo
        )
        _rolActivo.value = rolDemo
        _usuarioActual.value = usuarioDemo
        _esSesionGoogle.value = false
        _uiState.update { it.copy(errorGoogle = null, errores = LoginErrores()) }
        viewModelScope.launch {
            preferenciasActivas?.guardarSesionCompleta(usuarioDemo)
        }
        onLoginExitoso(rolDemo, usuarioDemo.nombre)
    }

    fun iniciarSesion(onSuccess: () -> Unit) {
        val correo = _uiState.value.correo
        val clave = _uiState.value.clave

        val errorCorreo = if (correo.isBlank()) "El correo no puede estar vacío"
        else if (!esCorreoValido(correo)) "Formato de correo inválido" else null
        val errorClave = if (clave.isBlank()) "La contraseña no puede estar vacía" else null

        if (errorCorreo != null || errorClave != null) {
            _uiState.update {
                it.copy(errores = LoginErrores(correo = errorCorreo, clave = errorClave))
            }
            return
        }

        viewModelScope.launch {
            _uiState.update { it.copy(cargando = true, errorGoogle = null) }
            delay(1000)

            _esSesionGoogle.value = false
            preferenciasActivas?.guardarSesion(usuarioId = "USER-101", rol = _rolActivo.value.name)

            _uiState.update { it.copy(cargando = false) }
            onSuccess()
        }
    }

    // ---------------------------------------------------------
    // REGISTRO DE USUARIO
    // ---------------------------------------------------------
    fun limpiarRegistro() {
        _registroState.value = RegistroUiState()
    }

    fun onRegistroNombreChange(valor: String) {
        _registroState.update { it.copy(nombre = valor, errores = it.errores.copy(nombre = null)) }
    }

    fun onRegistroCorreoChange(valor: String) {
        _registroState.update { it.copy(correo = valor, errores = it.errores.copy(correo = null)) }
    }

    fun onRegistroTelefonoChange(valor: String) {
        _registroState.update { it.copy(telefono = valor, errores = it.errores.copy(telefono = null)) }
    }

    fun onRegistroEmpresaChange(valor: String) {
        _registroState.update { it.copy(empresa = valor) }
    }

    fun onRegistroRolChange(rol: RolUsuario) {
        _registroState.update { it.copy(rol = rol) }
    }

    fun onRegistroClaveChange(valor: String) {
        _registroState.update { it.copy(clave = valor, errores = it.errores.copy(clave = null)) }
    }

    fun onRegistroConfirmarClaveChange(valor: String) {
        _registroState.update { it.copy(confirmarClave = valor, errores = it.errores.copy(confirmarClave = null)) }
    }

    fun registrarUsuario(onRegistroExitoso: (RolUsuario, String) -> Unit) {
        val st = _registroState.value
        val nombreLimpio = st.nombre.trim()
        val correoLimpio = st.correo.trim().lowercase()
        val telefonoLimpio = st.telefono.trim()
        val empresaLimpia = st.empresa.trim().ifBlank { null }
        val claveLimpia = st.clave.trim()
        val confirmarLimpia = st.confirmarClave.trim()

        val errNombre = if (nombreLimpio.length < 3) "Ingresa tu nombre completo (mín. 3 caracteres)" else null
        val errCorreo = when {
            correoLimpio.isBlank() -> "El correo es obligatorio"
            !esCorreoValido(correoLimpio) -> "Formato de correo electrónico inválido"
            cuentasLocales.any { it.correo.equals(correoLimpio, ignoreCase = true) } ->
                "Este correo ya está registrado"
            else -> null
        }
        val errTelefono = if (!esTelefonoValido(telefonoLimpio)) {
            "Teléfono inválido (8 a 15 dígitos)"
        } else null
        val errClave = if (claveLimpia.length < 6) "La contraseña debe tener al menos 6 caracteres" else null
        val errConfirmar = if (confirmarLimpia != claveLimpia) "Las contraseñas no coinciden" else null

        if (listOf(errNombre, errCorreo, errTelefono, errClave, errConfirmar).any { it != null }) {
            _registroState.update {
                it.copy(
                    errores = RegistroErrores(
                        nombre = errNombre,
                        correo = errCorreo,
                        telefono = errTelefono,
                        clave = errClave,
                        confirmarClave = errConfirmar
                    )
                )
            }
            return
        }

        val salt = generarSalt()
        val hash = hashearClave(claveLimpia, salt)
        val nuevoId = "USR-${UUID.randomUUID().toString().take(8).uppercase()}"
        val nuevaCuenta = CuentaLocal(
            id = nuevoId,
            nombre = nombreLimpio,
            correo = correoLimpio,
            rol = st.rol.name,
            telefono = telefonoLimpio.ifBlank { null },
            empresa = empresaLimpia,
            claveHash = hash,
            salt = salt,
            esGoogle = false
        )
        cuentasLocales.add(nuevaCuenta)
        persistirCuentasAsync()

        val usuario = cuentaAUsuario(nuevaCuenta)
        _usuarioActual.value = usuario
        _rolActivo.value = usuario.rol
        _esSesionGoogle.value = false
        _uiState.update {
            it.copy(
                correo = usuario.correo,
                clave = "",
                errorGoogle = null,
                errores = LoginErrores()
            )
        }
        _registroState.value = RegistroUiState()

        viewModelScope.launch {
            preferenciasActivas?.guardarSesionCompleta(usuario)
        }
        onRegistroExitoso(usuario.rol, usuario.nombre)
    }

    // ---------------------------------------------------------
    // RECUPERACIÓN DE CONTRASEÑA (2 pasos)
    // ---------------------------------------------------------
    fun limpiarRecuperacion() {
        _recuperacionState.value = RecuperacionUiState(correo = _uiState.value.correo)
    }

    fun onRecuperacionCorreoChange(valor: String) {
        _recuperacionState.update { it.copy(correo = valor, errores = it.errores.copy(correo = null)) }
    }

    fun onRecuperacionCodigoChange(valor: String) {
        _recuperacionState.update {
            it.copy(
                codigoIngresado = valor.filter { c -> c.isDigit() }.take(6),
                errores = it.errores.copy(codigo = null)
            )
        }
    }

    fun onRecuperacionNuevaClaveChange(valor: String) {
        _recuperacionState.update { it.copy(nuevaClave = valor, errores = it.errores.copy(nuevaClave = null)) }
    }

    fun onRecuperacionConfirmarClaveChange(valor: String) {
        _recuperacionState.update { it.copy(confirmarNuevaClave = valor, errores = it.errores.copy(confirmarNuevaClave = null)) }
    }

    fun solicitarCodigoRecuperacion() {
        val correoLimpio = _recuperacionState.value.correo.trim().lowercase()
        if (!esCorreoValido(correoLimpio)) {
            _recuperacionState.update {
                it.copy(errores = RecuperacionErrores(correo = "Ingresa un correo electrónico válido"))
            }
            return
        }

        val cuentaLocal = cuentasLocales.find { it.correo.equals(correoLimpio, ignoreCase = true) }
        val esDemo = inferirCuentaDemoPorDominio(correoLimpio) != null

        if (cuentaLocal == null && !esDemo) {
            _recuperacionState.update {
                it.copy(errores = RecuperacionErrores(correo = "No encontramos una cuenta asociada a este correo"))
            }
            return
        }

        if (cuentaLocal?.esGoogle == true) {
            _recuperacionState.update {
                it.copy(errores = RecuperacionErrores(correo = "Esta cuenta usa Google Sign-In; gestiona tu clave en Google"))
            }
            return
        }

        val codigo = (100000 + random.nextInt(900000)).toString()
        _recuperacionState.update {
            it.copy(
                correo = correoLimpio,
                codigoGenerado = codigo,
                codigoIngresado = "",
                paso = 2,
                mensajeInfo = "Código enviado (simulación de correo): $codigo",
                errores = RecuperacionErrores()
            )
        }
    }

    fun confirmarRecuperacionClave() {
        val st = _recuperacionState.value
        val correoLimpio = st.correo.trim().lowercase()
        val codigo = st.codigoIngresado.trim()
        val nuevaClave = st.nuevaClave.trim()
        val confirmar = st.confirmarNuevaClave.trim()

        val errCodigo = when {
            codigo.length != 6 -> "Ingresa el código de 6 dígitos"
            codigo != st.codigoGenerado -> "El código no coincide"
            else -> null
        }
        val errNueva = if (nuevaClave.length < 6) "La nueva contraseña debe tener al menos 6 caracteres" else null
        val errConfirmar = if (confirmar != nuevaClave) "Las contraseñas no coinciden" else null

        if (errCodigo != null || errNueva != null || errConfirmar != null) {
            _recuperacionState.update {
                it.copy(
                    errores = RecuperacionErrores(
                        codigo = errCodigo,
                        nuevaClave = errNueva,
                        confirmarNuevaClave = errConfirmar
                    )
                )
            }
            return
        }

        val nuevoSalt = generarSalt()
        val nuevoHash = hashearClave(nuevaClave, nuevoSalt)
        val indice = cuentasLocales.indexOfFirst { it.correo.equals(correoLimpio, ignoreCase = true) }

        if (indice >= 0) {
            cuentasLocales[indice] = cuentasLocales[indice].copy(
                salt = nuevoSalt,
                claveHash = nuevoHash,
                esGoogle = false
            )
        } else {
            val rolInferido = inferirCuentaDemoPorDominio(correoLimpio)?.first ?: RolUsuario.CLIENTE
            cuentasLocales.add(
                CuentaLocal(
                    id = "USER-${correoLimpio.substringBefore("@").uppercase()}",
                    nombre = capitalizarNombreDesdeCorreo(correoLimpio),
                    correo = correoLimpio,
                    rol = rolInferido.name,
                    claveHash = nuevoHash,
                    salt = nuevoSalt
                )
            )
        }
        persistirCuentasAsync()

        _uiState.update {
            it.copy(
                correo = correoLimpio,
                clave = "",
                errores = LoginErrores()
            )
        }
        _recuperacionState.update {
            it.copy(
                completado = true,
                mensajeExito = "Contraseña actualizada correctamente. Ya puedes iniciar sesión.",
                errores = RecuperacionErrores()
            )
        }
    }

    // ---------------------------------------------------------
    // MODIFICACIÓN DE PERFIL
    // ---------------------------------------------------------
    fun prepararEdicionPerfil() {
        val actual = _usuarioActual.value
        _perfilState.value = PerfilUiState(
            nombre = actual?.nombre.orEmpty(),
            correo = actual?.correo ?: _uiState.value.correo,
            telefono = actual?.telefono.orEmpty(),
            empresa = actual?.empresa.orEmpty(),
            esSesionGoogle = _esSesionGoogle.value
        )
    }

    fun limpiarEstadoPerfil() {
        _perfilState.update { it.copy(mensajeExito = null, errores = PerfilErrores()) }
    }

    fun onPerfilNombreChange(valor: String) {
        _perfilState.update { it.copy(nombre = valor, mensajeExito = null, errores = it.errores.copy(nombre = null)) }
    }

    fun onPerfilCorreoChange(valor: String) {
        _perfilState.update { it.copy(correo = valor, mensajeExito = null, errores = it.errores.copy(correo = null)) }
    }

    fun onPerfilTelefonoChange(valor: String) {
        _perfilState.update { it.copy(telefono = valor, mensajeExito = null, errores = it.errores.copy(telefono = null)) }
    }

    fun onPerfilEmpresaChange(valor: String) {
        _perfilState.update { it.copy(empresa = valor, mensajeExito = null) }
    }

    fun onPerfilClaveActualChange(valor: String) {
        _perfilState.update { it.copy(claveActual = valor, mensajeExito = null, errores = it.errores.copy(claveActual = null)) }
    }

    fun onPerfilNuevaClaveChange(valor: String) {
        _perfilState.update { it.copy(nuevaClave = valor, mensajeExito = null, errores = it.errores.copy(nuevaClave = null)) }
    }

    fun onPerfilConfirmarClaveChange(valor: String) {
        _perfilState.update { it.copy(confirmarNuevaClave = valor, mensajeExito = null, errores = it.errores.copy(confirmarNuevaClave = null)) }
    }

    fun guardarCambiosPerfil(onExito: (String) -> Unit) {
        val st = _perfilState.value
        val actual = _usuarioActual.value
        val correoOriginal = (actual?.correo ?: _uiState.value.correo).trim().lowercase()

        val nombreLimpio = st.nombre.trim()
        val correoLimpio = st.correo.trim().lowercase()
        val telefonoLimpio = st.telefono.trim()
        val empresaLimpia = st.empresa.trim().ifBlank { null }

        val errNombre = if (nombreLimpio.length < 3) "El nombre debe tener al menos 3 caracteres" else null
        val errCorreo = when {
            correoLimpio.isBlank() -> "El correo no puede estar vacío"
            !esCorreoValido(correoLimpio) -> "Formato de correo electrónico inválido"
            cuentasLocales.any {
                it.correo.equals(correoLimpio, ignoreCase = true) &&
                        !it.correo.equals(correoOriginal, ignoreCase = true) &&
                        it.id != actual?.id
            } -> "Otro usuario ya utiliza este correo"
            else -> null
        }
        val errTelefono = if (!esTelefonoValido(telefonoLimpio)) {
            "Teléfono inválido (8 a 15 dígitos)"
        } else null

        val quiereCambiarClave = !_esSesionGoogle.value && (
                st.claveActual.isNotBlank() || st.nuevaClave.isNotBlank() || st.confirmarNuevaClave.isNotBlank()
                )

        var errClaveActual: String? = null
        var errNuevaClave: String? = null
        var errConfirmarClave: String? = null

        val idxExistente = cuentasLocales.indexOfFirst {
            (actual != null && it.id == actual.id) ||
                    it.correo.equals(correoOriginal, ignoreCase = true)
        }

        if (quiereCambiarClave) {
            val claveActualValida = if (idxExistente >= 0 && !cuentasLocales[idxExistente].esGoogle) {
                val c = cuentasLocales[idxExistente]
                hashearClave(st.claveActual.trim(), c.salt) == c.claveHash
            } else {
                val demo = inferirCuentaDemoPorDominio(correoOriginal)
                demo != null && st.claveActual.trim() == demo.second
            }

            errClaveActual = when {
                st.claveActual.isBlank() -> "Ingresa tu contraseña actual"
                !claveActualValida -> "La contraseña actual no es correcta"
                else -> null
            }
            errNuevaClave = if (st.nuevaClave.trim().length < 6) {
                "La nueva contraseña debe tener al menos 6 caracteres"
            } else null
            errConfirmarClave = if (st.confirmarNuevaClave.trim() != st.nuevaClave.trim()) {
                "Las contraseñas no coinciden"
            } else null
        }

        if (listOf(errNombre, errCorreo, errTelefono, errClaveActual, errNuevaClave, errConfirmarClave).any { it != null }) {
            _perfilState.update {
                it.copy(
                    errores = PerfilErrores(
                        nombre = errNombre,
                        correo = errCorreo,
                        telefono = errTelefono,
                        claveActual = errClaveActual,
                        nuevaClave = errNuevaClave,
                        confirmarNuevaClave = errConfirmarClave
                    )
                )
            }
            return
        }

        val idFinal = actual?.id ?: "USER-${correoLimpio.substringBefore("@").uppercase()}"
        val rolCuentaOriginal = when {
            idxExistente >= 0 -> cuentasLocales[idxExistente].rol
            else -> (actual?.rol ?: inferirCuentaDemoPorDominio(correoOriginal)?.first ?: RolUsuario.CLIENTE).name
        }

        val (saltFinal, hashFinal) = when {
            quiereCambiarClave -> {
                val s = generarSalt()
                s to hashearClave(st.nuevaClave.trim(), s)
            }
            idxExistente >= 0 -> cuentasLocales[idxExistente].salt to cuentasLocales[idxExistente].claveHash
            else -> {
                val s = generarSalt()
                val claveBase = inferirCuentaDemoPorDominio(correoOriginal)?.second ?: "cliente123"
                s to hashearClave(claveBase, s)
            }
        }

        val cuentaActualizada = CuentaLocal(
            id = idFinal,
            nombre = nombreLimpio,
            correo = correoLimpio,
            rol = rolCuentaOriginal,
            telefono = telefonoLimpio.ifBlank { null },
            empresa = empresaLimpia,
            claveHash = hashFinal,
            salt = saltFinal,
            esGoogle = _esSesionGoogle.value
        )

        if (idxExistente >= 0) {
            cuentasLocales[idxExistente] = cuentaActualizada
        } else {
            cuentasLocales.add(cuentaActualizada)
        }
        persistirCuentasAsync()

        val usuarioActualizado = cuentaAUsuario(cuentaActualizada)
        _usuarioActual.value = usuarioActualizado
        _uiState.update { it.copy(correo = usuarioActualizado.correo) }
        _perfilState.update {
            it.copy(
                nombre = usuarioActualizado.nombre,
                correo = usuarioActualizado.correo,
                telefono = usuarioActualizado.telefono.orEmpty(),
                empresa = usuarioActualizado.empresa.orEmpty(),
                claveActual = "",
                nuevaClave = "",
                confirmarNuevaClave = "",
                mensajeExito = "Perfil actualizado correctamente",
                errores = PerfilErrores()
            )
        }
        viewModelScope.launch {
            preferenciasActivas?.guardarSesionCompleta(usuarioActualizado)
        }
        onExito(usuarioActualizado.nombre)
    }

    fun cerrarSesion() {
        _esSesionGoogle.value = false
        _rolActivo.value = RolUsuario.CLIENTE
        _usuarioActual.value = null
        _perfilState.value = PerfilUiState()
        _uiState.update {
            it.copy(
                clave = "",
                cargando = false,
                cargandoGoogle = false,
                errorGoogle = null,
                errores = LoginErrores()
            )
        }
        viewModelScope.launch {
            preferenciasActivas?.cerrarSesion()
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\viewmodel\ConfiguracionViewModel.kt ====================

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

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\viewmodel\OrdenesViewModel.kt ====================

package com.example.macmovilcare.viewmodel

import android.app.Application
import android.content.Context
import android.net.ConnectivityManager
import android.net.Network
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.example.macmovilcare.data.local.AppDatabase
import com.example.macmovilcare.data.local.entity.OrdenEntity
import com.example.macmovilcare.data.remote.RetiroQrApiService
import com.example.macmovilcare.data.remote.RetrofitClient
import com.example.macmovilcare.data.remote.RetrofitIndicadoresClient
import com.example.macmovilcare.data.repository.MCmovilRepository
import com.example.macmovilcare.model.Cotizacion
import com.example.macmovilcare.model.EstadoOrden
import com.example.macmovilcare.model.Evidencia
import com.example.macmovilcare.model.OrdenTrabajo
import com.google.gson.Gson
import com.google.gson.reflect.TypeToken
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import java.io.File
import java.net.URI
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicBoolean

typealias MapaQrOrdenes = Map<String, String>

class OrdenesViewModel(
    application: Application,
    private val repositoryOverride: MCmovilRepository? = null
) : AndroidViewModel(application) {

    constructor(application: Application) : this(application, null)

    private val repository: MCmovilRepository by lazy {
        repositoryOverride ?: MCmovilRepository(
            ordenDao = AppDatabase.getDatabase(getApplication()).ordenDao(),
            apiService = RetrofitClient.apiService
        )
    }

    private val prefs = application.getSharedPreferences("mcmovil_cache", Context.MODE_PRIVATE)
    private val gson = Gson()
    private val semillaEvaluada = AtomicBoolean(false)

    private val _ordenes = MutableStateFlow<List<OrdenTrabajo>>(emptyList())
    val ordenes: StateFlow<List<OrdenTrabajo>> = _ordenes.asStateFlow()

    private val _ordenSeleccionada = MutableStateFlow<OrdenTrabajo?>(null)
    val ordenSeleccionada: StateFlow<OrdenTrabajo?> = _ordenSeleccionada.asStateFlow()

    private val _notificacionTecnico = MutableStateFlow<String?>(null)
    val notificacionTecnico: StateFlow<String?> = _notificacionTecnico.asStateFlow()

    private val _valorDolar = MutableStateFlow<Double>(
        prefs.getFloat("ultimo_dolar", 950.0f).toDouble()
    )
    val valorDolar: StateFlow<Double> = _valorDolar.asStateFlow()

    private val _urlsQrPorOrden = MutableStateFlow<MapaQrOrdenes>(emptyMap())
    val urlsQrPorOrden: StateFlow<MapaQrOrdenes> = _urlsQrPorOrden.asStateFlow()

    private val _resultadoEscaneoQr = MutableStateFlow<String?>(null)
    val resultadoEscaneoQr: StateFlow<String?> = _resultadoEscaneoQr.asStateFlow()

    // Sin precarga fija de #101: las cotizaciones semilla llegan desde Room en insertarSemillasIniciales()
    private val cotizacionesMap = ConcurrentHashMap<String, Cotizacion>()
    private val evidenciasMap = ConcurrentHashMap<String, List<Evidencia>>()

    private val connectivityManager =
        application.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
    private val networkCallback = object : ConnectivityManager.NetworkCallback() {
        override fun onAvailable(network: Network) {
            cargarValorDolar()
        }
    }

    init {
        cargarEvidenciasDesdePreferencias()
        sincronizarYObservarOrdenes()
        cargarValorDolar()
        try {
            connectivityManager.registerDefaultNetworkCallback(networkCallback)
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }

    private fun cargarEvidenciasDesdePreferencias() {
        runCatching {
            val json = prefs.getString(KEY_EVIDENCIAS_JSON, null)
            if (!json.isNullOrBlank()) {
                val listaTipo = TypeToken.getParameterized(List::class.java, Evidencia::class.java).type
                val tipo = TypeToken.getParameterized(Map::class.java, String::class.java, listaTipo).type
                val recuperadas: Map<String, List<Evidencia?>>? = gson.fromJson(json, tipo)
                recuperadas?.forEach { (ordenId, lista) ->
                    val limpias = lista.filterNotNull()
                    if (limpias.isNotEmpty()) {
                        evidenciasMap[ordenId] = limpias
                    }
                }
            }
        }
    }

    private fun persistirEvidencias() {
        runCatching {
            val snapshot = HashMap<String, List<Evidencia>>()
            evidenciasMap.forEach { (k, v) -> snapshot[k] = v.toList() }
            prefs.edit().putString(KEY_EVIDENCIAS_JSON, gson.toJson(snapshot)).apply()
        }
    }

    private fun borrarArchivosLocales(evidencias: List<Evidencia>) {
        val dirEvidencias = runCatching {
            File(getApplication<Application>().filesDir, "evidencias").canonicalPath
        }.getOrNull() ?: return

        evidencias.forEach { ev ->
            runCatching {
                if (ev.urlImagenOPathLocal.startsWith("file://")) {
                    val path = URI(ev.urlImagenOPathLocal).path ?: return@runCatching
                    val archivo = File(path)
                    if (archivo.canonicalPath.startsWith(dirEvidencias) && archivo.exists()) {
                        archivo.delete()
                    }
                }
            }
        }
    }

    private fun estadoTieneQr(estado: EstadoOrden): Boolean = when (estado) {
        EstadoOrden.APROBADO,
        EstadoOrden.EN_REPARACION,
        EstadoOrden.LISTO_PARA_ENTREGA,
        EstadoOrden.ENTREGADO -> true
        else -> false
    }

    private suspend fun insertarSemillasIniciales() {
        repository.guardarOrdenLocal(
            OrdenEntity(
                id = "101",
                equipoId = "EQ-550",
                clienteId = "CLI-01",
                fechaIngreso = "10-10-2026",
                estado = "COTIZADO_PENDIENTE",
                diagnostico = "Falla en la tarjeta de video y suciedad interna.",
                montoCotizacion = 45000.0,
                detalleCotizacion = "Limpieza profunda + cambio de componente electrónico"
            )
        )
        repository.guardarOrdenLocal(
            OrdenEntity(
                id = "102",
                equipoId = "EQ-720",
                clienteId = "CLI-01",
                fechaIngreso = "14-10-2026",
                estado = "EN_REPARACION",
                diagnostico = "Mantención preventiva y cambio de batería."
            )
        )
    }

    private fun estadoAutorizacionSegunOrden(estadoOrden: EstadoOrden): String {
        return when (estadoOrden) {
            EstadoOrden.APROBADO,
            EstadoOrden.EN_REPARACION,
            EstadoOrden.LISTO_PARA_ENTREGA,
            EstadoOrden.ENTREGADO -> "APROBADO"
            EstadoOrden.RECHAZADO -> "RECHAZADO"
            else -> "PENDIENTE"
        }
    }

    private fun sincronizarYObservarOrdenes() {
        val syncJob = viewModelScope.launch(Dispatchers.IO) {
            runCatching { repository.sincronizarOrdenes() }
        }

        viewModelScope.launch(Dispatchers.IO) {
            try {
                repository.todasLasOrdenes.collect { entidades ->
                    val listaFinal = if (entidades.isEmpty()) {
                        val debeEvaluarSemilla = semillaEvaluada.compareAndSet(false, true)
                        if (debeEvaluarSemilla && !prefs.getBoolean(KEY_SEMILLAS_INSERTADAS, false)) {
                            syncJob.join()
                            prefs.edit().putBoolean(KEY_SEMILLAS_INSERTADAS, true).apply()
                            val actualesTrasSync = repository.todasLasOrdenes.first()
                            if (actualesTrasSync.isEmpty()) {
                                insertarSemillasIniciales()
                                return@collect
                            }
                            actualesTrasSync
                        } else {
                            emptyList()
                        }
                    } else {
                        if (semillaEvaluada.compareAndSet(false, true) &&
                            !prefs.getBoolean(KEY_SEMILLAS_INSERTADAS, false)
                        ) {
                            prefs.edit().putBoolean(KEY_SEMILLAS_INSERTADAS, true).apply()
                        }
                        entidades
                    }

                    val listaMapeada = listaFinal.map { entidad ->
                        val estadoOrden = runCatching {
                            EstadoOrden.valueOf(entidad.estado.uppercase(Locale.ROOT))
                        }.getOrDefault(EstadoOrden.INGRESADO)

                        if (estadoTieneQr(estadoOrden)) {
                            _urlsQrPorOrden.update { actual ->
                                if (actual.containsKey(entidad.id)) {
                                    actual
                                } else {
                                    actual + (entidad.id to RetiroQrApiService.construirUrlImagenQr(entidad.id))
                                }
                            }
                        } else {
                            _urlsQrPorOrden.update { actual ->
                                if (actual.containsKey(entidad.id)) actual - entidad.id else actual
                            }
                        }

                        val cotizacionBase = cotizacionesMap[entidad.id]
                            ?: entidad.montoCotizacion?.takeIf { it > 0.0 }?.let { monto ->
                                Cotizacion(
                                    id = "COT-${entidad.id}",
                                    montoTotal = monto,
                                    detalleServicios = entidad.detalleCotizacion ?: "Servicio técnico",
                                    requiereAutorizacion = true,
                                    estadoAutorizacion = "PENDIENTE"
                                )
                            }

                        val cotizacionSincronizada = cotizacionBase?.let { cot ->
                            val montoFinal = entidad.montoCotizacion?.takeIf { it > 0.0 } ?: cot.montoTotal
                            val detalleFinal = entidad.detalleCotizacion?.takeIf { it.isNotBlank() } ?: cot.detalleServicios
                            cot.copy(
                                montoTotal = montoFinal,
                                detalleServicios = detalleFinal,
                                estadoAutorizacion = estadoAutorizacionSegunOrden(estadoOrden)
                            )
                        }

                        OrdenTrabajo(
                            id = entidad.id,
                            equipoId = entidad.equipoId,
                            clienteId = entidad.clienteId,
                            fechaIngreso = entidad.fechaIngreso,
                            estado = estadoOrden,
                            diagnostico = entidad.diagnostico,
                            cotizacion = cotizacionSincronizada,
                            evidencias = evidenciasMap[entidad.id] ?: emptyList()
                        )
                    }

                    _ordenes.value = listaMapeada
                    _ordenSeleccionada.update { actual ->
                        actual?.let { sel -> listaMapeada.find { it.id == sel.id } }
                    }
                }
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    fun seleccionarOrden(ordenId: String) {
        val encontrada = _ordenes.value.find { it.id == ordenId }
        _ordenSeleccionada.value = encontrada

        if (encontrada != null && estadoTieneQr(encontrada.estado)) {
            val urlQr = RetiroQrApiService.construirUrlImagenQr(ordenId)
            _urlsQrPorOrden.update { it + (ordenId to urlQr) }
        }

        sincronizarQrDesdeNube(ordenId)
    }

    fun sincronizarQrDesdeNube(ordenId: String) {
        viewModelScope.launch(Dispatchers.IO) {
            val ticket = RetiroQrApiService.consultarTicketRemoto(ordenId)
            if (ticket != null && ticket.aprobadoPorCliente) {
                val urlQr = RetiroQrApiService.construirUrlImagenQr(ordenId, ticket.tokenRetiro)
                _urlsQrPorOrden.update { it + (ordenId to urlQr) }
                if (ticket.retiradoConfirmado) {
                    repository.actualizarEstadoOrden(ordenId, EstadoOrden.ENTREGADO.name)
                }
            }
        }
    }

    fun responderCotizacion(ordenId: String, aprobada: Boolean) {
        val nuevoEstado = if (aprobada) "APROBADO" else "RECHAZADO"

        synchronized(cotizacionesMap) {
            cotizacionesMap[ordenId]?.let { cot ->
                cotizacionesMap[ordenId] = cot.copy(estadoAutorizacion = nuevoEstado)
            }
        }

        if (aprobada) {
            val urlQrInmediata = RetiroQrApiService.construirUrlImagenQr(ordenId)
            _urlsQrPorOrden.update { it + (ordenId to urlQrInmediata) }
        } else {
            _urlsQrPorOrden.update { it - ordenId }
        }

        viewModelScope.launch(Dispatchers.IO) {
            val exitoRemoto = repository.responderCotizacionRemota(
                token = TOKEN_ACADEMICO,
                ordenId = ordenId,
                nuevoEstado = nuevoEstado
            )
            if (!exitoRemoto) {
                repository.actualizarEstadoOrden(ordenId, nuevoEstado)
            }

            if (aprobada) {
                val ticket = RetiroQrApiService.registrarAprobacionYGenerarTicket(ordenId)
                val urlQr = RetiroQrApiService.construirUrlImagenQr(ordenId, ticket.tokenRetiro)
                _urlsQrPorOrden.update { it + (ordenId to urlQr) }
            }
        }
    }

    fun procesarQrEscaneadoPorTecnico(qrContenido: String) {
        val partes = qrContenido.trim().split("|")
        if (partes.size == 3 && partes[0] == "MCMOVIL") {
            val idQr = partes[1].trim()
            val ordenLocal = _ordenes.value.find { it.id == idQr }
            if (ordenLocal?.estado == EstadoOrden.ENTREGADO) {
                _resultadoEscaneoQr.value =
                    "Error: Este QR ya fue utilizado para retirar la Orden #$idQr."
                return
            }
        }

        viewModelScope.launch(Dispatchers.IO) {
            val resultado = RetiroQrApiService.validarYConfirmarRetiroPorQr(qrContenido)
            resultado.onSuccess { ordenIdConfirmada ->
                repository.actualizarEstadoOrden(ordenIdConfirmada, EstadoOrden.ENTREGADO.name)
                _resultadoEscaneoQr.value =
                    "Retiro aprobado con éxito para Orden #$ordenIdConfirmada (Estado: ENTREGADO)."
            }.onFailure { error ->
                _resultadoEscaneoQr.value = "Error: ${error.message}"
            }
        }
    }

    fun limpiarResultadoEscaneoQr() {
        _resultadoEscaneoQr.value = null
    }

    fun eliminarOrden(ordenId: String) {
        viewModelScope.launch(Dispatchers.IO) {
            val exitoRemoto = repository.eliminarOrden(token = TOKEN_ACADEMICO, ordenId = ordenId)
            val sigueEnRoom = runCatching {
                repository.todasLasOrdenes.first().any { it.id == ordenId }
            }.getOrDefault(false)

            // Limpia memoria, preferencias y archivos locales solo si el borrado se confirmó
            if (exitoRemoto || !sigueEnRoom) {
                cotizacionesMap.remove(ordenId)
                val evidenciasEliminadas = evidenciasMap.remove(ordenId)
                if (evidenciasEliminadas != null) {
                    borrarArchivosLocales(evidenciasEliminadas)
                    persistirEvidencias()
                }
                _urlsQrPorOrden.update { it - ordenId }
                _ordenSeleccionada.update { actual ->
                    if (actual?.id == ordenId) null else actual
                }
            }
        }
    }

    fun cambiarEstadoOrdenAdmin(ordenId: String, nuevoEstado: EstadoOrden) {
        if (!estadoTieneQr(nuevoEstado)) {
            _urlsQrPorOrden.update { it - ordenId }
        }
        viewModelScope.launch(Dispatchers.IO) {
            val exitoRemoto = repository.responderCotizacionRemota(
                token = TOKEN_ACADEMICO,
                ordenId = ordenId,
                nuevoEstado = nuevoEstado.name
            )
            if (!exitoRemoto) {
                repository.actualizarEstadoOrden(ordenId, nuevoEstado.name)
            }
        }
    }

    fun dispararNotificacionNuevaSolicitud(equipoId: String, descripcion: String) {
        _notificacionTecnico.value = "Nueva solicitud recibida para equipo $equipoId: $descripcion"
    }

    fun limpiarNotificacion() {
        _notificacionTecnico.value = null
    }

    fun responderSolicitudComoTecnico(
        ordenId: String,
        diagnostico: String,
        monto: Double,
        detalles: String,
        uriFoto: String? = null
    ) {
        cotizacionesMap[ordenId] = Cotizacion(
            id = "COT-$ordenId",
            montoTotal = monto,
            detalleServicios = detalles,
            requiereAutorizacion = true,
            estadoAutorizacion = "PENDIENTE"
        )

        if (!uriFoto.isNullOrBlank()) {
            val nuevaEvidencia = Evidencia(
                id = "EV-${System.currentTimeMillis()}",
                ordenId = ordenId,
                urlImagenOPathLocal = uriFoto,
                descripcion = "Evidencia técnica adjunta",
                fechaRegistro = SimpleDateFormat("dd-MM-yyyy", Locale.getDefault()).format(Date())
            )
            val listaActualizada = synchronized(evidenciasMap) {
                val listaActual = evidenciasMap[ordenId]?.toMutableList() ?: mutableListOf()
                listaActual.add(nuevaEvidencia)
                evidenciasMap[ordenId] = listaActual
                persistirEvidencias()
                listaActual.toList()
            }
            _ordenes.update { lista ->
                lista.map { orden ->
                    if (orden.id == ordenId) orden.copy(evidencias = listaActualizada) else orden
                }
            }
            _ordenSeleccionada.update { actual ->
                if (actual?.id == ordenId) actual.copy(evidencias = listaActualizada) else actual
            }
        }

        viewModelScope.launch(Dispatchers.IO) {
            val exitoRemoto = repository.enviarCotizacionTecnico(
                token = TOKEN_ACADEMICO,
                ordenId = ordenId,
                diagnostico = diagnostico,
                montoTotal = monto,
                detallesServicios = detalles
            )
            if (!exitoRemoto) {
                val actual = _ordenes.value.find { it.id == ordenId }
                if (actual != null) {
                    repository.guardarOrdenLocal(
                        OrdenEntity(
                            id = actual.id,
                            equipoId = actual.equipoId,
                            clienteId = actual.clienteId,
                            fechaIngreso = actual.fechaIngreso,
                            estado = "COTIZADO_PENDIENTE",
                            diagnostico = diagnostico,
                            montoCotizacion = monto,
                            detalleCotizacion = detalles
                        )
                    )
                }
            }
        }
    }

    fun cargarValorDolar() {
        viewModelScope.launch(Dispatchers.IO) {
            try {
                val response = RetrofitIndicadoresClient.apiService.obtenerIndicadores()
                val nuevoValor = response.dolar.valor
                _valorDolar.value = nuevoValor
                prefs.edit().putFloat("ultimo_dolar", nuevoValor.toFloat()).apply()
            } catch (e: Exception) {
                e.printStackTrace()
            }
        }
    }

    override fun onCleared() {
        super.onCleared()
        try {
            connectivityManager.unregisterNetworkCallback(networkCallback)
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }

    private companion object {
        const val KEY_SEMILLAS_INSERTADAS = "semillas_insertadas"
        const val KEY_EVIDENCIAS_JSON = "evidencias_por_orden_json"
        const val TOKEN_ACADEMICO = "token-academico-simulacion"
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\java\com\example\macmovilcare\viewmodel\SolicitudViewModel.kt ====================

package com.example.macmovilcare.viewmodel

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.example.macmovilcare.data.local.AppDatabase
import com.example.macmovilcare.data.local.entity.OrdenEntity
import com.example.macmovilcare.data.remote.RetrofitClient
import com.example.macmovilcare.data.repository.MCmovilRepository
import com.example.macmovilcare.model.SolicitudErrores
import com.example.macmovilcare.model.SolicitudUiState
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.UUID

class SolicitudViewModel(application: Application) : AndroidViewModel(application) {

    private val repository: MCmovilRepository by lazy {
        val dao = AppDatabase.getDatabase(getApplication()).ordenDao()
        MCmovilRepository(ordenDao = dao, apiService = RetrofitClient.apiService)
    }

    private val _uiState = MutableStateFlow(SolicitudUiState())
    val uiState: StateFlow<SolicitudUiState> = _uiState.asStateFlow()

    fun onEquipoIdChange(nuevoEquipoId: String) {
        _uiState.update {
            it.copy(
                equipoId = nuevoEquipoId,
                mensajeExito = null,
                errores = it.errores.copy(equipoId = null)
            )
        }
    }

    fun onDescripcionChange(nuevaDescripcion: String) {
        _uiState.update {
            it.copy(
                descripcionProblema = nuevaDescripcion,
                mensajeExito = null,
                errores = it.errores.copy(descripcionProblema = null)
            )
        }
    }

    fun limpiarFormulario() {
        _uiState.value = SolicitudUiState()
    }

    fun enviarSolicitud(
        token: String = "token-academico-simulacion",
        clienteId: String = "CLI-01",
        onExito: (String, String) -> Unit = { _, _ -> }
    ) {
        val equipoId = _uiState.value.equipoId.trim()
        val descripcion = _uiState.value.descripcionProblema.trim()

        val errorEquipo = if (equipoId.isBlank()) "Debe ingresar el ID o N° de serie del equipo" else null
        val errorDescripcion = if (descripcion.isBlank()) "Debe detallar el problema reportado" else null

        if (errorEquipo != null || errorDescripcion != null) {
            _uiState.update {
                it.copy(
                    errores = SolicitudErrores(
                        equipoId = errorEquipo,
                        descripcionProblema = errorDescripcion
                    )
                )
            }
            return
        }

        viewModelScope.launch {
            _uiState.update { it.copy(cargando = true, mensajeExito = null) }
            try {
                val exitoRemoto = withContext(Dispatchers.IO) {
                    val enviado = repository.enviarNuevaSolicitud(
                        token = token,
                        equipoId = equipoId,
                        descripcionProblema = descripcion,
                        clienteId = clienteId
                    )
                    if (!enviado) {
                        val nuevoId = UUID.randomUUID().toString().replace("-", "").take(6).uppercase()
                        val fechaActual = SimpleDateFormat("dd-MM-yyyy", Locale.getDefault()).format(Date())
                        repository.guardarOrdenLocal(
                            OrdenEntity(
                                id = nuevoId,
                                equipoId = equipoId,
                                clienteId = clienteId,
                                fechaIngreso = fechaActual,
                                estado = "INGRESADO",
                                diagnostico = descripcion
                            )
                        )
                    }
                    enviado
                }

                _uiState.update {
                    it.copy(
                        equipoId = "",
                        descripcionProblema = "",
                        mensajeExito = if (exitoRemoto) {
                            "Solicitud enviada y sincronizada con taller."
                        } else {
                            "Sin conexión: solicitud guardada localmente en el equipo."
                        }
                    )
                }
                onExito(equipoId, descripcion)
            } finally {
                _uiState.update { it.copy(cargando = false) }
            }
        }
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\res\drawable\ic_launcher_background.xml ====================

<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path
        android:fillColor="#3DDC84"
        android:pathData="M0,0h108v108h-108z" />
    <path
        android:fillColor="#00000000"
        android:pathData="M9,0L9,108"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M19,0L19,108"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M29,0L29,108"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M39,0L39,108"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M49,0L49,108"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M59,0L59,108"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M69,0L69,108"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M79,0L79,108"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M89,0L89,108"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M99,0L99,108"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M0,9L108,9"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M0,19L108,19"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M0,29L108,29"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M0,39L108,39"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M0,49L108,49"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M0,59L108,59"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M0,69L108,69"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M0,79L108,79"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M0,89L108,89"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M0,99L108,99"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M19,29L89,29"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M19,39L89,39"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M19,49L89,49"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M19,59L89,59"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M19,69L89,69"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M19,79L89,79"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M29,19L29,89"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M39,19L39,89"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M49,19L49,89"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M59,19L59,89"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M69,19L69,89"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
    <path
        android:fillColor="#00000000"
        android:pathData="M79,19L79,89"
        android:strokeWidth="0.8"
        android:strokeColor="#33FFFFFF" />
</vector>

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\res\drawable\ic_launcher_foreground.xml ====================

<vector xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:pathData="M31,63.928c0,0 6.4,-11 12.1,-13.1c7.2,-2.6 26,-1.4 26,-1.4l38.1,38.1L107,108.928l-32,-1L31,63.928z">
        <aapt:attr name="android:fillColor">
            <gradient
                android:endX="85.84757"
                android:endY="92.4963"
                android:startX="42.9492"
                android:startY="49.59793"
                android:type="linear">
                <item
                    android:color="#44000000"
                    android:offset="0.0" />
                <item
                    android:color="#00000000"
                    android:offset="1.0" />
            </gradient>
        </aapt:attr>
    </path>
    <path
        android:fillColor="#FFFFFF"
        android:fillType="nonZero"
        android:pathData="M65.3,45.828l3.8,-6.6c0.2,-0.4 0.1,-0.9 -0.3,-1.1c-0.4,-0.2 -0.9,-0.1 -1.1,0.3l-3.9,6.7c-6.3,-2.8 -13.4,-2.8 -19.7,0l-3.9,-6.7c-0.2,-0.4 -0.7,-0.5 -1.1,-0.3C38.8,38.328 38.7,38.828 38.9,39.228l3.8,6.6C36.2,49.428 31.7,56.028 31,63.928h46C76.3,56.028 71.8,49.428 65.3,45.828zM43.4,57.328c-0.8,0 -1.5,-0.5 -1.8,-1.2c-0.3,-0.7 -0.1,-1.5 0.4,-2.1c0.5,-0.5 1.4,-0.7 2.1,-0.4c0.7,0.3 1.2,1 1.2,1.8C45.3,56.528 44.5,57.328 43.4,57.328L43.4,57.328zM64.6,57.328c-0.8,0 -1.5,-0.5 -1.8,-1.2s-0.1,-1.5 0.4,-2.1c0.5,-0.5 1.4,-0.7 2.1,-0.4c0.7,0.3 1.2,1 1.2,1.8C66.5,56.528 65.6,57.328 64.6,57.328L64.6,57.328z"
        android:strokeWidth="1"
        android:strokeColor="#00000000" />
</vector>

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\res\mipmap-anydpi-v26\ic_launcher.xml ====================

<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
    <monochrome android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\res\mipmap-anydpi-v26\ic_launcher_round.xml ====================

<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
    <monochrome android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\res\values\colors.xml ====================

<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="purple_200">#FFBB86FC</color>
    <color name="purple_500">#FF6200EE</color>
    <color name="purple_700">#FF3700B3</color>
    <color name="teal_200">#FF03DAC5</color>
    <color name="teal_700">#FF018786</color>
    <color name="black">#FF000000</color>
    <color name="white">#FFFFFFFF</color>
</resources>

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\res\values\ic_launcher_background.xml ====================

<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">#112229</color>
</resources>

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\res\values\strings.xml ====================

<resources>
    <string name="app_name">MACMovilCare</string>
</resources>

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\res\values\themes.xml ====================

<?xml version="1.0" encoding="utf-8"?>
<resources>

    <style name="Theme.MACMovilCare" parent="android:Theme.Material.Light.NoActionBar" />
</resources>

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\res\xml\backup_rules.xml ====================

<?xml version="1.0" encoding="utf-8"?><!--
   Sample backup rules file; uncomment and customize as necessary.
   See https://developer.android.com/guide/topics/data/autobackup
   for details.
   Note: This file is ignored for devices older than API 31
   See https://developer.android.com/about/versions/12/backup-restore
-->
<full-backup-content>
    <!--
   <include domain="sharedpref" path="."/>
   <exclude domain="sharedpref" path="device.xml"/>
-->
</full-backup-content>

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\main\res\xml\data_extraction_rules.xml ====================

<?xml version="1.0" encoding="utf-8"?><!--
   Sample data extraction rules file; uncomment and customize as necessary.
   See https://developer.android.com/about/versions/12/backup-restore#xml-changes
   for details.
-->
<data-extraction-rules>
    <cloud-backup>
        <!-- TODO: Use <include> and <exclude> to control what is backed up.
        <include .../>
        <exclude .../>
        -->
    </cloud-backup>
    <!--
    <device-transfer>
        <include .../>
        <exclude .../>
    </device-transfer>
    -->
</data-extraction-rules>

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\test\java\com\example\macmovilcare\AuthViewModelTest.kt ====================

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

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\test\java\com\example\macmovilcare\ConfiguracionViewModelTest.kt ====================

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

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\test\java\com\example\macmovilcare\ExampleUnitTest.kt ====================

package com.example.macmovilcare

import org.junit.Test

import org.junit.Assert.*

/**
 * Example local unit test, which will execute on the development machine (host).
 *
 * See [testing documentation](http://d.android.com/tools/testing).
 */
class ExampleUnitTest {
    @Test
    fun addition_isCorrect() {
        assertEquals(4, 2 + 2)
    }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\test\java\com\example\macmovilcare\MCmovilRepositoryTest.kt ====================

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

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\test\java\com\example\macmovilcare\OrdenesViewModelTest.kt ====================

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

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\src\test\java\com\example\macmovilcare\SolicitudViewModelTest.kt ====================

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

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\mcmovilbackend\package-lock.json ====================

{
  "name": "mcmovilbackend",
  "version": "1.0.0",
  "lockfileVersion": 3,
  "requires": true,
  "packages": {
    "": {
      "name": "mcmovilbackend",
      "version": "1.0.0",
      "license": "ISC",
      "dependencies": {
        "cors": "^2.8.6",
        "express": "^5.3.0"
      }
    },
    "node_modules/accepts": {
      "version": "2.0.0",
      "resolved": "https://registry.npmjs.org/accepts/-/accepts-2.0.0.tgz",
      "integrity": "sha512-5cvg6CtKwfgdmVqY1WIiXKc3Q1bkRqGLi+2W/6ao+6Y7gu/RCwRuAhGEzh5B4KlszSuTLgZYuqFqo5bImjNKng==",
      "license": "MIT",
      "dependencies": {
        "mime-types": "^3.0.0",
        "negotiator": "^1.0.0"
      },
      "engines": {
        "node": ">= 0.6"
      }
    },
    "node_modules/body-parser": {
      "version": "2.4.0",
      "resolved": "https://registry.npmjs.org/body-parser/-/body-parser-2.4.0.tgz",
      "integrity": "sha512-Ifk1KcLrxaGt1occQagQNFNNOqRt1LFuehEnHHzB8Z6cRgIxRU1TBaiIsUiCdA+gy5PL7Y1IX31DNKkRmxtXjQ==",
      "license": "MIT",
      "dependencies": {
        "bytes": "^3.1.2",
        "content-type": "^2.1.0",
        "debug": "^4.4.3",
        "http-errors": "^2.0.1",
        "iconv-lite": "^0.7.3",
        "on-finished": "^2.4.1",
        "qs": "^6.16.1",
        "raw-body": "^3.0.2",
        "type-is": "^2.1.0"
      },
      "engines": {
        "node": ">=18"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/bytes": {
      "version": "3.1.2",
      "resolved": "https://registry.npmjs.org/bytes/-/bytes-3.1.2.tgz",
      "integrity": "sha512-/Nf7TyzTx6S3yRJObOAV7956r8cr2+Oj8AC5dt8wSP3BQAoeX58NoHyCU8P8zGkNXStjTSi6fzO6F0pBdcYbEg==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.8"
      }
    },
    "node_modules/call-bind-apply-helpers": {
      "version": "1.0.2",
      "resolved": "https://registry.npmjs.org/call-bind-apply-helpers/-/call-bind-apply-helpers-1.0.2.tgz",
      "integrity": "sha512-Sp1ablJ0ivDkSzjcaJdxEunN5/XvksFJ2sMBFfq6x0ryhQV/2b/KwFe21cMpmHtPOSij8K99/wSfoEuTObmuMQ==",
      "license": "MIT",
      "dependencies": {
        "es-errors": "^1.3.0",
        "function-bind": "^1.1.2"
      },
      "engines": {
        "node": ">= 0.4"
      }
    },
    "node_modules/call-bound": {
      "version": "1.0.4",
      "resolved": "https://registry.npmjs.org/call-bound/-/call-bound-1.0.4.tgz",
      "integrity": "sha512-+ys997U96po4Kx/ABpBCqhA9EuxJaQWDQg7295H4hBphv3IZg0boBKuwYpt4YXp6MZ5AmZQnU/tyMTlRpaSejg==",
      "license": "MIT",
      "dependencies": {
        "call-bind-apply-helpers": "^1.0.2",
        "get-intrinsic": "^1.3.0"
      },
      "engines": {
        "node": ">= 0.4"
      },
      "funding": {
        "url": "https://github.com/sponsors/ljharb"
      }
    },
    "node_modules/content-disposition": {
      "version": "2.0.1",
      "resolved": "https://registry.npmjs.org/content-disposition/-/content-disposition-2.0.1.tgz",
      "integrity": "sha512-e+H0ZXHSWYrENhQzw1LPuP4oF5MzVKmDU6d3hxlvaPEYLLg62MxtQNPRx4SYSuYJSBUgnQIG4HIN2tEtNv7Dog==",
      "license": "MIT",
      "engines": {
        "node": ">=18"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/content-type": {
      "version": "2.1.0",
      "resolved": "https://registry.npmjs.org/content-type/-/content-type-2.1.0.tgz",
      "integrity": "sha512-mj7UPXE0jaqaOsukNZRUEfEi2AcL7C/vwmwcHV0O97eO1E1pxBZuyjlZrx5seTaNBg1U6+o35wpa35Qfcc+7ag==",
      "license": "MIT",
      "engines": {
        "node": ">=18"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/cookie": {
      "version": "0.7.2",
      "resolved": "https://registry.npmjs.org/cookie/-/cookie-0.7.2.tgz",
      "integrity": "sha512-yki5XnKuf750l50uGTllt6kKILY4nQ1eNIQatoXEByZ5dWgnKqbnqmTrBE5B4N7lrMJKQ2ytWMiTO2o0v6Ew/w==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.6"
      }
    },
    "node_modules/cookie-signature": {
      "version": "1.2.2",
      "resolved": "https://registry.npmjs.org/cookie-signature/-/cookie-signature-1.2.2.tgz",
      "integrity": "sha512-D76uU73ulSXrD1UXF4KE2TMxVVwhsnCgfAyTg9k8P6KGZjlXKrOLe4dJQKI3Bxi5wjesZoFXJWElNWBjPZMbhg==",
      "license": "MIT",
      "engines": {
        "node": ">=6.6.0"
      }
    },
    "node_modules/cors": {
      "version": "2.8.6",
      "resolved": "https://registry.npmjs.org/cors/-/cors-2.8.6.tgz",
      "integrity": "sha512-tJtZBBHA6vjIAaF6EnIaq6laBBP9aq/Y3ouVJjEfoHbRBcHBAHYcMh/w8LDrk2PvIMMq8gmopa5D4V8RmbrxGw==",
      "license": "MIT",
      "dependencies": {
        "object-assign": "^4",
        "vary": "^1"
      },
      "engines": {
        "node": ">= 0.10"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/debug": {
      "version": "4.4.3",
      "resolved": "https://registry.npmjs.org/debug/-/debug-4.4.3.tgz",
      "integrity": "sha512-RGwwWnwQvkVfavKVt22FGLw+xYSdzARwm0ru6DhTVA3umU5hZc28V3kO4stgYryrTlLpuvgI9GiijltAjNbcqA==",
      "license": "MIT",
      "dependencies": {
        "ms": "^2.1.3"
      },
      "engines": {
        "node": ">=6.0"
      },
      "peerDependenciesMeta": {
        "supports-color": {
          "optional": true
        }
      }
    },
    "node_modules/depd": {
      "version": "2.0.0",
      "resolved": "https://registry.npmjs.org/depd/-/depd-2.0.0.tgz",
      "integrity": "sha512-g7nH6P6dyDioJogAAGprGpCtVImJhpPk/roCzdb3fIh61/s/nPsfR6onyMwkCAR/OlC3yBC0lESvUoQEAssIrw==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.8"
      }
    },
    "node_modules/dunder-proto": {
      "version": "1.0.1",
      "resolved": "https://registry.npmjs.org/dunder-proto/-/dunder-proto-1.0.1.tgz",
      "integrity": "sha512-KIN/nDJBQRcXw0MLVhZE9iQHmG68qAVIBg9CqmUYjmQIhgij9U5MFvrqkUL5FbtyyzZuOeOt0zdeRe4UY7ct+A==",
      "license": "MIT",
      "dependencies": {
        "call-bind-apply-helpers": "^1.0.1",
        "es-errors": "^1.3.0",
        "gopd": "^1.2.0"
      },
      "engines": {
        "node": ">= 0.4"
      }
    },
    "node_modules/ee-first": {
      "version": "1.1.1",
      "resolved": "https://registry.npmjs.org/ee-first/-/ee-first-1.1.1.tgz",
      "integrity": "sha512-WMwm9LhRUo+WUaRN+vRuETqG89IgZphVSNkdFgeb6sS/E4OrDIN7t48CAewSHXc6C8lefD8KKfr5vY61brQlow==",
      "license": "MIT"
    },
    "node_modules/encodeurl": {
      "version": "2.0.3",
      "resolved": "https://registry.npmjs.org/encodeurl/-/encodeurl-2.0.3.tgz",
      "integrity": "sha512-mIteYONiEfc4xWf2F1WXovh1c8npzS00vNeiUPdwFF+QlVJni+gNvpQltLMQhob8rew/bWWc/bGTuUr0EUGt0w==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.8"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/es-define-property": {
      "version": "1.0.1",
      "resolved": "https://registry.npmjs.org/es-define-property/-/es-define-property-1.0.1.tgz",
      "integrity": "sha512-e3nRfgfUZ4rNGL232gUgX06QNyyez04KdjFrF+LTRoOXmrOgFKDg4BCdsjW8EnT69eqdYGmRpJwiPVYNrCaW3g==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.4"
      }
    },
    "node_modules/es-errors": {
      "version": "1.3.0",
      "resolved": "https://registry.npmjs.org/es-errors/-/es-errors-1.3.0.tgz",
      "integrity": "sha512-Zf5H2Kxt2xjTvbJvP2ZWLEICxA6j+hAmMzIlypy4xcBg1vKVnx89Wy0GbS+kf5cwCVFFzdCFh2XSCFNULS6csw==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.4"
      }
    },
    "node_modules/es-object-atoms": {
      "version": "1.1.2",
      "resolved": "https://registry.npmjs.org/es-object-atoms/-/es-object-atoms-1.1.2.tgz",
      "integrity": "sha512-HWcBoN6NileqtSydK2FqHbS/LoDd2pqrnQHLyJzBj4kOp/ky2MWMN694xOfkK8/SnUsW2DH7EfyVlydKCsm1Zw==",
      "license": "MIT",
      "dependencies": {
        "es-errors": "^1.3.0"
      },
      "engines": {
        "node": ">= 0.4"
      }
    },
    "node_modules/escape-html": {
      "version": "1.0.3",
      "resolved": "https://registry.npmjs.org/escape-html/-/escape-html-1.0.3.tgz",
      "integrity": "sha512-NiSupZ4OeuGwr68lGIeym/ksIZMJodUGOSCZ/FSnTxcrekbvqrgdUxlJOMpijaKZVjAJrWrGs/6Jy8OMuyj9ow==",
      "license": "MIT"
    },
    "node_modules/etag": {
      "version": "1.8.1",
      "resolved": "https://registry.npmjs.org/etag/-/etag-1.8.1.tgz",
      "integrity": "sha512-aIL5Fx7mawVa300al2BnEE4iNvo1qETxLrPI/o05L7z6go7fCw1J6EQmbK4FmJ2AS7kgVF/KEZWufBfdClMcPg==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.6"
      }
    },
    "node_modules/express": {
      "version": "5.3.0",
      "resolved": "https://registry.npmjs.org/express/-/express-5.3.0.tgz",
      "integrity": "sha512-qCqy1xSoaugxOD4IVHb1ZWdkvCF2W3aE2okKouWj8VwJ+ztskSiXoBnCSJqfKT+cVPJhuJqe9YLbY425+Zh00g==",
      "license": "MIT",
      "dependencies": {
        "accepts": "^2.0.0",
        "body-parser": "^2.3.0",
        "content-disposition": "^2.0.1",
        "content-type": "^2.0.0",
        "cookie": "^0.7.1",
        "cookie-signature": "^1.2.1",
        "debug": "^4.4.0",
        "depd": "^2.0.0",
        "encodeurl": "^2.0.0",
        "escape-html": "^1.0.3",
        "etag": "^1.8.1",
        "finalhandler": "^2.1.0",
        "fresh": "^2.0.0",
        "http-errors": "^2.0.0",
        "merge-descriptors": "^2.0.0",
        "mime-types": "^3.0.0",
        "on-finished": "^2.4.1",
        "once": "^1.4.0",
        "parseurl": "^1.3.3",
        "proxy-addr": "^2.0.8",
        "qs": "^6.16.0",
        "range-parser": "^1.2.1",
        "router": "^2.2.0",
        "send": "^1.1.0",
        "serve-static": "^2.2.0",
        "statuses": "^2.0.1",
        "type-is": "^2.1.0",
        "vary": "^1.1.2"
      },
      "engines": {
        "node": ">= 18"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/finalhandler": {
      "version": "2.1.1",
      "resolved": "https://registry.npmjs.org/finalhandler/-/finalhandler-2.1.1.tgz",
      "integrity": "sha512-S8KoZgRZN+a5rNwqTxlZZePjT/4cnm0ROV70LedRHZ0p8u9fRID0hJUZQpkKLzro8LfmC8sx23bY6tVNxv8pQA==",
      "license": "MIT",
      "dependencies": {
        "debug": "^4.4.0",
        "encodeurl": "^2.0.0",
        "escape-html": "^1.0.3",
        "on-finished": "^2.4.1",
        "parseurl": "^1.3.3",
        "statuses": "^2.0.1"
      },
      "engines": {
        "node": ">= 18.0.0"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/forwarded": {
      "version": "0.2.0",
      "resolved": "https://registry.npmjs.org/forwarded/-/forwarded-0.2.0.tgz",
      "integrity": "sha512-buRG0fpBtRHSTCOASe6hD258tEubFoRLb4ZNA6NxMVHNw2gOcwHo9wyablzMzOA5z9xA9L1KNjk/Nt6MT9aYow==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.6"
      }
    },
    "node_modules/fresh": {
      "version": "2.0.0",
      "resolved": "https://registry.npmjs.org/fresh/-/fresh-2.0.0.tgz",
      "integrity": "sha512-Rx/WycZ60HOaqLKAi6cHRKKI7zxWbJ31MhntmtwMoaTeF7XFH9hhBp8vITaMidfljRQ6eYWCKkaTK+ykVJHP2A==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.8"
      }
    },
    "node_modules/function-bind": {
      "version": "1.1.2",
      "resolved": "https://registry.npmjs.org/function-bind/-/function-bind-1.1.2.tgz",
      "integrity": "sha512-7XHNxH7qX9xG5mIwxkhumTox/MIRNcOgDrxWsMt2pAr23WHp6MrRlN7FBSFpCpr+oVO0F744iUgR82nJMfG2SA==",
      "license": "MIT",
      "funding": {
        "url": "https://github.com/sponsors/ljharb"
      }
    },
    "node_modules/get-intrinsic": {
      "version": "1.3.0",
      "resolved": "https://registry.npmjs.org/get-intrinsic/-/get-intrinsic-1.3.0.tgz",
      "integrity": "sha512-9fSjSaos/fRIVIp+xSJlE6lfwhES7LNtKaCBIamHsjr2na1BiABJPo0mOjjz8GJDURarmCPGqaiVg5mfjb98CQ==",
      "license": "MIT",
      "dependencies": {
        "call-bind-apply-helpers": "^1.0.2",
        "es-define-property": "^1.0.1",
        "es-errors": "^1.3.0",
        "es-object-atoms": "^1.1.1",
        "function-bind": "^1.1.2",
        "get-proto": "^1.0.1",
        "gopd": "^1.2.0",
        "has-symbols": "^1.1.0",
        "hasown": "^2.0.2",
        "math-intrinsics": "^1.1.0"
      },
      "engines": {
        "node": ">= 0.4"
      },
      "funding": {
        "url": "https://github.com/sponsors/ljharb"
      }
    },
    "node_modules/get-proto": {
      "version": "1.0.1",
      "resolved": "https://registry.npmjs.org/get-proto/-/get-proto-1.0.1.tgz",
      "integrity": "sha512-sTSfBjoXBp89JvIKIefqw7U2CCebsc74kiY6awiGogKtoSGbgjYE/G/+l9sF3MWFPNc9IcoOC4ODfKHfxFmp0g==",
      "license": "MIT",
      "dependencies": {
        "dunder-proto": "^1.0.1",
        "es-object-atoms": "^1.0.0"
      },
      "engines": {
        "node": ">= 0.4"
      }
    },
    "node_modules/gopd": {
      "version": "1.2.0",
      "resolved": "https://registry.npmjs.org/gopd/-/gopd-1.2.0.tgz",
      "integrity": "sha512-ZUKRh6/kUFoAiTAtTYPZJ3hw9wNxx+BIBOijnlG9PnrJsCcSjs1wyyD6vJpaYtgnzDrKYRSqf3OO6Rfa93xsRg==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.4"
      },
      "funding": {
        "url": "https://github.com/sponsors/ljharb"
      }
    },
    "node_modules/has-symbols": {
      "version": "1.1.0",
      "resolved": "https://registry.npmjs.org/has-symbols/-/has-symbols-1.1.0.tgz",
      "integrity": "sha512-1cDNdwJ2Jaohmb3sg4OmKaMBwuC48sYni5HUw2DvsC8LjGTLK9h+eb1X6RyuOHe4hT0ULCW68iomhjUoKUqlPQ==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.4"
      },
      "funding": {
        "url": "https://github.com/sponsors/ljharb"
      }
    },
    "node_modules/hasown": {
      "version": "2.0.4",
      "resolved": "https://registry.npmjs.org/hasown/-/hasown-2.0.4.tgz",
      "integrity": "sha512-T2UbfbBEF32wiepXIsMlTW9+dDYC6wMh/t/vYA4tuOMKqWz/n3vr1NFSxQiyP+zk2mXsoMA/i/7qV6LKut1t1A==",
      "license": "MIT",
      "dependencies": {
        "function-bind": "^1.1.2"
      },
      "engines": {
        "node": ">= 0.4"
      }
    },
    "node_modules/http-errors": {
      "version": "2.0.1",
      "resolved": "https://registry.npmjs.org/http-errors/-/http-errors-2.0.1.tgz",
      "integrity": "sha512-4FbRdAX+bSdmo4AUFuS0WNiPz8NgFt+r8ThgNWmlrjQjt1Q7ZR9+zTlce2859x4KSXrwIsaeTqDoKQmtP8pLmQ==",
      "license": "MIT",
      "dependencies": {
        "depd": "~2.0.0",
        "inherits": "~2.0.4",
        "setprototypeof": "~1.2.0",
        "statuses": "~2.0.2",
        "toidentifier": "~1.0.1"
      },
      "engines": {
        "node": ">= 0.8"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/iconv-lite": {
      "version": "0.7.3",
      "resolved": "https://registry.npmjs.org/iconv-lite/-/iconv-lite-0.7.3.tgz",
      "integrity": "sha512-IKXpvIzjnC9XTAUbVBcMfGS0EPaIXtW6v+zr+RRp+hqULEpo0owZax6wyRwPOJbWbzjYspQwusTsfVr0ifh4uQ==",
      "license": "MIT",
      "dependencies": {
        "safer-buffer": ">= 2.1.2 < 3.0.0"
      },
      "engines": {
        "node": ">=0.10.0"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/inherits": {
      "version": "2.0.4",
      "resolved": "https://registry.npmjs.org/inherits/-/inherits-2.0.4.tgz",
      "integrity": "sha512-k/vGaX4/Yla3WzyMCvTQOXYeIHvqOKtnqBduzTHpzpQZzAskKMhZ2K+EnBiSM9zGSoIFeMpXKxa4dYeZIQqewQ==",
      "license": "ISC"
    },
    "node_modules/ipaddr.js": {
      "version": "1.9.1",
      "resolved": "https://registry.npmjs.org/ipaddr.js/-/ipaddr.js-1.9.1.tgz",
      "integrity": "sha512-0KI/607xoxSToH7GjN1FfSbLoU0+btTicjsQSWQlh/hZykN8KpmMf7uYwPW3R+akZ6R/w18ZlXSHBYXiYUPO3g==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.10"
      }
    },
    "node_modules/is-promise": {
      "version": "4.0.0",
      "resolved": "https://registry.npmjs.org/is-promise/-/is-promise-4.0.0.tgz",
      "integrity": "sha512-hvpoI6korhJMnej285dSg6nu1+e6uxs7zG3BYAm5byqDsgJNWwxzM6z6iZiAgQR4TJ30JmBTOwqZUw3WlyH3AQ==",
      "license": "MIT"
    },
    "node_modules/math-intrinsics": {
      "version": "1.1.0",
      "resolved": "https://registry.npmjs.org/math-intrinsics/-/math-intrinsics-1.1.0.tgz",
      "integrity": "sha512-/IXtbwEk5HTPyEwyKX6hGkYXxM9nbj64B+ilVJnC/R6B0pH5G4V3b0pVbL7DBj4tkhBAppbQUlf6F6Xl9LHu1g==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.4"
      }
    },
    "node_modules/media-typer": {
      "version": "1.1.1",
      "resolved": "https://registry.npmjs.org/media-typer/-/media-typer-1.1.1.tgz",
      "integrity": "sha512-yz3xRaG20c6/BOzvYoDaGtPmGscs7YivItZEEqe6GbwNfHuxu9YNmvnEkMzKldAGY4/80pRcQRZSEnhquk9XuQ==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.8"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/merge-descriptors": {
      "version": "2.0.0",
      "resolved": "https://registry.npmjs.org/merge-descriptors/-/merge-descriptors-2.0.0.tgz",
      "integrity": "sha512-Snk314V5ayFLhp3fkUREub6WtjBfPdCPY1Ln8/8munuLuiYhsABgBVWsozAG+MWMbVEvcdcpbi9R7ww22l9Q3g==",
      "license": "MIT",
      "engines": {
        "node": ">=18"
      },
      "funding": {
        "url": "https://github.com/sponsors/sindresorhus"
      }
    },
    "node_modules/mime-db": {
      "version": "1.54.0",
      "resolved": "https://registry.npmjs.org/mime-db/-/mime-db-1.54.0.tgz",
      "integrity": "sha512-aU5EJuIN2WDemCcAp2vFBfp/m4EAhWJnUNSSw0ixs7/kXbd6Pg64EmwJkNdFhB8aWt1sH2CTXrLxo/iAGV3oPQ==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.6"
      }
    },
    "node_modules/mime-types": {
      "version": "3.0.2",
      "resolved": "https://registry.npmjs.org/mime-types/-/mime-types-3.0.2.tgz",
      "integrity": "sha512-Lbgzdk0h4juoQ9fCKXW4by0UJqj+nOOrI9MJ1sSj4nI8aI2eo1qmvQEie4VD1glsS250n15LsWsYtCugiStS5A==",
      "license": "MIT",
      "dependencies": {
        "mime-db": "^1.54.0"
      },
      "engines": {
        "node": ">=18"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/ms": {
      "version": "2.1.3",
      "resolved": "https://registry.npmjs.org/ms/-/ms-2.1.3.tgz",
      "integrity": "sha512-6FlzubTLZG3J2a/NVCAleEhjzq5oxgHyaCU9yYXvcLsvoVaHJq/s5xXI6/XXP6tz7R9xAOtHnSO/tXtF3WRTlA==",
      "license": "MIT"
    },
    "node_modules/negotiator": {
      "version": "1.1.0",
      "resolved": "https://registry.npmjs.org/negotiator/-/negotiator-1.1.0.tgz",
      "integrity": "sha512-NMPBRMJgiQHjbd8phG3Vebdx4kZ1H121rbl5IkMqeOsahptB9BKo/d7oJ3zTXqTgagn2bWlNSXkh0QUGM31RYg==",
      "license": "MIT",
      "dependencies": {
        "content-type": "^2.1.0"
      },
      "engines": {
        "node": ">=18"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/object-assign": {
      "version": "4.1.1",
      "resolved": "https://registry.npmjs.org/object-assign/-/object-assign-4.1.1.tgz",
      "integrity": "sha512-rJgTQnkUnH1sFw8yT6VSU3zD3sWmu6sZhIseY8VX+GRu3P6F7Fu+JNDoXfklElbLJSnc3FUQHVe4cU5hj+BcUg==",
      "license": "MIT",
      "engines": {
        "node": ">=0.10.0"
      }
    },
    "node_modules/object-inspect": {
      "version": "1.14.0",
      "resolved": "https://registry.npmjs.org/object-inspect/-/object-inspect-1.14.0.tgz",
      "integrity": "sha512-IVgHNlp/jwQX271+Xzoq9LZNTWXxZK+cEOrGBOBxXNbn7fapnZ+Ts6TVMgNOuAezwG2wdtnMX97tTPK6VEnuOQ==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.4"
      },
      "funding": {
        "url": "https://github.com/sponsors/ljharb"
      }
    },
    "node_modules/on-finished": {
      "version": "2.4.2",
      "resolved": "https://registry.npmjs.org/on-finished/-/on-finished-2.4.2.tgz",
      "integrity": "sha512-ATWUv387i+nLD49EiDoOft5scf32Vsdz3ktrQJG9bi7jRFmaXTssvyvj1EmeKVVgvesbqUtvQQvaS2TpTukAZQ==",
      "license": "MIT",
      "dependencies": {
        "ee-first": "1.1.1"
      },
      "engines": {
        "node": ">= 0.8"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/once": {
      "version": "1.4.0",
      "resolved": "https://registry.npmjs.org/once/-/once-1.4.0.tgz",
      "integrity": "sha512-lNaJgI+2Q5URQBkccEKHTQOPaXdUxnZZElQTZY0MFUAuaEqe1E+Nyvgdz/aIyNi6Z9MzO5dv1H8n58/GELp3+w==",
      "license": "ISC",
      "dependencies": {
        "wrappy": "1"
      }
    },
    "node_modules/parseurl": {
      "version": "1.3.3",
      "resolved": "https://registry.npmjs.org/parseurl/-/parseurl-1.3.3.tgz",
      "integrity": "sha512-CiyeOxFT/JZyN5m0z9PfXw4SCBJ6Sygz1Dpl0wqjlhDEGGBP1GnsUVEL0p63hoG1fcj3fHynXi9NYO4nWOL+qQ==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.8"
      }
    },
    "node_modules/path-to-regexp": {
      "version": "8.4.2",
      "resolved": "https://registry.npmjs.org/path-to-regexp/-/path-to-regexp-8.4.2.tgz",
      "integrity": "sha512-qRcuIdP69NPm4qbACK+aDogI5CBDMi1jKe0ry5rSQJz8JVLsC7jV8XpiJjGRLLol3N+R5ihGYcrPLTno6pAdBA==",
      "license": "MIT",
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/proxy-addr": {
      "version": "2.0.8",
      "resolved": "https://registry.npmjs.org/proxy-addr/-/proxy-addr-2.0.8.tgz",
      "integrity": "sha512-5nnx0yGyVUcY6t9RnWcARWtwT9F1D8O9rt08htPvnd49W1IgZtmLkhu9WfMzQj1cFxjHIO6connUNVW5k7AVyQ==",
      "license": "MIT",
      "dependencies": {
        "forwarded": "0.2.0",
        "ipaddr.js": "1.9.1"
      },
      "engines": {
        "node": ">= 0.10"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/qs": {
      "version": "6.17.1",
      "resolved": "https://registry.npmjs.org/qs/-/qs-6.17.1.tgz",
      "integrity": "sha512-jd3COkaKVgGUW+ZHyEHCG9bH7RoaaiWuMgzsIBjUMVjLAaWGWpoUAVwljVvBHxRu/2qEHnadLGZrkutYUBPQJA==",
      "license": "BSD-3-Clause",
      "dependencies": {
        "es-define-property": "^1.0.1",
        "side-channel": "^1.1.1"
      },
      "engines": {
        "node": ">=0.6"
      },
      "funding": {
        "url": "https://github.com/sponsors/ljharb"
      }
    },
    "node_modules/range-parser": {
      "version": "1.3.0",
      "resolved": "https://registry.npmjs.org/range-parser/-/range-parser-1.3.0.tgz",
      "integrity": "sha512-hek2mFQpPuI4E1BBKrSto+BU3e3x4xuarsbiwr3+lf7p44juvFMV0XFWQAP3xUyqXA4RrXLIoaSUGbSt056ZMw==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.6"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/raw-body": {
      "version": "3.0.2",
      "resolved": "https://registry.npmjs.org/raw-body/-/raw-body-3.0.2.tgz",
      "integrity": "sha512-K5zQjDllxWkf7Z5xJdV0/B0WTNqx6vxG70zJE4N0kBs4LovmEYWJzQGxC9bS9RAKu3bgM40lrd5zoLJ12MQ5BA==",
      "license": "MIT",
      "dependencies": {
        "bytes": "~3.1.2",
        "http-errors": "~2.0.1",
        "iconv-lite": "~0.7.0",
        "unpipe": "~1.0.0"
      },
      "engines": {
        "node": ">= 0.10"
      }
    },
    "node_modules/router": {
      "version": "2.3.0",
      "resolved": "https://registry.npmjs.org/router/-/router-2.3.0.tgz",
      "integrity": "sha512-bpowRfGjEPe8t9R6fJIzhwmyCGAXwKvxBUsgJm+bJukwdcWmUXbMo7p22w7aYmQBPQTUMNqMV39YX0kMou3z8w==",
      "license": "MIT",
      "dependencies": {
        "debug": "^4.4.0",
        "depd": "^2.0.0",
        "is-promise": "^4.0.0",
        "parseurl": "^1.3.3",
        "path-to-regexp": "^8.0.0"
      },
      "engines": {
        "node": ">= 18"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/safer-buffer": {
      "version": "2.1.2",
      "resolved": "https://registry.npmjs.org/safer-buffer/-/safer-buffer-2.1.2.tgz",
      "integrity": "sha512-YZo3K82SD7Riyi0E1EQPojLz7kpepnSQI9IyPbHHg1XXXevb5dJI7tpyN2ADxGcQbHG7vcyRHk0cbwqcQriUtg==",
      "license": "MIT"
    },
    "node_modules/send": {
      "version": "1.2.1",
      "resolved": "https://registry.npmjs.org/send/-/send-1.2.1.tgz",
      "integrity": "sha512-1gnZf7DFcoIcajTjTwjwuDjzuz4PPcY2StKPlsGAQ1+YH20IRVrBaXSWmdjowTJ6u8Rc01PoYOGHXfP1mYcZNQ==",
      "license": "MIT",
      "dependencies": {
        "debug": "^4.4.3",
        "encodeurl": "^2.0.0",
        "escape-html": "^1.0.3",
        "etag": "^1.8.1",
        "fresh": "^2.0.0",
        "http-errors": "^2.0.1",
        "mime-types": "^3.0.2",
        "ms": "^2.1.3",
        "on-finished": "^2.4.1",
        "range-parser": "^1.2.1",
        "statuses": "^2.0.2"
      },
      "engines": {
        "node": ">= 18"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/serve-static": {
      "version": "2.2.1",
      "resolved": "https://registry.npmjs.org/serve-static/-/serve-static-2.2.1.tgz",
      "integrity": "sha512-xRXBn0pPqQTVQiC8wyQrKs2MOlX24zQ0POGaj0kultvoOCstBQM5yvOhAVSUwOMjQtTvsPWoNCHfPGwaaQJhTw==",
      "license": "MIT",
      "dependencies": {
        "encodeurl": "^2.0.0",
        "escape-html": "^1.0.3",
        "parseurl": "^1.3.3",
        "send": "^1.2.0"
      },
      "engines": {
        "node": ">= 18"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/setprototypeof": {
      "version": "1.2.0",
      "resolved": "https://registry.npmjs.org/setprototypeof/-/setprototypeof-1.2.0.tgz",
      "integrity": "sha512-E5LDX7Wrp85Kil5bhZv46j8jOeboKq5JMmYM3gVGdGH8xFpPWXUMsNrlODCrkoxMEeNi/XZIwuRvY4XNwYMJpw==",
      "license": "ISC"
    },
    "node_modules/side-channel": {
      "version": "1.1.1",
      "resolved": "https://registry.npmjs.org/side-channel/-/side-channel-1.1.1.tgz",
      "integrity": "sha512-6x6dK6zJdpTzF4sQeNYxwtvBzf6Eg4GtlesS94HOvTudUeyK2WXAaIfmDgsyslYrRBeFIlsi54AYsFGUuhmvrQ==",
      "license": "MIT",
      "dependencies": {
        "es-errors": "^1.3.0",
        "object-inspect": "^1.13.4",
        "side-channel-list": "^1.0.1",
        "side-channel-map": "^1.0.1",
        "side-channel-weakmap": "^1.0.2"
      },
      "engines": {
        "node": ">= 0.4"
      },
      "funding": {
        "url": "https://github.com/sponsors/ljharb"
      }
    },
    "node_modules/side-channel-list": {
      "version": "1.0.1",
      "resolved": "https://registry.npmjs.org/side-channel-list/-/side-channel-list-1.0.1.tgz",
      "integrity": "sha512-mjn/0bi/oUURjc5Xl7IaWi/OJJJumuoJFQJfDDyO46+hBWsfaVM65TBHq2eoZBhzl9EchxOijpkbRC8SVBQU0w==",
      "license": "MIT",
      "dependencies": {
        "es-errors": "^1.3.0",
        "object-inspect": "^1.13.4"
      },
      "engines": {
        "node": ">= 0.4"
      },
      "funding": {
        "url": "https://github.com/sponsors/ljharb"
      }
    },
    "node_modules/side-channel-map": {
      "version": "1.0.1",
      "resolved": "https://registry.npmjs.org/side-channel-map/-/side-channel-map-1.0.1.tgz",
      "integrity": "sha512-VCjCNfgMsby3tTdo02nbjtM/ewra6jPHmpThenkTYh8pG9ucZ/1P8So4u4FGBek/BjpOVsDCMoLA/iuBKIFXRA==",
      "license": "MIT",
      "dependencies": {
        "call-bound": "^1.0.2",
        "es-errors": "^1.3.0",
        "get-intrinsic": "^1.2.5",
        "object-inspect": "^1.13.3"
      },
      "engines": {
        "node": ">= 0.4"
      },
      "funding": {
        "url": "https://github.com/sponsors/ljharb"
      }
    },
    "node_modules/side-channel-weakmap": {
      "version": "1.0.2",
      "resolved": "https://registry.npmjs.org/side-channel-weakmap/-/side-channel-weakmap-1.0.2.tgz",
      "integrity": "sha512-WPS/HvHQTYnHisLo9McqBHOJk2FkHO/tlpvldyrnem4aeQp4hai3gythswg6p01oSoTl58rcpiFAjF2br2Ak2A==",
      "license": "MIT",
      "dependencies": {
        "call-bound": "^1.0.2",
        "es-errors": "^1.3.0",
        "get-intrinsic": "^1.2.5",
        "object-inspect": "^1.13.3",
        "side-channel-map": "^1.0.1"
      },
      "engines": {
        "node": ">= 0.4"
      },
      "funding": {
        "url": "https://github.com/sponsors/ljharb"
      }
    },
    "node_modules/statuses": {
      "version": "2.0.2",
      "resolved": "https://registry.npmjs.org/statuses/-/statuses-2.0.2.tgz",
      "integrity": "sha512-DvEy55V3DB7uknRo+4iOGT5fP1slR8wQohVdknigZPMpMstaKJQWhwiYBACJE3Ul2pTnATihhBYnRhZQHGBiRw==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.8"
      }
    },
    "node_modules/toidentifier": {
      "version": "1.0.1",
      "resolved": "https://registry.npmjs.org/toidentifier/-/toidentifier-1.0.1.tgz",
      "integrity": "sha512-o5sSPKEkg/DIQNmH43V0/uerLrpzVedkUh8tGNvaeXpfpuwjKenlSox/2O/BTlZUtEe+JG7s5YhEz608PlAHRA==",
      "license": "MIT",
      "engines": {
        "node": ">=0.6"
      }
    },
    "node_modules/type-is": {
      "version": "2.1.0",
      "resolved": "https://registry.npmjs.org/type-is/-/type-is-2.1.0.tgz",
      "integrity": "sha512-faYHw0anBbc/kWF3zFTEnxSFOAGUX9GFbOBthvDdLsIlEoWOFOtS0zgCiQYwIskL9iGXZL3kAXD8OoZ4GmMATA==",
      "license": "MIT",
      "dependencies": {
        "content-type": "^2.0.0",
        "media-typer": "^1.1.0",
        "mime-types": "^3.0.0"
      },
      "engines": {
        "node": ">= 18"
      },
      "funding": {
        "type": "opencollective",
        "url": "https://opencollective.com/express"
      }
    },
    "node_modules/unpipe": {
      "version": "1.0.0",
      "resolved": "https://registry.npmjs.org/unpipe/-/unpipe-1.0.0.tgz",
      "integrity": "sha512-pjy2bYhSsufwWlKwPc+l3cN7+wuJlK6uz0YdJEOlQDbl6jo/YlPi4mb8agUkVC8BF7V8NuzeyPNqRksA3hztKQ==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.8"
      }
    },
    "node_modules/vary": {
      "version": "1.1.2",
      "resolved": "https://registry.npmjs.org/vary/-/vary-1.1.2.tgz",
      "integrity": "sha512-BNGbWLfd0eUPabhkXUVm0j8uuvREyTh5ovRa/dyow/BqAbZJyC+5fU+IzQOzmAKzYqYRAISoRhdQr3eIZ/PXqg==",
      "license": "MIT",
      "engines": {
        "node": ">= 0.8"
      }
    },
    "node_modules/wrappy": {
      "version": "1.0.2",
      "resolved": "https://registry.npmjs.org/wrappy/-/wrappy-1.0.2.tgz",
      "integrity": "sha512-l4Sp/DRseor9wL6EvV2+TuQn63dMkPjZ/sp9XkghTEbV9KlPS1xUsZ3u7/IQO4wxtcFB4bgpQPRcR3QCvezPcQ==",
      "license": "ISC"
    }
  }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\mcmovilbackend\package.json ====================

{
  "name": "mcmovilbackend",
  "version": "1.0.0",
  "description": "",
  "main": "server.js",
  "scripts": {
    "test": "echo \"Error: no test specified\" && exit 1",
    "start": "node server.js"
  },
  "keywords": [],
  "author": "",
  "license": "ISC",
  "type": "commonjs",
  "dependencies": {
    "cors": "^2.8.6",
    "express": "^5.3.0"
  }
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\mcmovilbackend\server.js ====================

const express = require('express');
const cors = require('cors');
const crypto = require('crypto');
const { DatabaseSync } = require('node:sqlite');

const app = express();
app.use(cors());
app.use(express.json());

const db = new DatabaseSync('./mcmovil_backend.db');

db.exec(`
  CREATE TABLE IF NOT EXISTS ordenes (
    id TEXT PRIMARY KEY,
    equipoId TEXT,
    clienteId TEXT,
    fechaIngreso TEXT,
    estado TEXT,
    diagnostico TEXT,
    montoTotal REAL DEFAULT 0,
    detalleServicios TEXT DEFAULT ''
  );

  CREATE TABLE IF NOT EXISTS usuarios (
    id TEXT PRIMARY KEY,
    nombre TEXT NOT NULL,
    correo TEXT UNIQUE NOT NULL,
    rol TEXT NOT NULL,
    telefono TEXT DEFAULT '',
    empresa TEXT DEFAULT '',
    salt TEXT NOT NULL,
    claveHash TEXT NOT NULL
  );
`);

const ROLES_VALIDOS = new Set(['CLIENTE', 'RECEPCIONISTA', 'TECNICO', 'ADMINISTRADOR']);
const codigosRecuperacion = new Map();

function crearHash(clave, salt) {
  return crypto.scryptSync(clave, salt, 32).toString('hex');
}

function verificarClave(clave, salt, hashGuardado) {
  const hashIngresado = Buffer.from(crearHash(clave, salt), 'hex');
  const hashAlmacenado = Buffer.from(hashGuardado, 'hex');
  return hashIngresado.length === hashAlmacenado.length &&
    crypto.timingSafeEqual(hashIngresado, hashAlmacenado);
}

function usuarioPublico(row) {
  return {
    id: row.id,
    nombre: row.nombre,
    correo: row.correo,
    rol: row.rol,
    telefono: row.telefono || null,
    empresa: row.empresa || null
  };
}

// Semilla de órdenes
const count = db.prepare('SELECT COUNT(*) AS total FROM ordenes').get().total;
if (count === 0) {
  const insert = db.prepare('INSERT INTO ordenes VALUES (?, ?, ?, ?, ?, ?, ?, ?)');
  insert.run('101', 'EQ-550', 'CLI-01', '10-10-2026', 'COTIZADO_PENDIENTE', 'Falla en tarjeta de video', 45000.0, 'Limpieza profunda');
  insert.run('102', 'EQ-720', 'CLI-01', '14-10-2026', 'INGRESADO', 'Revisión general de batería', 0.0, '');
}

// Semilla de 4 usuarios (uno por rol)
const seedUsuario = db.prepare(
  'INSERT OR IGNORE INTO usuarios (id, nombre, correo, rol, telefono, empresa, salt, claveHash) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
);
[
  ['USR-CLI-01', 'Cliente Demo', 'cliente@cliente.com', 'CLIENTE', 'cliente123'],
  ['USR-REC-01', 'Recepcionista Demo', 'recepcion@recepcion.com', 'RECEPCIONISTA', 'recepcion123'],
  ['USR-TEC-01', 'Técnico Demo', 'tecnico@tecnico.com', 'TECNICO', 'tecnico123'],
  ['USR-ADM-01', 'Admin Demo', 'admin@admin.com', 'ADMINISTRADOR', 'admin123']
].forEach(([id, nombre, correo, rol, clave]) => {
  const salt = crypto.randomBytes(16).toString('hex');
  seedUsuario.run(id, nombre, correo, rol, '', 'MCmovil Care', salt, crearHash(clave, salt));
});

// --- AUTENTICACIÓN Y PERFIL ---

app.post('/api/auth/login', (req, res) => {
  const { correo = '', clave = '' } = req.body;
  const correoLimpio = String(correo).trim().toLowerCase();
  const row = db.prepare('SELECT * FROM usuarios WHERE correo = ?').get(correoLimpio);

  if (!row || !verificarClave(String(clave), row.salt, row.claveHash)) {
    return res.status(401).json({ detail: 'Correo o contraseña inválidos' });
  }

  res.json({
    token: 'jwt-token-mcmovil-2026',
    usuario: usuarioPublico(row)
  });
});

app.post('/api/auth/registro', (req, res) => {
  const { nombre = '', correo = '', clave = '', rol = 'CLIENTE', telefono = '', empresa = '' } = req.body;
  const nombreLimpio = String(nombre).trim();
  const correoLimpio = String(correo).trim().toLowerCase();
  const rolFinal = ROLES_VALIDOS.has(String(rol).toUpperCase()) ? String(rol).toUpperCase() : 'CLIENTE';

  if (nombreLimpio.length < 3 || !correoLimpio.includes('@') || String(clave).length < 6) {
    return res.status(400).json({ detail: 'Datos de registro inválidos (clave mín. 6 caracteres)' });
  }

  const existe = db.prepare('SELECT id FROM usuarios WHERE correo = ?').get(correoLimpio);
  if (existe) return res.status(409).json({ detail: 'El correo ya está registrado' });

  const id = 'USR-' + crypto.randomUUID().slice(0, 8).toUpperCase();
  const salt = crypto.randomBytes(16).toString('hex');
  const hash = crearHash(String(clave), salt);

  db.prepare(
    'INSERT INTO usuarios (id, nombre, correo, rol, telefono, empresa, salt, claveHash) VALUES (?, ?, ?, ?, ?, ?, ?, ?)'
  ).run(id, nombreLimpio, correoLimpio, rolFinal, String(telefono || ''), String(empresa || ''), salt, hash);

  const creado = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
  res.status(201).json({
    token: 'jwt-token-mcmovil-2026',
    usuario: usuarioPublico(creado)
  });
});

app.post('/api/auth/recuperar-clave/codigo', (req, res) => {
  const correoLimpio = String(req.body.correo || '').trim().toLowerCase();
  const row = db.prepare('SELECT id FROM usuarios WHERE correo = ?').get(correoLimpio);
  if (!row) return res.status(404).json({ detail: 'No existe cuenta para ese correo' });

  const codigo = String(crypto.randomInt(100000, 1000000));
  codigosRecuperacion.set(correoLimpio, {
    codigo,
    expira: Date.now() + 10 * 60 * 1000
  });

  res.json({
    mensaje: 'Código temporal generado (simulación académica)',
    codigoSimulado: codigo
  });
});

app.post('/api/auth/recuperar-clave', (req, res) => {
  const correoLimpio = String(req.body.correo || '').trim().toLowerCase();
  const codigo = String(req.body.codigo || '').trim();
  const nuevaClave = String(req.body.nuevaClave || '');

  const registro = codigosRecuperacion.get(correoLimpio);
  if (!registro || registro.expira < Date.now() || registro.codigo !== codigo) {
    return res.status(400).json({ detail: 'Código inválido o expirado' });
  }
  if (nuevaClave.length < 6) {
    return res.status(400).json({ detail: 'La nueva contraseña debe tener al menos 6 caracteres' });
  }

  const salt = crypto.randomBytes(16).toString('hex');
  const hash = crearHash(nuevaClave, salt);
  db.prepare('UPDATE usuarios SET salt = ?, claveHash = ? WHERE correo = ?').run(salt, hash, correoLimpio);
  codigosRecuperacion.delete(correoLimpio);

  res.json({ mensaje: 'Contraseña actualizada correctamente' });
});

app.get('/api/usuarios/:id', (req, res) => {
  const row = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(req.params.id);
  if (!row) return res.status(404).json({ detail: 'Usuario no encontrado' });
  res.json(usuarioPublico(row));
});

app.put('/api/usuarios/:id', (req, res) => {
  const { id } = req.params;
  const row = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
  if (!row) return res.status(404).json({ detail: 'Usuario no encontrado' });

  const nombre = String(req.body.nombre ?? row.nombre).trim();
  const correo = String(req.body.correo ?? row.correo).trim().toLowerCase();
  const telefono = String(req.body.telefono ?? row.telefono ?? '').trim();
  const empresa = String(req.body.empresa ?? row.empresa ?? '').trim();

  if (nombre.length < 3 || !correo.includes('@')) {
    return res.status(400).json({ detail: 'Nombre o correo inválido' });
  }

  let salt = row.salt;
  let claveHash = row.claveHash;
  if (req.body.nuevaClave) {
    if (!verificarClave(String(req.body.claveActual || ''), row.salt, row.claveHash)) {
      return res.status(401).json({ detail: 'Contraseña actual incorrecta' });
    }
    if (String(req.body.nuevaClave).length < 6) {
      return res.status(400).json({ detail: 'La nueva contraseña debe tener al menos 6 caracteres' });
    }
    salt = crypto.randomBytes(16).toString('hex');
    claveHash = crearHash(String(req.body.nuevaClave), salt);
  }

  db.prepare(
    'UPDATE usuarios SET nombre = ?, correo = ?, telefono = ?, empresa = ?, salt = ?, claveHash = ? WHERE id = ?'
  ).run(nombre, correo, telefono, empresa, salt, claveHash, id);

  const actualizado = db.prepare('SELECT * FROM usuarios WHERE id = ?').get(id);
  res.json(usuarioPublico(actualizado));
});

// --- ENDPOINTS CRUD ÓRDENES ---

app.get('/api/ordenes', (req, res) => {
  const rows = db.prepare('SELECT * FROM ordenes').all();
  res.json(rows);
});

app.post('/api/ordenes', (req, res) => {
  const { equipoId, clienteId = 'CLI-01', fechaIngreso, estado = 'INGRESADO', diagnostico } = req.body;
  const nuevoId = crypto.randomUUID().slice(0, 6).toUpperCase();

  db.prepare(
    'INSERT INTO ordenes (id, equipoId, clienteId, fechaIngreso, estado, diagnostico) VALUES (?, ?, ?, ?, ?, ?)'
  ).run(nuevoId, equipoId, clienteId, fechaIngreso, estado, diagnostico);

  const creada = db.prepare('SELECT * FROM ordenes WHERE id = ?').get(nuevoId);
  res.status(201).json(creada);
});

app.post('/api/ordenes/:id/cotizacion', (req, res) => {
  const { id } = req.params;
  const { diagnostico, montoTotal, detallesServicios } = req.body;

  db.prepare(
    "UPDATE ordenes SET diagnostico = ?, montoTotal = ?, detalleServicios = ?, estado = 'COTIZADO_PENDIENTE' WHERE id = ?"
  ).run(diagnostico, montoTotal, detallesServicios, id);

  const actualizada = db.prepare('SELECT * FROM ordenes WHERE id = ?').get(id);
  if (!actualizada) return res.status(404).json({ detail: 'Orden no encontrada' });
  res.json(actualizada);
});

app.put('/api/ordenes/:id/estado', (req, res) => {
  const { id } = req.params;
  const { nuevoEstado } = req.body;
  const estadoFinal = nuevoEstado === 'APROBADO' ? 'EN_REPARACION' : nuevoEstado;

  db.prepare('UPDATE ordenes SET estado = ? WHERE id = ?').run(estadoFinal, id);

  const actualizada = db.prepare('SELECT * FROM ordenes WHERE id = ?').get(id);
  if (!actualizada) return res.status(404).json({ detail: 'Orden no encontrada' });
  res.json(actualizada);

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\build.gradle.kts ====================

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
    id("com.google.devtools.ksp")
}

android {
    namespace = "com.example.macmovilcare"
    compileSdk = 35

    lint {
        checkReleaseBuilds = false
        abortOnError = false
    }

    defaultConfig {
        applicationId = "com.example.macmovilcare"
        minSdk = 24
        targetSdk = 35
        versionCode = 1
        versionName = "1.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }

    kotlinOptions {
        jvmTarget = "11"
    }

    buildFeatures {
        compose = true
    }
}

dependencies {
    // Compose & AndroidX Core
    implementation(platform("androidx.compose:compose-bom:2024.10.01"))
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.material:material-icons-extended")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-graphics")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")

    // Room Database
    implementation("androidx.room:room-runtime:2.6.1")
    implementation("androidx.room:room-ktx:2.6.1")
    ksp("androidx.room:room-compiler:2.6.1")

    // DataStore Preferences
    implementation("androidx.datastore:datastore-preferences:1.0.0")

    // Retrofit + Navigation
    implementation("com.squareup.retrofit2:retrofit:2.9.0")
    implementation("com.squareup.retrofit2:converter-gson:2.9.0")
    implementation("androidx.navigation:navigation-compose:2.8.3")

    // Cargar imagen QR desde la API en línea
    implementation("io.coil-kt:coil-compose:2.7.0")

    // Escáner de Códigos QR con cámara (Google ML Kit + CameraX)
    implementation("com.google.mlkit:barcode-scanning:17.3.0")
    implementation("androidx.camera:camera-camera2:1.4.0")
    implementation("androidx.camera:camera-lifecycle:1.4.0")
    implementation("androidx.camera:camera-view:1.4.0")

    // Inicio de sesión con Google (Credential Manager)
    implementation("androidx.credentials:credentials:1.3.0")
    implementation("androidx.credentials:credentials-play-services-auth:1.3.0")
    implementation("com.google.android.libraries.identity.googleid:googleid:1.1.1")

    // Testing & Debug
    testImplementation("junit:junit:4.13.2")
    testImplementation("io.mockk:mockk:1.13.12")
    testImplementation("org.jetbrains.kotlinx:kotlinx-coroutines-test:1.8.1")
    androidTestImplementation(platform("androidx.compose:compose-bom:2024.10.01"))
    androidTestImplementation("androidx.compose.ui:ui-test-junit4")
    androidTestImplementation("androidx.test.espresso:espresso-core:3.6.1")
    androidTestImplementation("androidx.test.ext:junit:1.2.1")
    debugImplementation("androidx.compose.ui:ui-test-manifest")
    debugImplementation("androidx.compose.ui:ui-tooling")
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\app\build.gradle.kts ====================

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
    id("com.google.devtools.ksp")
}

android {
    namespace = "com.example.macmovilcare"
    compileSdk = 35

    lint {
        checkReleaseBuilds = false
        abortOnError = false
    }

    defaultConfig {
        applicationId = "com.example.macmovilcare"
        minSdk = 24
        targetSdk = 35
        versionCode = 1
        versionName = "1.0"

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro"
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }

    kotlinOptions {
        jvmTarget = "11"
    }

    buildFeatures {
        compose = true
    }
}

dependencies {
    // Compose & AndroidX Core
    implementation(platform("androidx.compose:compose-bom:2024.10.01"))
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.material:material-icons-extended")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.ui:ui-graphics")
    implementation("androidx.compose.ui:ui-tooling-preview")
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("androidx.lifecycle:lifecycle-runtime-ktx:2.8.7")

    // Room Database
    implementation("androidx.room:room-runtime:2.6.1")
    implementation("androidx.room:room-ktx:2.6.1")
    ksp("androidx.room:room-compiler:2.6.1")

    // DataStore Preferences
    implementation("androidx.datastore:datastore-preferences:1.0.0")

    // Retrofit + Navigation
    implementation("com.squareup.retrofit2:retrofit:2.9.0")
    implementation("com.squareup.retrofit2:converter-gson:2.9.0")
    implementation("androidx.navigation:navigation-compose:2.8.3")

    // Cargar imagen QR desde la API en línea
    implementation("io.coil-kt:coil-compose:2.7.0")

    // Escáner de Códigos QR con cámara (Google ML Kit + CameraX)
    implementation("com.google.mlkit:barcode-scanning:17.3.0")
    implementation("androidx.camera:camera-camera2:1.4.0")
    implementation("androidx.camera:camera-lifecycle:1.4.0")
    implementation("androidx.camera:camera-view:1.4.0")

    // Inicio de sesión con Google (Credential Manager)
    implementation("androidx.credentials:credentials:1.3.0")
    implementation("androidx.credentials:credentials-play-services-auth:1.3.0")
    implementation("com.google.android.libraries.identity.googleid:googleid:1.1.1")

    // Testing & Debug
    testImplementation("junit:junit:4.13.2")
    testImplementation("io.mockk:mockk:1.13.12")
    testImplementation("org.jetbrains.kotlinx:kotlinx-coroutines-test:1.8.1")
    androidTestImplementation(platform("androidx.compose:compose-bom:2024.10.01"))
    androidTestImplementation("androidx.compose.ui:ui-test-junit4")
    androidTestImplementation("androidx.test.espresso:espresso-core:3.6.1")
    androidTestImplementation("androidx.test.ext:junit:1.2.1")
    debugImplementation("androidx.compose.ui:ui-test-manifest")
    debugImplementation("androidx.compose.ui:ui-tooling")
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\build.gradle.kts ====================

// Top-level build file where you can add configuration options common to all sub-projects/modules.
plugins {
    id("com.android.application") version "8.7.2" apply false
    id("org.jetbrains.kotlin.android") version "2.0.21" apply false
    id("org.jetbrains.kotlin.plugin.compose") version "2.0.21" apply false
    id("com.google.devtools.ksp") version "2.0.21-1.0.28" apply false
}

==================== D:\Informatica\2026\Cuarto Semestre\Desarrollo de Aplicaciones Moviles\App-21-11-2026\settings.gradle.kts ====================

pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
plugins {
    id("org.gradle.toolchains.foojay-resolver-convention") version "1.0.0"
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
    }
}

rootProject.name = "MACMovilCare"
include(":app")
