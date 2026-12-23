# Matriz de trazabilidad — ejercicio 1
Fuente: enunciado, pp. 4 y 6–7. No hay rúbrica de puntuación desglosada; no se asigna nota inventada.

| Apartado | Evidencia verificable | Estado / límite |
|---|---|---|
| 2.1 Alcance | README, aviso de la aplicación | Implementado: laboratorio de datos sintéticos |
| 2.2 Planificación | fechas del diario experimental | Completar con fechas reales |
| 3.1 Metodología | protocolo de pruebas, matriz, logs | Propuesto; ejecutar en emulador |
| 3.2 Software/hardware | versión API, parche, arquitectura, Python/Java | Pendiente medir el entorno del alumno |
| 4.1 Vulnerabilidad | modelo de amenaza y comparación documental | No hay CVE explotada |
| 4.2 Funcionalidades | tests, APK, informe de sesión | Módulos de laboratorio; no spyware operativo |
| 4.3 Envío a servidor | GET /health, GET /api/summary, captura HTTP local | Parcial: no hay envío desde la APK |
| Cifrado (principios p.4) | crypto_lab.json, tests | Real, offline en escritorio |
| Polimorfismo/ofuscación (principios p.4) | equivalence.py, disassembly | Equivalencia fija inocua, no mutación ni evasión |
| 5 Conclusiones | memoria y limitaciones | completar tras medir |
| Entrega código, ejecutable, vídeo | Git, APK propia, guion | falta APK y vídeo del alumno |

## Protocolo reproducible
1. Registrar fecha, imagen Android, API, parche, targetSdk y versión de APK. Mantener el emulador aislado y sin cuentas personales.
2. Obtener SHA-256 del APK propio con apk_inventory.py. Comparar únicamente compilaciones realmente disponibles.
3. Ejecutar tres sesiones en primer plano, anotar métricas y exportar manualmente informes agregados. No mezclar mediciones de escritorio y Android.
4. Ejecutar 50 iteraciones del experimento criptográfico; verificar errores por manipulación, clave y AAD incorrectos. Registrar mediana y repetir si se comparan máquinas.
5. Consultar el portal local, guardar respuesta de /health y /api/summary. Capturar únicamente tráfico generado por estas consultas de laboratorio.
6. Ejecutar tests y equivalencia; registrar resultados y limitaciones. No presentar el experimento como malware real.
7. Grabar vídeo con la fuente de cada resultado visible; pedir al docente validación del enfoque para 4.1 y 4.3.

## Amenazas y controles (análisis conceptual)
| Riesgo | Control | Evidencia esperada |
|---|---|---|
| Permisos excesivos | mínimos privilegios | manifiesto de APK propia, aviso |
| Exposición de datos | aislamiento de aplicaciones | modelo de privacidad simulado |
| Manipulación | cifrado autenticado | test de modificación fallido al descifrar |
| Canal no cifrado | TLS en sistemas de producción | tráfico HTTP local observado; TLS no implementado |
| Ejecución no consentida | inicio visible y cancelación al pausar | prueba de sesión |
| Desactualización | inventario y política de parcheo | versión/API/parche; no prueba de explotación |

## Actualización v1.7: TLS
El experimento separado experiments/tls_demo.py compara respuestas GET de contenido público fijo por HTTP y HTTPS en loopback de escritorio, valida el certificado de prueba y comprueba el rechazo sin confianza explícita. Los listeners son temporales y no reciben archivos ni datos de Android. No modifica el estado de 4.3: el envío desde APK continúa sin implementar. Los tiempos de una petición son observaciones, no un benchmark de rendimiento general.
