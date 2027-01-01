![logo](https://raw.githubusercontent.com/dzh0ni/Webshell_Scanner/refs/heads/main/Imagenes/webshell_scanner.jpg)

# 🕷️ Webshell Scanner (Unified)

![Python](https://img.shields.io/badge/Python-3.8%2B-blue?logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Linux%20%7C%20macOS%20%7C%20Windows-lightgrey)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-success)

> **Unified Webshell Scanner** — herramienta de pentesting que **unifica `dirb` + `kdirb` + escaneo de webshells** en un solo flujo. Descubre directorios, escanea shells y exporta resultados en `txt`, `json` o `csv`.

**Original by [dZh0ni](https://github.com/dzh0ni) · Unified by dZh0ni · v2.0.2**

---

## 📑 Tabla de contenidos

- [¿Qué es?](#-qué-es)
- [Características](#-características)
- [Arquitectura](#-arquitectura)
- [Instalación](#-instalación)
- [Uso rápido](#-uso-rápido)
- [Ejemplos (ColdBox / HTB)](#-ejemplos-coldbox--htb)
- [Opciones completas](#-opciones-completas)
- [Pipeline kdirb → scanner](#-pipeline-kdirb--scanner)
- [Formatos de salida](#-formatos-de-salida)
- [Solución de problemas](#-solución-de-problemas)
- [Changelog](#-changelog)
- [Descargo de responsabilidad](#-descargo-de-responsabilidad)

---

## 🎯 ¿Qué es?

**Webshell Scanner (Unified)** nace de la fusión de dos herramientas:

| Herramienta | Rol |
|-------------|-----|
| **`kdirb.py`** | Descubrimiento de directorios y archivos (fuzzing recursivo, salida JSON) |
| **`webshell_scanner.py`** | Escaneo de webshells en directorios descubiertos |

Antes eran **dos scripts separados**. Ahora forman un **flujo unificado**:

```
        ┌─────────────┐      ┌──────────────────────┐
        │   kdirb.py  │ ───▶ │ kdirb_directories.txt│
        └─────────────┘      └──────────┬───────────┘
                                        │
                                        ▼
                          ┌──────────────────────────┐
                          │  webshell_scanner.py     │
                          │  (-d kdirb_directories)  │
                          └──────────┬───────────────┘
                                     │
                                     ▼
                          ┌──────────────────────────┐
                          │  results.json / .csv/.txt│
                          └──────────────────────────┘
```

---

## ✨ Características

- 🔍 **Descubrimiento de directorios** con `dirb` integrado o wordlist personalizada
- 🐍 **Escaneo de webshells** con multithreading real (`ThreadPoolExecutor`)
- 🧠 **Detección de soft-404** (falsos positivos por respuestas 200 genéricas)
- 🍪 **Soporte de cookies y proxy** (Burp Suite, ZAP)
- 🔁 **Sesión HTTP reutilizable** (keep-alive → más rápido)
- 📤 **Exportación** en `txt`, `json` y `csv`
- 🎨 **Salida coloreada** con `colorama` + barra de progreso con `tqdm`
- 🖥️ **Multiplataforma** (Linux, macOS, Windows)

---

## 🧩 Arquitectura

```
webshell-scanner/
├── kdirb.py                  # Descubrimiento de directorios/archivos
├── webshell_scanner.py       # Escaneo de webshells (unificado)
├── kdirb_directories.txt     # Salida de kdirb → entrada del scanner
├── shell.txt                 # Lista de nombres de shells a buscar
├── LICENSE                   # Licencia del proyecto
├── README.md
└── requirements.txt
```

**Dependencias:**

```txt
requests
colorama
tqdm
```

---

## ⚙️ Instalación

```bash
# 1. Clonar el repo
git clone https://github.com/dzh0ni/Webshell_Scanner.git
cd Webshell_Scanner

# 2. Instalar dependencias Python
pip install -r requirements.txt
# o manualmente:
pip install requests colorama tqdm

# 3. Instalar dirb (opcional, para --dirb)
sudo apt install -y dirb        # Debian/Ubuntu
# brew install dirb             # macOS (via homebrew)
```

---

## 🚀 Uso rápido

```bash
# Escaneo básico
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt

# Con directorios de kdirb
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt

# Con dirb integrado
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt --dirb
```

---

## 🎯 Ejemplos (ColdBox / HTB)

Todos los ejemplos usan el target de práctica **`http://192.168.101.129/`**.

```bash
# 1) Escaneo básico
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt

# 2) Con directorios de kdirb
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt

# 3) Con dirb integrado
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt --dirb

# 4) Salida JSON + verbose
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt -o results.json -f json -v

# 5) Con proxy (Burp) + cookies
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt --proxy http://127.0.0.1:8080 --cookies "session=abc123"

# 6) Pipeline kdirb → scanner (una línea)
python3 kdirb.py -u http://192.168.101.129/ -R -d 2 -j && python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt -o results.json -f json
```

---

## 📋 Opciones completas

| Flag | Largo | Descripción | Default |
|------|-------|-------------|---------|
| `-u` | `--url` | URL objetivo **(requerido)** | — |
| `-s` | `--shell` | Archivo con lista de shells **(requerido)** | — |
| `-d` | `--directories` | Archivo de directorios (ej. `kdirb_directories.txt`) | — |
|      | `--dirb` | Ejecutar Dirb primero para descubrir directorios | `false` |
|      | `--dirb-wordlist` | Wordlist personalizada para Dirb | — |
|      | `--dirb-args` | Args extra para dirb (ej. `'-S -r'`) | — |
| `-t` | `--threads` | Nº de hilos concurrentes | `10` |
| `-T` | `--timeout` | Timeout de petición (segundos) | `5` |
| `-o` | `--output` | Archivo de salida | — |
| `-f` | `--format` | Formato de salida: `txt`, `json`, `csv` | `txt` |
|      | `--no-verify` | Omitir verificación soft-404 | `false` |
|      | `--cookies` | Header de cookies (ej. `'session=abc; auth=1'`) | — |
|      | `--proxy` | Proxy URL (ej. `http://127.0.0.1:8080`) | — |
| `-v` | `--verbose` | Salida detallada | `false` |

---

## 🔗 Pipeline kdirb → scanner

El flujo recomendado en un pentest:

```bash
# Paso 1: descubrir directorios con kdirb (recursivo, 2 niveles, salida JSON)
python3 kdirb.py -u http://192.168.101.129/ -R -d 2 -j

# Paso 2: escanear webshells en los directorios descubiertos
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt -o results.json -f json
```

**Todo en una línea:**

```bash
python3 kdirb.py -u http://192.168.101.129/ -R -d 2 -j && \
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt -o results.json -f json
```

---

## 📤 Formatos de salida

### JSON

```json
{
  "shells": ["http://192.168.101.129/uploads/shell.php"],
  "directories": ["http://192.168.101.129/uploads/"],
  "files": ["http://192.168.101.129/index.php"],
  "stats": {
    "total_shells": 150,
    "found": 1,
    "found_from_list": 1,
    "not_found": 149,
    "directories_scanned": 12,
    "duration_seconds": 8.42
  }
}
```

### CSV

```csv
type,url
shell,http://192.168.101.129/uploads/shell.php
directory,http://192.168.101.129/uploads/
file,http://192.168.101.129/index.php
```

### TXT

```
# SHELLS
http://192.168.101.129/uploads/shell.php

# DIRECTORIES
http://192.168.101.129/uploads/

# FILES
http://192.168.101.129/index.php
```

---

## 🛠️ Solución de problemas

| Problema | Causa | Solución |
|----------|-------|----------|
| `Dirb is not installed` | Falta dirb | `sudo apt install -y dirb` |
| Muchos falsos positivos | Servidor con soft-404 | **No** uses `--no-verify` (déjalo activado) |
| Escaneo lento | Pocos hilos | Sube `-t 20` o `-t 30` |
| Timeouts frecuentes | Servidor lento / red | Sube `-T 10` |
| `ModuleNotFoundError` | Faltan deps | `pip install requests colorama tqdm` |
| Proxy no funciona | Formato incorrecto | Usa `--proxy http://127.0.0.1:8080` (con esquema) |

---

## 📝 Changelog

### v2.0.2
- ➕ Añadido `--cookies` y `--proxy` (sesión reutilizable, keep-alive)
- 🐛 Fix: `normalize_url`, caché soft-404, creación de directorios de salida, stats

### v2.0.1
- 🐛 Corrección de bugs varios

### v2.0
- 🔀 Unificación de `dirb_script.py` + `webshell_scanner.py` en una sola herramienta

---

## ⚠️ Descargo de responsabilidad

> Esta herramienta está destinada **únicamente a pruebas de seguridad autorizadas**, laboratorios de práctica (HTB, THM, VMs propias) y auditorías con **permiso explícito por escrito**.
>
> El uso contra sistemas sin autorización es **ilegal** y **ético y moralmente reprochable**. El autor **no se hace responsable** de ningún uso indebido.
>
> **Úsala con responsabilidad. Hackea éticamente. 🫡**

---

## 📜 Licencia

MIT License — ver [LICENSE](LICENSE) para más detalles.

---

<p align="center">
  <b>Hecho con 🩸 por dZh0ni</b><br>
  <a href="https://github.com/dzh0ni/Webshell_Scanner">github.com/dzh0ni/Webshell_Scanner</a>
</p>
````
