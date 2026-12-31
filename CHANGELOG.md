# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.
El formato sigue [Keep a Changelog](https://keepachangelog.com/es/1.1.0/)
y el versionado sigue [Semantic Versioning](https://semver.org/lang/es/).

---

## [Sin publicar]

## [2.0.2] - 2026-12-30

### ✨ Añadido
- 🍪 Soporte de **cookies** para escaneos autenticados (`--cookies`).
- 🌐 Soporte de **proxy** para Burp Suite, ZAP y similares (`--proxy`).
- 🔁 Función `build_session()`: sesión `requests.Session` reutilizable
  con **keep-alive** y reutilización de conexión TCP (escaneos más rápidos).
- 📊 El banner inicial ahora muestra `COOKIES` y `PROXY`.

### 🔧 Cambiado
- Todas las funciones de red (`check_shell`, `scan_directory`,
  `get_soft404_signature`) ahora reciben una `session` compartida en lugar
  de crear peticiones sueltas.

---

## [2.0.1] - 2026-12-30

### 🐛 Corregido
- **Normalización de URL**: se aplica una sola vez al arrancar, evitando
  rutas mal formadas durante el escaneo.
- **Caché de soft-404**: ahora es por host, evitando falsos negativos en
  escaneos multi-directorio.
- **Creación de directorios de salida**: `save_output()` crea el directorio
  destino si no existe (`os.makedirs`).
- **Cálculo de estadísticas**: `found_from_list` y `not_found` ahora se
  calculan correctamente.

---

## [2.0.0] - 2026-12-30

### ✨ Añadido
- 🧵 Motor de escaneo con **threading concurrente** configurable (`-t`).
- ⏱️ **Timeouts** ajustables por petición mediante `-T` / `--timeout`.
- 🕵️ **Detección de soft-404** para eliminar falsos positivos.
- 📂 **Descubrimiento de directorios** integrado con `--dirb`,
  `--dirb-wordlist` y `--dirb-args`.
- 📁 Escaneo de una **lista de directorios** propia con `-d` / `--directories`.
- 🚫 Opción `--no-verify` para omitir la verificación soft-404.
- ✅ **Validación de entradas**: URL, wordlist y parámetros.
- 📄 **Salida multi-formato**: `txt`, `json` y `csv` (`-o` / `-f`).
- 🎨 Salida coloreada en terminal con modo `-v` / `--verbose`.
- 📊 Contador de progreso (`tqdm`) y resumen final del escaneo.
- 🧩 Unificación de `dirb_script.py` + `webshell_scanner.py` en una sola
  herramienta.

### 🔧 Cambiado
- Reescritura completa del motor de escaneo para mayor rendimiento.
- Manejo de errores de red más robusto mediante `try/except` y timeouts.
- Estructura del proyecto reorganizada para distribución profesional.

### 🐛 Corregido
- Falsos positivos por páginas "not found" personalizadas.
- Bloqueos en escaneos largos por falta de timeouts.
- Crashes al cargar wordlists inexistentes o vacías.

### 🔒 Seguridad
- Validación de la URL objetivo antes de iniciar peticiones.
- Sanitización de rutas de salida para evitar sobreescrituras accidentales.

---

## [1.0.0] - 2026-12-15

### ✨ Añadido
- Versión inicial de **Webshell Scanner**.
- Escaneo secuencial de webshells contra una URL objetivo.
- Wordlist por defecto (`shelllist.txt`).
- Salida básica en terminal.

---

## Tipos de cambios

- `Añadido` — nuevas funcionalidades.
- `Cambiado` — cambios en funcionalidades existentes.
- `Obsoleto` — funcionalidades que se eliminarán pronto.
- `Eliminado` — funcionalidades eliminadas.
- `Corregido` — corrección de bugs.
- `Seguridad` — vulnerabilidades y temas de seguridad.

---

[Sin publicar]: https://github.com/dzh0ni/Webshell_Scanner/compare/v2.0.2...HEAD
[2.0.2]: https://github.com/dzh0ni/Webshell_Scanner/releases/tag/v2.0.2
[2.0.1]: https://github.com/dzh0ni/Webshell_Scanner/releases/tag/v2.0.1
[2.0.0]: https://github.com/dzh0ni/Webshell_Scanner/releases/tag/v2.0.0
[1.0.0]: https://github.com/dzh0ni/Webshell_Scanner/releases/tag/v1.0.0