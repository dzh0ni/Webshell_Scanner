# 🐚 WebShell Scanner (Unified)

![Platform](https://img.shields.io/badge/platform-Kali%20%7C%20Parrot%20%7C%20Arch-blue?style=flat-square)
![Python](https://img.shields.io/badge/python-3.8%2B-yellow?style=flat-square)
![License](https://img.shields.io/github/license/dzh0ni/Webshell_Scanner?style=flat-square)
![Last commit](https://img.shields.io/github/last-commit/dzh0ni/Webshell_Scanner?style=flat-square)
![Status](https://img.shields.io/badge/status-active-success?style=flat-square)

Herramienta de pentesting que **unifica `dirb` + `kdirb` + detección de webshells** en un solo flujo. Descubre directorios, escanea shells y exporta resultados en `txt`, `json` o `csv`.

> ⚠️ **Aviso legal:** Úsala únicamente en sistemas de tu propiedad o con
> autorización escrita explícita. El uso no autorizado es ilegal.

**Original by [dZh0ni](https://github.com/dzh0ni) · Unified by dZh0ni · v2.0.2**

---

## 📋 Tabla de contenidos

- [Características](#-características)
- [Requisitos](#️-requisitos)
- [Instalación](#-instalación)
- [Uso](#-uso)
- [🚀 Escaneo simple](#-escaneo-simple)
- [⚠️ Uso importante de la URL](#️-uso-importante-de-la-url)
- [Opciones](#️-opciones)
- [Ejemplos](#-ejemplos)
- [Pipeline kdirb → scanner](#-pipeline-kdirb--scanner)
- [Formatos de salida](#-formatos-de-salida)
- [Estructura del proyecto](#-estructura-del-proyecto)
- [Solución de problemas](#-solución-de-problemas)
- [Changelog](#-changelog)
- [Descargo de responsabilidad](#️-descargo-de-responsabilidad)
- [Contribuciones](#-contribuciones)
- [Licencia](#-licencia)
- [Contacto](#-contacto)

---

## ✨ Características

- 🔍 Escaneo de rutas comunes y listas personalizadas (`shell.txt`).
- 🌐 Soporte para HTTP y HTTPS.
- 🎨 Detección por **código de estado**, **longitud de respuesta** y **firmas**.
- 🕵️ **Detección de soft-404** para reducir falsos positivos.
- 📂 **Descubrimiento de directorios con Dirb** (`--dirb`), con wordlist y args personalizables.
- 🧠 **Fuzzing recursivo** con `kdirb.py` (salida JSON → entrada del scanner).
- 🍪 Soporte de **cookies** para targets autenticados (`--cookies`).
- 🌐 Soporte de **proxy** para Burp/ZAP o pivoting (`--proxy`).
- 🔁 **Sesión HTTP reutilizable** (keep-alive → más rápido).
- ⏱️ Control de timeout y hilos para escaneos rápidos.
- 📄 Salida en consola y exportación de resultados (`txt`, `json`, `csv`).
- 🧩 Ligero: solo depende de `requests` + `colorama` + `tqdm`.

---

## 🛠️ Requisitos

- **Python 3.8+** (ya incluido en Kali, ParrotOS y Arch)
- `pip`
- **Dirb** (opcional, solo si usas `--dirb`): `sudo apt install -y dirb`
- Conexión al objetivo (red local o remota)

---

## 📦 Instalación

### ✅ Recomendado — Entorno virtual

Aísla las dependencias y evita romper tu sistema:

```bash
git clone https://github.com/dzh0ni/Webshell_Scanner.git
cd Webshell_Scanner

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 🧪 Solo en VM/lab desechable

```bash
sudo python3 -m pip install -r requirements.txt
```

> ⚠️ **Evita `sudo pip` en tu sistema principal.** Puede sobrescribir
> paquetes del SO (mezcla `apt`/`pacman` con `pip`) y dejar archivos
> propiedad de `root` difíciles de gestionar. En Kali y Arch recientes
> incluso se bloquea con el error `externally-managed-environment`.

### 🏹 Arch Linux (nota extra)

Arch bloquea `pip` global por defecto. Usa **venv** (recomendado) o, si
prefieres paquetes del sistema, revisa `pacman` / `yay` (AUR) primero:

```bash
# Opción A: entorno virtual (recomendado)
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# Opción B: forzar instalación global (NO recomendado)
sudo python3 -m pip install -r requirements.txt --break-system-packages
```

### 🔁 Desactivar el entorno virtual

Cuando termines de usar la herramienta:

```bash
deactivate
```

---

## 🚀 Uso

Sintaxis básica:

```bash
python3 webshell_scanner.py -u <URL> -s <shelllist>
```

### Ejemplo rápido

```bash
python3 webshell_scanner.py -u https://target.com/ -s shell.txt
```

---

## 🚀 Escaneo simple

La forma **más simple y básica** de usar las herramientas — sin flags extra,
sin recursividad, sin exportar resultados. Ideal para un primer barrido rápido.

### 1️⃣ Descubrimiento de directorios (kdirb)

```bash
python3 kdirb.py -u http://192.168.101.129/
```

### 2️⃣ Escaneo de webshells (webshell_scanner)

```bash
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt
```

**Todo en una línea:**

```bash
python3 kdirb.py -u http://192.168.101.129/ && \
python3 webshell_scanner.py -u http://192.168.101.129/ -s shell.txt -d kdirb_directories.txt
```

> 💡 Estos son los comandos mínimos. Si quieres recursividad, exportación
> JSON/CSV o modo verbose, mira la sección [Pipeline kdirb → scanner](#-pipeline-kdirb--scanner)
> y [Ejemplos](#-ejemplos).

---

## ⚠️ Uso importante de la URL

**Siempre incluye la barra final `/`** al pasar la URL objetivo:

```bash
python3 webshell_scanner.py -u https://target.com/ -s shell.txt
```

### ¿Por qué la barra final?

El script usa `urljoin()` para construir las rutas. Sin la barra final,
`urljoin` puede **recortar el último segmento** de la ruta:

| URL que pones               | Resultado            |
|-----------------------------|----------------------|
| `https://target.com/`       | ✅ correcto          |
| `https://target.com/admin/` | ✅ correcto          |
| `https://target.com/admin`  | ❌ pierde `/admin`   |

**Regla:** si escaneas un subdirectorio, **siempre** termina en `/`.

```bash
✅ https://target.com/admin/
❌ https://target.com/admin
```

> 💡 **Nota:** el script normaliza la URL al arrancar (añade `http://` si
> falta y colapsa barras duplicadas), pero **no puede adivinar** si querías
> escanear un subdirectorio sin barra final. Por eso la regla sigue vigente.

---

## 🎛️ Opciones

| Flag | Descripción | Por defecto |
|------|-------------|-------------|
| `-u, --url` | URL objetivo (incluir `/` final) | **requerido** |
| `-s, --shell` | Archivo con la lista de rutas/shells | **requerido** |
| `-d, --directories` | Archivo con lista de directorios a escanear | — |
| `--dirb` | Ejecutar Dirb antes del escaneo | `off` |
| `--dirb-wordlist` | Wordlist personalizada para Dirb | — |
| `--dirb-args` | Argumentos extra para Dirb (ej. `'-S -r'`) | — |
| `-t, --threads` | Número de hilos concurrentes | `10` |
| `-T, --timeout` | Timeout por petición (segundos) | `5` |
| `-o, --output` | Guardar resultados en archivo | — |
| `-f, --format` | Formato de salida: `txt`, `json`, `csv` | `txt` |
| `--no-verify` | Omitir verificación soft-404 | `off` |
| `--cookies` | Cookies para escaneos autenticados | — |
| `--proxy` | Proxy (ej. `http://127.0.0.1:8080`) | — |
| `-v, --verbose` | Salida detallada | `off` |
| `-h, --help` | Mostrar ayuda | — |

---

## 💡 Ejemplos

**Escaneo básico:**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shell.txt
```

**Subdirectorio (¡ojo con la barra final!):**

```bash
python3 webshell_scanner.py -u https://target.com/uploads/ -s shell.txt
```

**Guardar resultados en JSON y modo verbose:**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shell.txt -o found.json -f json -v
```

**Ajustar hilos y timeout:**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shell.txt -t 20 -T 8
```

**Escaneo autenticado a través de proxy (Burp):**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shell.txt \
  --cookies "PHPSESSID=abc123; auth=1" --proxy http://127.0.0.1:8080
```

**Descubrimiento de directorios con Dirb:**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shell.txt --dirb
```

**Dirb con wordlist y args personalizados:**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shell.txt \
  --dirb --dirb-wordlist /usr/share/wordlists/dirb/big.txt --dirb-args "-S -r"
```

**Escanear una lista de directorios concreta:**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shell.txt -d dirs.txt
```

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

## 📁 Estructura del proyecto

```
Webshell_Scanner/
├── Imagenes/
│   ├── kdirb.png               # Captura de kdirb
│   └── webshell_scanner.png    # Captura del scanner
├── kdirb.py                    # Descubrimiento de directorios/archivos
├── webshell_scanner.py         # Script principal (unificado)
├── shell.txt                   # Lista de rutas por defecto
├── requirements.txt            # Dependencias
├── CHANGELOG.md                # Historial de cambios
├── README.md                   # Este archivo
└── LICENSE
```

> 💡 **Nota:** La wordlist `shell.txt` puede personalizarse o reemplazarse
> con la tuya propia usando el parámetro `-s / --shell`.

---

## 📸 Capturas

### kdirb — Descubrimiento de directorios

![kdirb](https://raw.githubusercontent.com/dzh0ni/Webshell_Scanner/refs/heads/main/Imagenes/kdirb.png)

### webshell_scanner — Detección de webshells

![webshell_scanner](https://raw.githubusercontent.com/dzh0ni/Webshell_Scanner/refs/heads/main/Imagenes/webshell_scanner.png)

---

## 🩺 Solución de problemas

| Problema | Causa | Solución |
|----------|-------|----------|
| No encuentra nada | Falta la barra final en la URL | Añade `/` al final |
| `error: the following arguments are required: -s/--shell` | No pasaste lista de shells | Usa `-s shell.txt` |
| `Dirb is not installed` | `dirb` no está en el PATH | `sudo apt install -y dirb` |
| `externally-managed-environment` | `pip` bloqueado por el SO | Usa un entorno virtual |
| `ModuleNotFoundError` | Dependencias no instaladas | `pip install -r requirements.txt` |
| `command not found: python3` | Python no instalado | `sudo apt install python3` (Kali/Parrot) o `sudo pacman -S python` (Arch) |
| Escaneo muy lento | Timeout alto / pocos hilos | Baja `-T`, sube `-t` |
| Falsos positivos | Firmas genéricas | Revisa manualmente o quita `--no-verify` |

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

## ⚖️ Descargo de responsabilidad

Esta herramienta se proporciona **únicamente con fines educativos y de
auditoría autorizada**. El autor no se hace responsable del uso indebido.
Asegúrate de contar con permiso explícito antes de escanear cualquier
sistema. **El pentesting sin autorización es un delito.**

---

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Si tienes ideas para mejorar este repositorio o encuentras algún problema, siéntete libre de abrir un pull request o issue.
Al enviar una contribución aceptas que se publique bajo la licencia de este repositorio.

---

## 📄 Licencia

Este repositorio (el código, la estructura y los textos) se publica bajo la licencia incluida en el archivo `LICENSE`.

Las listas y enlaces de terceros pertenecen a sus respectivos autores y se rigen por las licencias de sus proyectos originales, no por la de este repositorio.

---

## 📧 Contacto

- 👥 **dZh0ni:** [Telegram](https://t.me/dZh0ni_Dev) — Mantenedor del repositorio

<p align="right">
  <img src="https://img.shields.io/badge/Developer%20by-dZh0ni-blue?style=flat-square" alt="NG">
</p>
```
