# Thanatos MWR v1.4 — Control Center
Actualización del portal local de informes de v1.3. Incluye la aplicación Kivy v1.2 y el experimento independiente de equivalencia de código. La APK no cambia y no necesita recompilarse si ya tienes esa versión instalada.

## Alcance
El portal presenta métricas agregadas y ejemplos sintéticos, mediante importación manual de informes. No recibe datos del móvil por red, no ejecuta órdenes remotas ni recoge mensajes privados, pantallas, ubicaciones o historiales de terceros. Los informes de escritorio se identifican como tales. Los datos no medidos aparecen como Pendiente.

## Instalación
Descomprime el ZIP en una carpeta nueva. Para integrar en tu repositorio existente, conserva tus informes y configuración y copia/revisa los archivos de portal/ y tools/check_server.py; no reemplaces mobile/ si ya tienes v1.2. No borres .buildozer.

## Portal (Python 3, biblioteca estándar)
Desde la raíz, terminal 1:
    python3 portal/server.py

Abre http://127.0.0.1:8080 en el navegador. Usa Actualizar, selector de informe, navegación y filtro del histórico.
Terminal 2:
    python3 tools/check_server.py
    curl http://127.0.0.1:8080/health
    curl http://127.0.0.1:8080/api/summary

Añade manualmente exclusivamente un informe agregado del laboratorio en portal/reports/report_*.json. Actualiza el panel. El ejemplo incluido es de escritorio; no es una medición en Android.

## Pruebas
    python3 -m unittest discover -s portal -v
    (cd mobile && python3 -m unittest discover -s tests -v)
    python3 experiments/equivalence.py

## APK (opcional, si aún no tienes v1.2)
En WSL, con tu entorno de Buildozer configurado:
    cd mobile
    buildozer -v android debug
    ADB_WIN="/mnt/c/Users/ajlor/AppData/Local/Android/Sdk/platform-tools/adb.exe"
    "$ADB_WIN" devices -l
    ls -lh bin/*.apk

Selecciona la APK debug recién generada y usa:
    "$ADB_WIN" -s emulator-5554 install -r bin/NOMBRE_REAL.apk

Abre Thanatos en el emulador. Lee el aviso, acepta y ejecuta la sesión completa de laboratorio. No se recogen datos privados. El informe local se guarda incrementalmente, y la sesión se cancela al pausar la actividad. Sigue el mecanismo de exportación manual de tu versión de laboratorio. No hay enlace de red APK-portal.

## Git (desde tu repositorio)
    git status
    git add portal/server.py portal/dashboard.html portal/dashboard.css portal/dashboard.js portal/test_portal.py tools/check_server.py README.md
    git diff --cached --stat
    git commit -m "feat(portal): redesign local laboratory dashboard and add report filters"
    git push

No incluyas .venv, .buildozer, APKs o informes privados en Git.

## Validación
Pruebas de Python y HTTP ejecutadas en el entorno de desarrollo; la APK no fue recompilada ni instalada aquí. No se valida el renderizado visual en un navegador de Android.

## v1.5 — ampliación de análisis histórico Android
La APK no cambia. Se añaden experimentos offline en escritorio, inventario de APK de solo lectura, documentación y pruebas. El portal sigue siendo de consulta local; no se añade envío desde Android ni un receptor remoto.

    python -m pip install -r requirements-lab.txt
    python experiments/crypto/crypto_lab.py
    python experiments/apk_inventory.py mobile/bin/thanatosmwr-1.2.0-x86-debug.apk
    python -m unittest discover -s tests -v

El inventario requiere la APK real del alumno (no incluida). Consulta docs/MEMORIA_BORRADOR.md y docs/VIDEO.md. El JSON criptográfico de ejemplo contiene mediciones de escritorio, no de Android. No demuestra HTTPS.

Para documentar tu propio emulador (WSL):
    ADB_WIN="/mnt/c/Users/ajlor/AppData/Local/Android/Sdk/platform-tools/adb.exe"
    "$ADB_WIN" -s emulator-5554 shell getprop ro.build.version.release
    "$ADB_WIN" -s emulator-5554 shell getprop ro.build.version.sdk
    "$ADB_WIN" -s emulator-5554 shell getprop ro.build.version.security_patch
    "$ADB_WIN" -s emulator-5554 shell uname -m

Commit sugerido:
    git add experiments/crypto/crypto_lab.py experiments/apk_inventory.py tests/test_lab15.py requirements-lab.txt docs/ README.md
    git commit -m "feat(lab): add offline cryptography and read-only APK inventory"

## v1.6 — trazabilidad y panel criptográfico
Ejecuta `python experiments/crypto/crypto_lab.py`, después `python portal/server.py` y abre la sección Criptografía. El endpoint de solo lectura /api/crypto muestra métricas y verificaciones del fichero local fijo, sin claves ni payloads arbitrarios. Se conserva la APK v1.2 y no cambia su red. Consulta docs/MATRIZ_REQUISITOS.md para el protocolo y los huecos del ejercicio.

## v1.7 — comparación real HTTP/HTTPS (independiente)
Requiere OpenSSL en WSL. Ejecuta:
    python experiments/tls_demo.py
    python -m unittest discover -s tests -v
Se crean dos listeners temporales en loopback para una respuesta fija de prueba. Se verifica el certificado efímero y se comprueba que rechaza una CA no confiable. No se instala ningún certificado en Android ni se conecta con la APK. Se eliminan automáticamente los certificados temporales al terminar. El portal sigue en HTTP de solo lectura y no acepta datos remotos. El resultado se guarda en evidence/tls_demo.json.

## v1.8 — aplicación integrada
La interfaz Android pasa a v1.8 y añade integridad SHA-256/HMAC, entropía de muestra fija y equivalencia de expresiones aritméticas. La sesión completa guarda ocho etapas. La prueba AES del proveedor Android es un vector fijo público de mensaje vacío (AES-128-GCM), disponible como acción separada; no está probada en emulador aquí y no cifra archivos ni envía datos. AES-256-GCM y la comparación TLS de escritorio siguen siendo experimentos separados. Se desactiva android.allow_backup. No se añaden permisos ni red.
Para actualizar la aplicación, recompila desde mobile con buildozer -v android debug y usa el APK v1.8.0 recién generado. Se conservan el identificador de paquete y la ABI x86; no es necesario borrar .buildozer. En caso de firma incompatible, comprueba primero las firmas y no desinstales sin conservar datos.
