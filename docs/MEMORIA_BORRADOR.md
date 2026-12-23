# Thanatos MWR — Exercise 1
## 2. Introducción
Laboratorio sobre riesgos de aplicaciones Android y análisis de una APK de prueba. Android 8 (API 26) y Android 8.1 (API 27) son plataformas históricas elegidas para estudiar diferencias de seguridad. No se afirma que la versión por sí sola sea vulnerable a un exploit concreto.
### 2.1 Alcance
Emulador propio, sin cuentas personales, sin acceso a datos de terceros. Dataset sintético, procesamiento visible, informes agregados manuales. Las mediciones realizadas en escritorio no son mediciones de Android.
### 2.2 Planificación
Preparación del entorno, experimentos, análisis estático/dinámico, informe y vídeo. Completar con fechas efectivas.
## 3. Consideraciones generales
### 3.1 Metodología
Registrar versiones y parche de seguridad. Ejecutar pruebas repetibles. Separar observaciones, hipótesis y limitaciones.
### 3.2 Software y hardware
WSL2, Python, Kivy, Buildozer, Android Studio, ADB, Wireshark. Completar con la evidencia de las versiones y hardware reales.
## 4. Desarrollo
### 4.1 Vulnerabilidad usada
El laboratorio representa el riesgo de permisos excesivos y confianza del usuario. No se ha explotado una vulnerabilidad concreta; no afirmar CVE explotada. Android 8 introdujo restricciones de ejecución en segundo plano. Comparar documentalmente el mecanismo de permisos, aislamiento y ciclo de vida con sistemas posteriores. Registrar targetSdk, minSdk y nivel de parche sin inferir vulnerabilidad por antigüedad.
### 4.2 Funcionalidades
Análisis de archivos de prueba, duplicados, compresión, informes, mediciones, privacidad simulada, muestras SMS ficticias. El experimento criptográfico es independiente y usa AES-256-GCM sobre contenido fijo. El inventario APK es de solo lectura. El experimento de equivalencia de código no cambia la APK ni evade detección.
### 4.3 Envío a servidor
El portal existente responde a consultas HTTP locales y devuelve agregados de informes importados manualmente. Registrar petición GET y respuesta. No hay envío desde la APK; el requisito de envío a servidor desde el malware, si se interpreta así, queda pendiente y requiere validar el alcance con el docente. El experimento AES-GCM es offline, no un túnel de red ni una demostración de HTTPS. No confundir ambos.
## 5. Conclusiones
Completar con resultados reales de pruebas, limitaciones, diferencias entre hipótesis y evidencias. No atribuir a Android resultados medidos en WSL. La entropía alta no prueba por sí sola que exista cifrado ni malware.
## Referencias
- Android Developers: https://developer.android.com/about/versions/oreo/background.html
- Android Developers: https://developer.android.com/about/versions/oreo/android-8.0-changes
