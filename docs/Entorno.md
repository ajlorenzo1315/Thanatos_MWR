# **Thanatos_MWR — Guía de preparación del laboratorio**

Vamos a preparar un entorno completo para desarrollar, ejecutar, analizar y detectar una APK experimental inspirada en Anubis, utilizando diferentes versiones de Android.

Aprovecharemos tu equipo Windows, WSL con Ubuntu y los conocimientos de REMnux y Ghidra que ya has adquirido en las prácticas de MWR.

El laboratorio debe permitirte:

- Desarrollar y compilar aplicaciones Android.
- Ejecutar la misma APK en Android 8, Android 10 y una versión moderna.
- Restaurar los dispositivos virtuales a un estado limpio.
- Realizar análisis estático y dinámico.
- Analizar tráfico de red.
- Calcular hashes y entropía.
- Crear reglas de detección.
- Recopilar evidencias para la memoria de la práctica.

## **1. Arquitectura del laboratorio**

Arquitectura propuesta para desarrollar y analizar la APK educativa.

### **Recursos recomendados**

| Recurso           | Mínimo orientativo | Recomendado     |
| ----------------- | ------------------ | --------------- |
| RAM               | 16 GB              | 32 GB           |
| CPU               | 4 núcleos          | 8 núcleos o más |
| Disco disponible  | 60 GB              | 120 GB          |
| Almacenamiento    | SSD                | NVMe            |
| Virtualización    | VT-x o AMD-V       | Activada        |
| Sistema anfitrión | Windows 10         | Windows 11      |
| Emuladores        | 1 simultáneo       | 2-3 simultáneos |

No necesitas comprar ningún dispositivo Android ni utilizar tu teléfono personal.

# **2. Preparar Windows para la virtualización**

## **2.1. Comprobar que tienes activada la virtualización**

Pulsa:

```
Ctrl + Shift + Esc
```

En el Administrador de tareas entra en:

```
Rendimiento → CPU → Virtualización
```

[Does My Processor Support Intel® Virtualization Technology?](https://images.openai.com/static-rsc-4/jIPQa1jzOrau19rXai0Ml7CeH8__ftRiV9hEWsiA1zy0wRC5IYnSEH9KhZgwZSYjrxNLiQxG7yzzYSOLFewzIqYqdh_u3olHJIjwCZr8WqBa_65rzyokvVMWwuL0-FemoBv0KbCVgXyfzPLPM3IO43lS3Z50XrcwMc7W9-doygQ?purpose=inline)

Debe aparecer:

Virtualización: habilitada

Si está deshabilitada, tendrás que entrar en la BIOS y activar Intel VT-x o AMD SVM, dependiendo del procesador.

## **2.2. Activar Windows Hypervisor Platform**

Abre PowerShell como administrador:

```
Get-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform
```

Si aparece desactivado:

```
Enable-WindowsOptionalFeature -Online `
    -FeatureName HypervisorPlatform -All
```

Reinicia Windows si te lo solicita.

Android recomienda utilizar WHPX para la aceleración de sus emuladores en Windows. Es una opción adecuada si también utilizas WSL2.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://developer.android.com\&sz=32)

Android Developers+1



## **2.3. Comprobar WSL**

Desde PowerShell:

```
wsl --list --verbose
```

Deberías obtener algo parecido a:

```
NAME       STATE       VERSION
Ubuntu     Running     2
```

Comprueba también:

```
wsl --status
```

Si ya tienes Ubuntu funcionando con WSL2, no necesitas reinstalarlo.

# **3. Instalar Android Studio**

## **3.1. Descargar**

[Tạo và chạy ứng dụng Android đầu tiên  |  Android Developers](https://images.openai.com/static-rsc-4/VIKpLu0c4bvxg_NfieaiptyKIIM71vKqGq-BngrA8R0O91UyREgsZserJ5T9CVE5CennGKE8R-XLy3b5Bn-hKkY7OZqq-fUvSU940dJVLW4LmXmfnnGJ3fnQBExsBCFczftpWhwrogj7VtCEef5khbgdSTRirieTd-g81yRXTS8?purpose=inline)

**Android Studio**

Entorno oficial de desarrollo Android[Descargar Android Studio](https://developer.android.com/studio?utm_source=chatgpt.com)

Durante la instalación selecciona Android Studio y Android Virtual Device si el instalador ofrece ambos componentes.

En el asistente inicial selecciona la configuración estándar.

No necesitas instalar Java por separado para compilar los proyectos normales de Android Studio, puesto que incorpora su propio entorno Java.

## **3.2. Instalar los SDK**

Abre Android Studio y entra en:

```
Tools → SDK Manager
```

[Integrating Android Performance Tuner into your native Android game  |  Android Developers](https://images.openai.com/static-rsc-4/2siO_68oIj3c3gguSFOExjGrmuuOII2c_LFMBa-41TgiOvltvC24yMxcnmS0e1QOZNhS9u7iWtVLI9qQ6FCMAcBsQPbqI98PJfjilD1cHdgOf7f1O2tg6FNMMxx6apwQF2Tp72QW6MMZPQUfUlUzXEYy6mrKoa0z4uIEMK61BY8?purpose=inline)

[developer.android.com](https://developer.android.com/codelabs/android-performance-tuner-native?utm_source=chatgpt.com)

En la pestaña **SDK Platforms**, instala:

| Plataforma       | API | Prioridad          |
| ---------------- | --- | ------------------ |
| Android 8.0 Oreo | 26  | Alta               |
| Android 8.1 Oreo | 27  | Opcional           |
| Android 10       | 29  | Máxima             |
| Android 13       | 33  | Opcional           |
| Android 14       | 34  | Alta               |
| Android 15       | 35  | Opcional           |
| Android 16       | 36  | Alta               |
| Android 17       | 37  | Si está disponible |

No es necesario descargar todas las plataformas para empezar. Instalaría inicialmente Android 8, Android 10 y la versión estable más moderna disponible.

## **3.3. Instalar las herramientas del SDK**

En la pestaña **SDK Tools**, selecciona:

**Componentes del SDK**

0/6

Android SDK Build-Tools

Android SDK Platform-Tools

Android SDK Command-line Tools (latest)

Android Emulator

NDK (Side by side) — opcional

CMake — opcional

NDK y CMake los utilizaremos posteriormente si incorporamos código nativo C++ para analizarlo mediante Ghidra.

Android Studio permite administrar tanto las plataformas como las herramientas y las imágenes necesarias para los emuladores desde SDK Manager.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://developer.android.com\&sz=32)

Android Developers+1



# **4. Configurar ADB en Windows**

ADB, Android Debug Bridge, será una de las herramientas principales de nuestro laboratorio.

Permite instalar aplicaciones, consultar registros, obtener información del dispositivo y realizar pruebas de ejecución.

## **4.1. Localizar el SDK**

Normalmente estará en:

```
C:\Users\TU_USUARIO\AppData\Local\Android\Sdk
```

Desde PowerShell:

```
$SDK = "$env:LOCALAPPDATA\Android\Sdk"

Get-ChildItem $SDK
```

Deberías encontrar directorios similares a:

```
Sdk/
├── build-tools/
├── emulator/
├── platform-tools/
├── platforms/
├── system-images/
└── cmdline-tools/
```

## **4.2. Añadir ADB al PATH**

Para la sesión actual de PowerShell:

```
$SDK = "$env:LOCALAPPDATA\Android\Sdk"

$env:ANDROID_HOME = $SDK

$env:Path += ";$SDK\platform-tools"
$env:Path += ";$SDK\emulator"
$env:Path += ";$SDK\cmdline-tools\latest\bin"
```

Para mantenerlo permanentemente, puedes añadir esas tres rutas al `Path` de usuario desde las variables de entorno de Windows.

## **4.3. Comprobar las herramientas**

```
adb version
```

```
emulator -version
```

```
sdkmanager --list_installed
```

```
emulator -accel-check
```

La última orden debería indicar que el hipervisor está disponible y puede utilizarse.

Las versiones modernas de ADB mantienen compatibilidad con versiones anteriores de Android, por lo que no necesitas instalar un ADB diferente para cada emulador.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://developer.android.com\&sz=32)

Android Developers+1



# **5. Crear los emuladores Android**

## **5.1. Crear el primer dispositivo**

En Android Studio entra en:

```
Tools → Device Manager → Create Virtual Device
```

[Get Android 15  |  Android Developers](https://images.openai.com/static-rsc-4/Zw4ufiD_SNe0nz0zDgOtbL5KWvbKPAuJbSVmwkj--MFVH7icaLD56b5k44MDlzuuOS9VNQcFqs4wrFXT0Sst9NIDMjxt8l0JMm3FLmwZsOWCaZkurgx7w5dZqgWh1uYHjN_IEa-MfohyqdQPijG88AJ4fWRjrZn2jHF6Ze5RDmA?purpose=inline)

[Android Studio Emulator - Expo documentation](https://images.openai.com/static-rsc-4/5gxsMAQw3hli-GWu9ns57ANPobNWp5Dt8D4KHUxhP2JWSnLmhm_X4gzCBhamUhMIZ_YyYHBct3_A7HEMxZt4Tg-qF5xVCQR1Jr-DUG9m_egQ2NCLfyR4quLv8gdMrpJnPCvNd_Wa7HwS2FIz23RwMPAY84MwQ1d2YXUujG02vnU?purpose=inline)

[Run your first app on the Android Emulator  |  Android Developers](https://images.openai.com/static-rsc-4/2HiA6eYiWXGdXd8od0qRAyjAiJmCN8EE2eNZ8EO015lq_3vC7Blk0dfDWSj7oyHJoSb7U_JODJF6ez3LsRpN-MeS2ELkfDOJqIJu3ySqgScgardNo1qa3uFGM8TYwfCK05esJ3x_aYa9_TfE6H3ZwiQJAgZPEEzCPK_zpCMP08s?purpose=inline)

Selecciona un modelo de hardware compatible, por ejemplo Pixel 2, y una imagen de Android 10.

Preferiblemente utiliza una imagen AOSP si está disponible. No necesitamos Google Play ni introducir cuentas personales.

## **5.2. Configuración de los dispositivos**

**Thanatos_API26**

Android 8.0 · API 26

RAM: 2048 MB · Almacenamiento: 8 GB

CPU: 2-4 núcleos · x86_64 si está disponible

**Thanatos_API29**

Android 10 · API 29

RAM: 3072 MB · Almacenamiento: 8 GB

CPU: 2-4 núcleos · x86_64 si está disponible

Principal

**Thanatos_Modern**

Android moderno · API 36/37

RAM: 4096 MB · Almacenamiento: 12 GB

CPU: 2-4 núcleos · x86_64 si está disponible

La disponibilidad de imágenes depende del SDK y de la arquitectura de tu ordenador.

## **5.3. Comprobar los dispositivos creados**

En PowerShell:

```
emulator -list-avds
```

Resultado esperado:

```
Thanatos_API26
Thanatos_API29
Thanatos_Modern
```

## **5.4. Iniciar Android 10**

```
emulator -avd Thanatos_API29
```

En otra terminal:

```
adb devices -l
```

Resultado esperado:

```
List of devices attached
emulator-5554    device
```

El identificador puede variar.

## **5.5. Consultar información**

```
adb -s emulator-5554 shell getprop ro.build.version.release

adb -s emulator-5554 shell getprop ro.build.version.sdk

adb -s emulator-5554 shell getprop ro.product.cpu.abi

adb -s emulator-5554 shell getprop ro.build.version.security_patch

adb -s emulator-5554 shell getenforce
```

| Comando                           | Información obtenida |
| --------------------------------- | -------------------- |
| `ro.build.version.release`        | Versión Android      |
| `ro.build.version.sdk`            | Nivel API            |
| `ro.product.cpu.abi`              | Arquitectura         |
| `ro.build.version.security_patch` | Parche de seguridad  |
| `getenforce`                      | Estado de SELinux    |

SELinux debería permanecer en modo `Enforcing` para que nuestros resultados sean representativos de las protecciones del sistema.

# **6. Aislar correctamente el laboratorio**

Esta parte es fundamental para la asignatura de malware.

Un emulador Android no constituye por sí solo un entorno completamente aislado. Normalmente dispone de acceso a la red del anfitrión y puede tener salida a Internet.

## **6.1. Medidas de seguridad**

**Lista de comprobación de seguridad**

0/10

No introducir cuentas de Google personales

No conectar mi teléfono físico

No introducir contactos ni fotografías reales

Deshabilitar la cámara y micrófono físicos del emulador cuando sea posible

No utilizar carpetas personales compartidas

Mantener SELinux y las protecciones de Android activadas

Utilizar exclusivamente datos sintéticos

Desconectar Internet durante experimentos que no lo necesiten

Crear instantáneas antes de realizar pruebas

No ejecutar muestras reales en el entorno de desarrollo

Para nuestra APK educativa será suficiente un entorno controlado con datos ficticios. Si el profesor proporciona muestras reales de Anubis, habría que utilizar un laboratorio separado, sin conectividad exterior y con aislamiento adicional del anfitrión.

## **6.2. Crear una instantánea limpia**

Con el emulador encendido:

```
adb -s emulator-5554 emu avd snapshot save CLEAN_BASELINE
```

Consultar instantáneas:

```
adb -s emulator-5554 emu avd snapshot list
```

Restaurar:

```
adb -s emulator-5554 emu avd snapshot load CLEAN_BASELINE
```

También puedes administrarlas desde el menú de controles extendidos del emulador.

[Snapshots  |  Android Studio  |  Android Developers](https://images.openai.com/static-rsc-4/LzbLBzbMMPdAtgqJSHlgA635jZDNi0ZKvm2ogJRptZ6YNfJYukK40sfqwqWBDSRVvtV9vuv7C3Ao7zoI3fZ83cnWUwV3OoCB8lvihmRaOCkndL-mS8ATXO-NpZCuVwXsjtmAo4jAwnmwN42omybNrFMfntevLIPBKDrpovqKObY?purpose=inline)

[developer.android.com](https://developer.android.com/studio/run/emulator-snapshots?hl=pt-br\&utm_source=chatgpt.com)

El emulador admite la administración de instantáneas mediante su consola y opciones de inicio desde línea de comandos.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://developer.android.com\&sz=32)

Android Developers+1



## **6.3. Estados que guardaría**

| Instantánea         | Estado                      |
| ------------------- | --------------------------- |
| `CLEAN_BASELINE`    | Sistema limpio              |
| `TEST_DATA_READY`   | Datos sintéticos preparados |
| `BEFORE_EXPERIMENT` | Antes de ejecutar la prueba |
| `AFTER_EXPERIMENT`  | Después del experimento     |

No utilizaría únicamente Quick Boot como mecanismo de restauración, porque conserva el estado de las sesiones anteriores.

# **7. Crear la estructura del proyecto Thanatos_MWR**

Recomiendo guardar el proyecto Android en el sistema de archivos de Windows para trabajar directamente con Android Studio.

## **7.1. Crear carpetas desde PowerShell**

```
New-Item -ItemType Directory -Force C:\Labs\Thanatos_MWR

Set-Location C:\Labs\Thanatos_MWR

$folders = @(
    "android",
    "analysis/static",
    "analysis/dynamic",
    "analysis/network",
    "analysis/forensics",
    "detection",
    "fixtures",
    "evidence/android8",
    "evidence/android10",
    "evidence/android_modern",
    "reports",
    "tests",
    "tools",
    "samples"
)

foreach ($folder in $folders) {
    New-Item -ItemType Directory -Force $folder
}
```

## **7.2. Acceder desde WSL**

Desde Ubuntu:

```
cd /mnt/c/Labs/Thanatos_MWR

ls -la
```

Si tienes instalado `tree`:

```
tree -d
```

Deberías tener:

```
Thanatos_MWR/
├── android/
├── analysis/
│   ├── static/
│   ├── dynamic/
│   ├── network/
│   └── forensics/
├── detection/
├── evidence/
│   ├── android8/
│   ├── android10/
│   └── android_modern/
├── fixtures/
├── reports/
├── samples/
├── tests/
└── tools/
```

# **8. Preparar WSL Ubuntu para el análisis**

Entra en Ubuntu:

```
wsl -d Ubuntu
```

## **8.1. Instalar herramientas generales**

```
sudo apt update

sudo apt install -y \
    git \
    curl \
    wget \
    unzip \
    zip \
    tree \
    jq \
    file \
    binutils \
    xxd \
    sqlite3 \
    yara \
    python3 \
    python3-pip \
    python3-venv \
    openjdk-21-jdk \
    zstd
```

Si tu distribución no dispone de OpenJDK 21, puedes instalar una versión compatible desde otra fuente oficial.

## **8.2. Crear un entorno virtual Python**

Para evitar problemas de permisos y rendimiento entre Windows y WSL, guardaría el entorno virtual dentro del sistema de archivos Linux.

```
mkdir -p ~/venvs

python3 -m venv ~/venvs/thanatos

source ~/venvs/thanatos/bin/activate
```

Actualizar:

```
python -m pip install --upgrade pip setuptools wheel
```

Instalar bibliotecas de análisis:

```
pip install \
    numpy \
    pandas \
    matplotlib \
    scipy \
    yara-python \
    androguard \
    pytest \
    rich \
    scapy
```

Guardar dependencias:

```
cd /mnt/c/Labs/Thanatos_MWR

pip freeze > requirements.txt
```

## **8.3. Función de cada biblioteca**

| Biblioteca  | Utilidad                    |
| ----------- | --------------------------- |
| NumPy       | Cálculo numérico            |
| Pandas      | Resultados experimentales   |
| Matplotlib  | Gráficas                    |
| SciPy       | Estadística                 |
| yara-python | Detección automatizada      |
| Androguard  | Análisis de APK y DEX       |
| Pytest      | Pruebas automáticas         |
| Rich        | Informes en terminal        |
| Scapy       | Análisis de capturas de red |

Cada vez que abras WSL:

```
source ~/venvs/thanatos/bin/activate

cd /mnt/c/Labs/Thanatos_MWR
```

# **9. Instalar herramientas de análisis de Android**

## **9.1. JADX**

[Jadx 2026: Free Android APK Decompiler (49k Stars)](https://images.openai.com/static-rsc-4/Z8jxp5Cx0ckgnfSjImUd2lDxW5GnIYjvtqLZOsaQ39-XTQJ02Jj5Wge5DxIGeX5k8Ah-Z2EYAgZIYfGYJRNL5iHL_1AUJ6NY-SuZ9K-Ae2q20Qt3hv5A5gS-FA0QBfZQ1dgVIK54rKkjCP5dCFafZY5LtIrc7Q5eUdNprOW9NTM?purpose=inline)

**JADX**

Permite reconstruir código Java a partir de archivos DEX y examinar clases, recursos y referencias.

[Descargar JADX](https://github.com/skylot/jadx/releases?utm_source=chatgpt.com)

Descarga el archivo ZIP oficial de la versión estable y descomprímelo, por ejemplo, en:

```
C:\Tools\jadx\
```

Ejecuta:

```
C:\Tools\jadx\bin\jadx-gui.bat
```

Para analizar una APK:

```
C:\Tools\jadx\bin\jadx.bat `
    -d analysis\static\jadx `
    samples\Thanatos_MWR.apk
```

También puedes instalar y ejecutar la distribución de JADX para Linux dentro de WSL.

## **9.2. Apktool**

**Apktool**

Permite extraer el manifiesto, recursos y código Smali de una aplicación Android.

[Documentación e instalación](https://apktool.org/docs/install/?utm_source=chatgpt.com)

En Ubuntu:

```
sudo apt install apktool
```

Comprobar:

```
apktool --version
```

La versión del repositorio de Ubuntu puede ser antigua. Si presenta problemas analizando una APK moderna, utiliza la distribución oficial.

Ejemplo de análisis posterior:

```
apktool d samples/Thanatos_MWR.apk \
    -o analysis/static/apktool
```

## **9.3. Ghidra**

[Memasang Ghidra di Linux | Flathub](https://images.openai.com/static-rsc-4/ZzSxF89HmkxUu1FpYyXhn9iScObnGXqOD2OUjYvNlgkHkNOfuQFAVsrRkjh0b3mmZVpenktqgJADZT8pgR95uCAVNaLhK68TU0VAY2guCWypB4KQp1goEe7GW5CwJL_hooIF1-SUkdqeit5IdKKJaAfW96rynr-gJa8pT5sYvfA?purpose=inline)

**Ghidra**

Lo utilizaremos especialmente para analizar las bibliotecas nativas ELF que incorporemos a nuestra APK.

[Descargar Ghidra](https://github.com/NationalSecurityAgency/ghidra/releases?utm_source=chatgpt.com)

Si todavía conservas tu instalación de las prácticas anteriores, puedes reutilizarla.

## **9.4. Wireshark**

[Wireshark course | LABS](https://images.openai.com/static-rsc-4/Ycopn6anE2EaUP7eEcjg5Me6gKFF0KI41oSNbmEASNsglSKx8j17tKW6-s9xEnHtti8wv9N77lVp5kNhndGdJnsEx92E0HWlVhbSVTTIJiCv0mKG-QL_n7hxdK6Bk_j8G7VMGAMSVjfu085BebDj2NsWD2GvtC8Z0ax8mxZc5r4?purpose=inline)

**Wireshark**

Análisis de tráfico, paquetes TCP, UDP, DNS, HTTP y TLS.

[Descargar Wireshark](https://www.wireshark.org/download.html?utm_source=chatgpt.com)

Instálalo en Windows para visualizar cómodamente las capturas PCAP que genere el laboratorio.

# **10. Instalar MobSF mediante Docker**

MobSF es Mobile Security Framework. Permite automatizar una parte importante del análisis estático de aplicaciones Android.

[Cómo instalar y utilizar MobSF - Datávoros](https://images.openai.com/static-rsc-4/FvVcK6xHCCmCLRbPqCM2WvEtjRV6_w6hWKdhxNbDcxIBMIyqTxmSsQ4PfhqwiqOBJBUoutQ5PccMWO9KaRzC73JVUUzjp_sY7HidQ8c5bQy8--EHkpitYmFIGce1bOgiGpRJ1RjP0oJjegYaCLnTCKLJ1yeKcjS6K-TfWpADAC8?purpose=inline)

[docs.datavoros.org](https://docs.datavoros.org/tutoriales/05-instalacion-y-uso-de-mobfs/?utm_source=chatgpt.com)

## **10.1. Comprobar Docker**

Como ya has utilizado Docker en otras prácticas, primero comprueba si funciona:

```
docker --version

docker compose version

docker info
```

Si no lo tienes disponible, puedes instalar [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/?utm_source=chatgpt.com) y activar la integración con Ubuntu WSL.

## **10.2. Descargar MobSF**

```
docker pull opensecurity/mobile-security-framework-mobsf:latest
```

## **10.3. Ejecutarlo localmente**

```
docker run --rm -it \
    --name thanatos-mobsf \
    -p 127.0.0.1:8000:8000 \
    opensecurity/mobile-security-framework-mobsf:latest
```

Abre:

[http://localhost:8000](http://localhost:8000?utm_source=chatgpt.com)

Las credenciales iniciales habituales de MobSF son `mobsf` / `mobsf`, si la versión instalada conserva esa configuración.

Utilizaremos inicialmente MobSF únicamente para análisis estático. Su analizador dinámico tiene requisitos adicionales de compatibilidad con imágenes Android.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://github.com\&sz=32)

GitHub+1



## **10.4. Crear un Docker Compose**

En el directorio principal crea `compose.yaml`:

```
services:
  mobsf:
    image: opensecurity/mobile-security-framework-mobsf:latest
    container_name: thanatos-mobsf

    ports:
      - "127.0.0.1:8000:8000"

    volumes:
      - mobsf_data:/home/mobsf/.MobSF

volumes:
  mobsf_data:
```

Iniciar:

```
docker compose up -d
```

Consultar registros:

```
docker compose logs -f mobsf
```

Detener:

```
docker compose down
```

Para la entrega definitiva conviene fijar una versión concreta de la imagen y registrar su identificador para garantizar la reproducibilidad.

# **11. Crear la primera APK Thanatos_MWR**

Ahora comprobaremos que todo el entorno de desarrollo funciona.

## **11.1. Crear el proyecto**

En Android Studio:

```
File
 └── New
      └── New Project
           └── Empty Views Activity
```

[Setup Project | alphaTab](https://images.openai.com/static-rsc-4/i5ymw0EbleLmBFmGGgREbDkrHlYA1GUIZm7ic1JTXzAJal1fjqKywAHyQ5PzCYoxHrY8aSDr55mAbGRz3XRDkmPw1aBnN9Wsoz-34gtq9ujhjOewvhZLRgkWOgjmrR3u5bQVSPSDgZwwselLsuoypJ9G6HpekORfkm6a86_AB5I?purpose=inline)

[alphatab.net](https://alphatab.net/docs/tutorial-android/setup/?utm_source=chatgpt.com)

Introduce:

| Campo                        | Valor                          |
| ---------------------------- | ------------------------------ |
| Name                         | `Thanatos_MWR`                 |
| Package name                 | `com.lab.thanatos.mwr`         |
| Save location                | `C:\Labs\Thanatos_MWR\android` |
| Language                     | Kotlin                         |
| Minimum SDK                  | API 26                         |
| Build configuration language | Kotlin DSL                     |

## **11.2. Configurar Gradle**

Abre:

```
android/app/build.gradle.kts
```

Comprueba la configuración:

```
android {
    namespace = "com.lab.thanatos.mwr"

    compileSdk = 36

    defaultConfig {
        applicationId = "com.lab.thanatos.mwr"

        minSdk = 26
        targetSdk = 36

        versionCode = 1
        versionName = "1.0.0"
    }
}
```

Si tienes instalado y disponible el SDK 37, podrás utilizarlo como SDK objetivo.

No elimines el resto de configuraciones y dependencias generadas por Android Studio.

## **11.3. Crear una aplicación de diagnóstico**

Modifica `MainActivity.kt`:

```
package com.lab.thanatos.mwr

import android.app.Activity
import android.os.Build
import android.os.Bundle
import android.util.Log
import android.widget.TextView

class MainActivity : Activity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        val report = """
            THANATOS_MWR

            Security Research Laboratory
            ----------------------------

            Android: ${Build.VERSION.RELEASE}

            API: ${Build.VERSION.SDK_INT}

            Architecture:
            ${Build.SUPPORTED_ABIS.joinToString()}

            Security Patch:
            ${Build.VERSION.SECURITY_PATCH}

            Status: Laboratory ready
        """.trimIndent()

        val view = TextView(this).apply {
            text = report
            textSize = 18f
            setPadding(32, 64, 32, 32)
        }

        setContentView(view)

        Log.i("ThanatosMWR", report)
    }
}
```

Esta APK de diagnóstico no necesita permisos especiales.

El resultado debería ser aproximadamente este:

Maqueta ilustrativa del resultado; el código inicial mostrará una interfaz de texto sencilla.

## **11.4. Compilar**

En PowerShell:

```
cd C:\Labs\Thanatos_MWR\android

.\gradlew.bat assembleDebug
```

Resultado esperado:

```
BUILD SUCCESSFUL
```

La APK estará en:

```
app\build\outputs\apk\debug\app-debug.apk
```

Copiarla al directorio de muestras:

```
Copy-Item `
    app\build\outputs\apk\debug\app-debug.apk `
    ..\samples\Thanatos_MWR.apk
```

## **11.5. Instalar en el emulador**

```
adb -s emulator-5554 install `
    ..\samples\Thanatos_MWR.apk
```

Iniciar la actividad:

```
adb -s emulator-5554 shell am start `
    -n com.lab.thanatos.mwr/.MainActivity
```

Consultar registros:

```
adb -s emulator-5554 logcat -s ThanatosMWR
```

# **12. Preparar el entorno de análisis de red**

Podemos utilizar una funcionalidad del propio emulador para generar archivos PCAP, sin instalar herramientas adicionales dentro del dispositivo.

Cierra primero el emulador que vayas a utilizar.

Desde PowerShell:

```
emulator -avd Thanatos_API29 `
    -tcpdump C:\Labs\Thanatos_MWR\analysis\network\android10.pcap
```

Realiza posteriormente las pruebas autorizadas de la aplicación educativa.

Android Emulator admite la opción `-tcpdump` para guardar tráfico de su red virtual.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://developer.android.com\&sz=32)

Android Developers+1



Abre la captura con Wireshark.

Filtros básicos:

| Filtro             | Finalidad               |
| ------------------ | ----------------------- |
| `dns`              | Consultas DNS           |
| `http`             | Tráfico HTTP            |
| `tls`              | Comunicaciones TLS      |
| `tcp`              | Tráfico TCP             |
| `udp`              | Tráfico UDP             |
| `tcp.port == 8000` | Tráfico del puerto 8000 |
| `icmp`             | Mensajes ICMP           |

Recuerda que parte del tráfico observado puede pertenecer al propio sistema Android y no a nuestra APK. Capturaremos también un periodo de actividad sin nuestra aplicación para establecer una línea base.

# **13. Preparar REMnux**

Si conservas la máquina virtual de REMnux de las prácticas anteriores, puedes reutilizarla.

En caso contrario:

[Instalación oficial de REMnux](https://docs.remnux.org/install-distro/get-virtual-appliance?utm_source=chatgpt.com).

Configuración orientativa:

| Parámetro               | Valor                             |
| ----------------------- | --------------------------------- |
| CPU                     | 4 núcleos                         |
| RAM                     | 4-8 GB                            |
| Disco                   | 40-60 GB                          |
| Red durante el análisis | Aislada                           |
| Carpetas compartidas    | Desactivadas para muestras reales |
| Portapapeles compartido | Desactivado para muestras reales  |

Para nuestra APK educativa puedes transferir las muestras mediante un mecanismo controlado y comprobar sus hashes.

Comandos de análisis que utilizaremos:

```
file Thanatos_MWR.apk

sha256sum Thanatos_MWR.apk

md5sum Thanatos_MWR.apk

unzip -l Thanatos_MWR.apk

xxd -l 32 Thanatos_MWR.apk
```

Cuando incorporemos una biblioteca nativa:

```
readelf -h libentropy.so

readelf -S libentropy.so

readelf -l libentropy.so

readelf -d libentropy.so

readelf -s libentropy.so
```

# **14. Comprobar el funcionamiento del laboratorio**

Esta será nuestra primera prueba completa antes de desarrollar los experimentos inspirados en Anubis.

## **14.1. Guardar evidencias con ADB**

Desde PowerShell:

```
cd C:\Labs\Thanatos_MWR

adb -s emulator-5554 shell getprop `
    > evidence/android10/device_properties.txt

adb -s emulator-5554 shell dumpsys package com.lab.thanatos.mwr `
    > evidence/android10/package_info.txt

adb -s emulator-5554 shell appops get com.lab.thanatos.mwr `
    > evidence/android10/appops.txt

adb -s emulator-5554 logcat -d -s ThanatosMWR `
    > evidence/android10/logcat.txt
```

## **14.2. Calcular hashes desde WSL**

```
cd /mnt/c/Labs/Thanatos_MWR

sha256sum samples/Thanatos_MWR.apk \
    | tee evidence/sha256.txt
```

```
file samples/Thanatos_MWR.apk \
    | tee evidence/file_type.txt
```

```
unzip -l samples/Thanatos_MWR.apk \
    > evidence/apk_structure.txt
```

## **14.3. Extraer el contenido**

```
mkdir -p analysis/static/extracted

unzip -o samples/Thanatos_MWR.apk \
    -d analysis/static/extracted
```

Examinar:

```
tree analysis/static/extracted
```

Buscar archivos DEX:

```
find analysis/static/extracted -name "*.dex"
```

Extraer cadenas:

```
strings -a analysis/static/extracted/classes.dex \
    > analysis/static/strings.txt
```

Buscar nuestra identificación:

```
grep -in "thanatos" analysis/static/strings.txt
```

# **15. Matriz de pruebas iniciales**

**Validación del laboratorio**

0/36

| Prueba                             | Android 8 | Android 10 | Moderno |
| ---------------------------------- | --------- | ---------- | ------- |
| El emulador inicia correctamente   |           |            |         |
| ADB reconoce el emulador           |           |            |         |
| SELinux está en Enforcing          |           |            |         |
| La APK se instala correctamente    |           |            |         |
| La aplicación inicia               |           |            |         |
| Logcat registra información        |           |            |         |
| Se obtiene información del paquete |           |            |         |
| Se genera el SHA-256               |           |            |         |
| Se puede extraer la APK            |           |            |         |
| JADX puede descompilarla           |           |            |         |
| MobSF puede analizarla             |           |            |         |
| Se puede restaurar la instantánea  |           |            |         |

&#x20;Copiar resultados

# **16. Problemas frecuentes**

| Error                                | Posible solución                       |
| ------------------------------------ | -------------------------------------- |
| `adb is not recognized`              | Añadir platform-tools al PATH          |
| `no devices/emulators found`         | Iniciar el emulador                    |
| `more than one device/emulator`      | Utilizar `adb -s ID`                   |
| `device offline`                     | Reiniciar ADB y comprobar el arranque  |
| `INSTALL_FAILED_OLDER_SDK`           | Comprobar `minSdk`                     |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | Revisar las firmas de las APK          |
| Gradle build failed                  | Comprobar SDK, Java y dependencias     |
| Emulador extremadamente lento        | Comprobar WHPX y virtualización        |
| MobSF no abre                        | Consultar `docker logs thanatos-mobsf` |
| Puerto 8000 ocupado                  | Seleccionar otro puerto del anfitrión  |
| WSL no reconoce ADB                  | Utilizar el ADB de Windows             |
| APK no compatible                    | Revisar SDK y arquitecturas nativas    |

Para reiniciar ADB:

```
adb kill-server
adb start-server
adb devices -l
```

Desde WSL también puedes ejecutar el ADB de Windows:

```
ADB="/mnt/c/Users/$(cmd.exe /c echo %USERNAME% 2>/dev/null | tr -d '\r')/AppData/Local/Android/Sdk/platform-tools/adb.exe"

"$ADB" devices -l
```

Adapta la ruta si tu SDK está en otra ubicación.

# **17. Orden recomendado para realizar todo**

**Progreso de preparación**

# **0%**

Fase 1 — Infraestructura

Comprobar virtualización

Instalar Android Studio

Configurar SDK y ADB

Crear emulador Android 10

Fase 2 — Seguridad

Preparar aislamiento

Crear instantánea limpia

Crear directorios del proyecto

Fase 3 — Análisis

Preparar Python en WSL

Instalar JADX y Apktool

Instalar MobSF

Preparar Wireshark y REMnux

Fase 4 — Validación

Crear APK básica

Compilar e instalar

Guardar evidencias

Repetir en Android 8 y moderno

# **18. Qué debes hacer primero**

Para no complicarnos instalando todas las herramientas simultáneamente, empezaría únicamente por estos componentes:

1. Android Studio.
2. Android SDK API 29.
3. Android Emulator.
4. ADB.
5. Emulador `Thanatos_API29`.
6. Proyecto Kotlin `Thanatos_MWR`.

Cuando los tengas preparados, los primeros comandos que debes ejecutar son:

```
adb version
emulator -accel-check
emulator -list-avds
adb devices -l
adb shell getprop ro.build.version.sdk
```

Con sus resultados podremos comprobar que el entorno está correctamente configurado antes de comenzar a desarrollar los módulos experimentales de Thanatos_MWR.

**Limitaciones de esta guía:** he supuesto que utilizas Windows con WSL2 y un procesador compatible con virtualización. Las rutas pueden variar en tu instalación y todavía no hemos comprobado los comandos en tu equipo. El entorno está diseñado para desarrollar y analizar nuestra APK educativa no destructiva, no para ejecutar muestras reales de Anubis sin aislamiento adicional.