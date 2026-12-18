# MACMovilCare (MCmovil Care)

![Kotlin](https://img.shields.io/badge/Kotlin-2.0.21-7F52FF?logo=kotlin&logoColor=white)
![Jetpack Compose](https://img.shields.io/badge/Jetpack%20Compose-BOM%202024.10.01-4285F4?logo=jetpackcompose&logoColor=white)
![Material 3](https://img.shields.io/badge/Material%203-Design-6750A4?logo=materialdesign&logoColor=white)
![Android](https://img.shields.io/badge/Android-minSdk%2024%20%7C%20targetSdk%2035-3DDC84?logo=android&logoColor=white)
![Credential Manager](https://img.shields.io/badge/Auth-Google%20Sign--In%20%7C%20Credential%20Manager-4285F4?logo=google&logoColor=white)
![Room](https://img.shields.io/badge/Room-2.6.1%20(v2)-0F9D58)
![DataStore](https://img.shields.io/badge/DataStore-1.0.0-4285F4)
![Retrofit](https://img.shields.io/badge/Retrofit-2.9.0-48B983)
![OkHttp](https://img.shields.io/badge/OkHttp-REST%20%2F%20QR-000000)
![Coil](https://img.shields.io/badge/Coil-2.7.0-FF6F00)
![CameraX](https://img.shields.io/badge/CameraX-1.4.0-4285F4)
![ML Kit](https://img.shields.io/badge/ML%20Kit-Barcode%20Scanning-F4B400)
![Gradle](https://img.shields.io/badge/Gradle-9.6.0-02303A?logo=gradle&logoColor=white)
![Node.js](https://img.shields.io/badge/Node.js-%E2%89%A5%2022.13-339933?logo=nodedotjs&logoColor=white)
![Express](https://img.shields.io/badge/Express-5.3.0-000000?logo=express&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-node%3Asqlite-003B57?logo=sqlite&logoColor=white)
![JUnit](https://img.shields.io/badge/Tests-JUnit4%20%2B%20MockK-25A162)

*(Nota: las versiones de las insignias heredadas de Gradle/Node/librerías provienen del README previo; verificar si cambiaron en `build.gradle.kts` o `package.json`.)*

## 1. Nombre del proyecto y descripción

**MACMovilCare** (marca en la interfaz: **MCmovil Care – Soporte Técnico Especializado**) es una aplicación móvil Android desarrollada en **Kotlin y Jetpack Compose** para la **gestión integral de órdenes de trabajo de un taller de reparación y soporte técnico**, acompañada de un **microservicio REST propio** (Node.js + Express + SQLite).

**Problema que resuelve:** digitaliza el ciclo completo de atención de un equipo en el taller, reemplazando el seguimiento manual en papel, llamadas o mensajes sueltos:

> Registro / Acceso (incluye Google Sign-In) → Ingreso de la solicitud → Diagnóstico, evidencia fotográfica y cotización → Autorización del cliente → Avance de reparación → Retiro seguro mediante código QR sincronizado en la nube

La app opera con **cuatro roles** (**Cliente**, **Recepcionista**, **Técnico** y **Administrador**), cada uno con su vista, acciones y permisos específicos, e incorpora **internacionalización (ES/EN)**, **3 temas de apariencia** y **opciones avanzadas de accesibilidad** en tiempo real.

| Dato | Detalle |
|------|---------|
| Asignatura | Desarrollo de Aplicaciones Móviles — Cuarto Semestre |
| Docente / Sección | Miguel Jesus Acevedo Cadiz / 003D |
| Repositorio | https://github.com/mabricenos-design/App-Moviles-003D (rama `MacMovilV3`) |
| Paquete Android | `com.example.macmovilcare` |
| Versión | 1.0 (`versionCode` 1) |
| Base de datos local | Room (`macmovil_care.db`, esquema **v2**) + DataStore (`user_settings`) |

### Arquitectura y estructura

La aplicación sigue el patrón **MVVM + Repository**, utilizando **Room como fuente única de verdad** para las órdenes de trabajo (con respaldo local ante fallos de red) y **CompositionLocalProvider** para actualizar en vivo idioma, tema, densidad tipográfica y accesibilidad sin reiniciar la `Activity`.

```text
App-Moviles-003D/
├── app/                                   # Aplicación Android (Kotlin + Jetpack Compose)
│   └── src/
│       ├── main/java/com/example/macmovilcare/
│       │   ├── MainActivity.kt               # Punto de entrada (detecta esPantallaAncha >= 600 dp)
│       │   ├── navigation/
│       │   │   └── AppNavigation.kt          # NavHost (6 rutas) + EditarPerfilDialog
│       │   ├── model/
│       │   │   ├── ConfiguracionApp.kt       # Idioma, tema, escala de texto, daltonismo, accesibilidad
│       │   │   ├── Cotizacion.kt · Equipo.kt · Evidencia.kt · Garantia.kt · Mantencion.kt
│       │   │   ├── OrdenTrabajo.kt           # Modelo + enum EstadoOrden (8 estados)
│       │   │   ├── Usuario.kt                # Modelo + enum RolUsuario (4 roles)
│       │   │   ├── FormularioUiState.kt      # Login, Registro, Recuperación y Perfil UI states
│       │   │   └── FormularioErrores.kt      # SolicitudUiState y SolicitudErrores
│       │   ├── data/
│       │   │   ├── auth/GoogleAuthHelper.kt  # Google Sign-In con Credential Manager
│       │   │   ├── local/
│       │   │   │   ├── AppDatabase.kt        # Room DB v2 (macmovil_care.db)
│       │   │   │   ├── UserPreferences.kt    # DataStore (sesión + cuentas_locales_json)
│       │   │   │   ├── dao/OrdenesDao.kt
│       │   │   │   └── entity/OrdenEntity.kt
│       │   │   ├── remote/
│       │   │   │   ├── ApiService.kt · RetrofitClient.kt
│       │   │   │   ├── IndicadoresApiService.kt · IndicadoresDto.kt · RetrofitIndicadoresClient.kt
│       │   │   │   ├── RetiroQrApiService.kt # QuickChart QR + sync en ntfy.sh (token SHA-256)
│       │   │   │   └── dto/                  # OrdenDto, PeticionesDto, UsuarioDto
│       │   │   └── repository/MCmovilRepository.kt
│       │   ├── viewmodel/
│       │   │   ├── AuthViewModel.kt          # Login, Google, registro, recuperación, perfil y roles
│       │   │   ├── ConfiguracionViewModel.kt # Estado de idioma, tema y accesibilidad *(verificar)*
│       │   │   ├── OrdenesViewModel.kt       # Órdenes, dólar, evidencias, QR *(verificar)*
│       │   │   └── SolicitudViewModel.kt     # Formulario de nueva solicitud *(verificar)*
│       │   └── ui/
│       │       ├── components/               # CampoTextoCustom, EditarPerfilDialog, EscanerQrDialog,
│       │       │                             # EstadoBadge, PanelConfiguracionDialog, TarjetaEquipo
│       │       ├── screens/                  # LoginScreen, RegistroScreen, RecuperarClaveScreen,
│       │       │                             # HomeScreen, CrearSolicitudesScreen, DetalleOrdenScreen,
│       │       │                             # CargarEvidenciaScreen (pantalla auxiliar no enlazada)
│       │       └── theme/                    # AppStrings (ES/EN), Color, Theme, Type, MacmovilcareTheme
│       ├── test/                             # Pruebas unitarias (JUnit4 + MockK + coroutines-test) *(verificar)*
│       └── androidTest/                      # ExampleInstrumentedTest.kt
├── mcmovilbackend/                        # Microservicio Node.js + Express + SQLite
│   ├── server.js
│   ├── package.json
│   └── mcmovil_backend.db                 # Base SQLite (se crea y siembra automáticamente)
├── build.gradle.kts · settings.gradle.kts · gradle.properties
└── gradlew · gradlew.bat
