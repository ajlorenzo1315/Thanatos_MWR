# Thanatos MWR v1.0.0 — Laboratorio académico

Copia revisada del material adjunto. Mantiene paquete org.thanatos.thanatosmwr, compilación x86, API objetivo 35 y mínimo 26 (Android 8/8.1). No modifica los originales.

## Alcance
Panel visible con lectura del dataset SMS sintético incluido, análisis de cinco archivos de prueba, duplicados, ZIP local, privacidad simulada, versión del sistema, benchmark real y exportación manual de informe local. No hay lectura de SMS privados, GPS, captura de otras apps, servicios persistentes, servidor receptor ni control remoto. El experimento de equivalencia es independiente y utiliza funciones aritméticas inocuas. No hay evasión ni mutación del APK.

## Compilación
Conserva una copia de tu carpeta mobile anterior. Copia los archivos de mobile del ZIP sobre tu proyecto de laboratorio (sin borrar tu caché .buildozer), revisa las diferencias en buildozer.spec, activa .venv y ejecuta desde mobile:
    python -m unittest discover -s tests -v
    python -m py_compile main.py modules/*.py
    buildozer -v android debug
Instala la APK debug en tu emulador autorizado con el ADB de Windows que ya tienes configurado. No se ha compilado aquí: requieren tu SDK, NDK, Java y Android Studio.

## Evidencias
El informe local se guarda en el directorio privado de la propia app, con nombre y ruta visibles. Contiene resultados medidos y recuentos, no textos SMS ni remitentes. La compresión de las cinco muestras pequeñas puede aumentar el tamaño por la cabecera ZIP; no altera ni elimina los originales. Se crean como máximo dos archivos ZIP por directorio de prueba.

## Experimento independiente
    python experiments/equivalence.py

## Visor local
Abre tools/report_viewer.html en el navegador y selecciona manualmente un informe JSON del laboratorio. El visor no tiene backend ni envía datos. No es un portal online ni de administración remota.

## v1.1 — Consentimiento, diseño y guardado incremental
Antes de ejecutar una prueba se muestra un aviso y se requiere aceptación. El panel tiene acciones visibles y una barra de estado. Cada prueba de la sesión completa guarda atómicamente un único informe JSON local (incluso si se detiene). No se inicia trabajo en segundo plano; si Android pausa la actividad, la sesión se cancela. Los informes solo contienen agregados, sin contenido SMS, remitentes, historial, identificadores ni ubicación. Protección familiar utiliza tres ejemplos ficticios, no captura búsquedas. El visor local admite informes parciales. La notificación es un indicador dentro de la propia aplicación, no una notificación persistente de Android ni un servicio.

## v1.2 — APK y portal HTTP de consulta
Desde la raíz, ejecuta `python portal/server.py` y abre http://127.0.0.1:8080. El portal es local y de solo lectura. Incluye un informe de ejemplo identificado expresamente como generado en escritorio, no en Android. Puedes eliminar ese ejemplo y copiar manualmente los informes agregados que genera la APK en portal/reports. No existe enlace directo al dispositivo, transferencia automática, recolección de SMS privados o historial ni control remoto. El aviso inicial de consentimiento y la cancelación en segundo plano de v1.1 se conservan.
