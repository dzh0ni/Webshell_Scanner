# 📝 Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es/1.1.0/)
y este proyecto sigue [Versionado Semántico](https://semver.org/lang/es/).

---

## [2.0.2] — 2026-12-18

### ➕ Añadido
- Soporte de **cookies** para escaneos autenticados (`--cookies`).
- Soporte de **proxy** para Burp/ZAP o pivoting (`--proxy`).
- **Sesión HTTP reutilizable** (keep-alive) para acelerar los escaneos.
- Exportación de resultados en `json` y `csv` (además de `txt`).
- Estadísticas de escaneo en la salida JSON (`stats`).

### 🐛 Corregido
- Fix en `normalize_url`: ahora añade `http://` si falta y colapsa barras duplicadas.
- Fix en la **caché de soft-404** para reducir falsos positivos.
- Fix en la **creación de directorios de salida** cuando la ruta no existe.
- Corrección de contadores y stats al finalizar el escaneo.

### 🔄 Cambiado
- Optimización del manejo de timeouts y número de hilos.

---

## [2.0.1] — 2026-11-07

### 🐛 Corregido
- Corrección de bugs varios detectados tras el lanzamiento de la v2.0.
- Ajustes menores en la detección por código de estado y longitud.

---

## [2.0.0] — 2026-10-22

### 🔀 Cambiado
- **Unificación** de `dirb_script.py` + `webshell_scanner.py` en una sola herramienta.
- Nuevo flujo de trabajo: descubrimiento de directorios + escaneo de webshells en un solo comando.
- Reestructuración del CLI con flags más claros (`-u`, `-s`, `-d`, `-o`, `-f`).

### ➕ Añadido
- Descubrimiento de directorios integrado con **Dirb** (`--dirb`).
- Wordlist y argumentos personalizables para Dirb (`--dirb-wordlist`, `--dirb-args`).
- Soporte para listas de directorios externas (`-d`), pensado para el pipeline con `kdirb.py`.
- Modo **verbose** (`-v`) y control de **timeout** (`-T`) e **hilos** (`-t`).

### ❌ Eliminado
- Scripts separados (`dirb_script.py` y `webshell_scanner.py` originales).

---

## [1.0.0] — 2026-08-14

### ➕ Añadido
- **Lanzamiento inicial** de `webshell_scanner.py`.
- Escaneo básico de rutas comunes contra una URL objetivo.
- Detección de webshells por **código de estado HTTP** y **longitud de respuesta**.
- Soporte para **lista de shells personalizada** (`-s / --shell`).
- Wordlist por defecto: `shelllist.txt`.
- Salida de resultados por consola.
- Soporte de **HTTP y HTTPS**.
- Dependencias mínimas: `requests` + `colorama` + `tqdm`.

---

## 🏷️ Convenciones de versiones

| Tipo de cambio | Incremento | Ejemplo |
|----------------|------------|---------|
| Cambios incompatibles (breaking) | **MAJOR** | 2.0.0 → 3.0.0 |
| Nuevas funcionalidades compatibles | **MINOR** | 1.0.0 → 1.1.0 |
| Correcciones de bugs | **PATCH** | 2.0.1 → 2.0.2 |

---

## 🔗 Enlaces

- [Repositorio](https://github.com/dzh0ni/Webshell_Scanner)
- [README](https://github.com/dzh0ni/Webshell_Scanner/README.md)
- [Licencia](https://github.com/dzh0ni/Webshell_Scanner/LICENSE)