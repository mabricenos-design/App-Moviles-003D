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

        // Dentro de companion object:
        val KEY_TOKEN = stringPreferencesKey("jwt_token")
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

    suspend fun guardarSesionCompleta(usuario: Usuario, token: String? = null) {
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
            if (token.isNullOrBlank()) {
                preferences.remove(KEY_TOKEN)
            } else {
                preferences[KEY_TOKEN] = token
            }
        }
    }

    suspend fun obtenerToken(): String? {
        return context.dataStore.data.first()[KEY_TOKEN]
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
            preferences.remove(KEY_TOKEN)
        }
    }
}