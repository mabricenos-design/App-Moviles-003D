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