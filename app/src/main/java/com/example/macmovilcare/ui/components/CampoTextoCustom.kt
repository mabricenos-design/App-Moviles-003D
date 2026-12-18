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