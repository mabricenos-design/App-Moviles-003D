package com.example.macmovilcare.data.remote.dto

data class UsuarioDto(
    val id: String,
    val nombre: String,
    val correo: String,
    val rol: String,
    val telefono: String? = null,
    val empresa: String? = null
)