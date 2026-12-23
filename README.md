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
