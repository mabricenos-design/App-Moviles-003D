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