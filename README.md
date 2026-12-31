![logo](https://raw.githubusercontent.com/dzh0ni/Webshell_Scanner/refs/heads/main/Imagenes/webshell_scanner.jpg)

# 🐚 WebShell Scanner

Herramienta de pentesting para la **detección de webshells** en servidores web
durante auditorías autorizadas. Escanea rutas comunes y listas personalizadas
para identificar posibles shells subidas por atacantes.

> ⚠️ **Aviso legal:** Úsala únicamente en sistemas de tu propiedad o con
> autorización escrita explícita. El uso no autorizado es ilegal.

![Platform](https://img.shields.io/badge/platform-Kali%20%7C%20Parrot%20%7C%20Arch-blue?style=flat-square)
![Python](https://img.shields.io/badge/python-3.8%2B-yellow?style=flat-square)
![License](https://img.shields.io/github/license/dzh0ni/Webshell_Scanner?style=flat-square)
![Last commit](https://img.shields.io/github/last-commit/dzh0ni/Webshell_Scanner?style=flat-square)

---

## 📋 Tabla de contenidos

- [Características](#-características)
- [Requisitos](#-requisitos)
- [Instalación](#-instalación)
- [Uso](#-uso)
- [⚠️ Uso importante de la URL](#️-uso-importante-de-la-url)
- [Opciones](#️-opciones)
- [Ejemplos](#-ejemplos)
- [Estructura del proyecto](#-estructura-del-proyecto)
- [Solución de problemas](#-solución-de-problemas)
- [Descargo de responsabilidad](#️-descargo-de-responsabilidad)
- [Contribuciones](#-contribuciones)
- [Licencia](#-licencia)
- [Contacto](#-contacto)

---

## ✨ Características

- 🔍 Escaneo de rutas comunes y listas personalizadas (`shelllist.txt`).
- 🌐 Soporte para HTTP y HTTPS.
- 🎨 Detección por **código de estado**, **longitud de respuesta** y **firmas**.
- 🕵️ **Detección de soft-404** para reducir falsos positivos.
- 📂 **Descubrimiento de directorios con Dirb** (`--dirb`), con wordlist y args personalizables.
- 🍪 Soporte de **cookies** para targets autenticados (`--cookies`).
- 🌐 Soporte de **proxy** para Burp/ZAP o pivoting (`--proxy`).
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

---

## 🚀 Uso

Sintaxis básica:

```bash
python3 webshell_scanner.py -u <URL> -s <shelllist>
```

### Ejemplo rápido

```bash
python3 webshell_scanner.py -u https://target.com/ -s shelllist.txt
```

---

## ⚠️ Uso importante de la URL

**Siempre incluye la barra final `/`** al pasar la URL objetivo:

```bash
python3 webshell_scanner.py -u https://target.com/ -s shelllist.txt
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
python3 webshell_scanner.py -u https://target.com/ -s shelllist.txt
```

**Subdirectorio (¡ojo con la barra final!):**

```bash
python3 webshell_scanner.py -u https://target.com/uploads/ -s shelllist.txt
```

**Guardar resultados en JSON y modo verbose:**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shelllist.txt -o found.json -f json -v
```

**Ajustar hilos y timeout:**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shelllist.txt -t 20 -T 8
```

**Escaneo autenticado a través de proxy (Burp):**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shelllist.txt \
  --cookies "PHPSESSID=abc123; auth=1" --proxy http://127.0.0.1:8080
```

**Descubrimiento de directorios con Dirb:**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shelllist.txt --dirb
```

**Dirb con wordlist y args personalizados:**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shelllist.txt \
  --dirb --dirb-wordlist /usr/share/wordlists/dirb/big.txt --dirb-args "-S -r"
```

**Escanear una lista de directorios concreta:**

```bash
python3 webshell_scanner.py -u https://target.com/ -s shelllist.txt -d dirs.txt
```

---

## 📁 Estructura del proyecto

```
Webshell_Scanner/
├── Imagenes/
│   └── webshell_scanner.jpg   # Logo del proyecto
├── webshell_scanner.py        # Script principal
├── shelllist.txt              # Lista de rutas por defecto
├── requirements.txt           # Dependencias
├── CHANGELOG.md               # Historial de cambios
├── README.md                  # Este archivo
└── LICENSE
```

> 💡 **Nota:** La wordlist `shelllist.txt` puede personalizarse o reemplazarse
> con la tuya propia usando el parámetro `-s / --shell`.

---

## 🩺 Solución de problemas

| Problema | Causa | Solución |
|----------|-------|----------|
| No encuentra nada | Falta la barra final en la URL | Añade `/` al final |
| `error: the following arguments are required: -s/--shell` | No pasaste lista de shells | Usa `-s shelllist.txt` |
| `Dirb is not installed` | `dirb` no está en el PATH | `sudo apt install -y dirb` |
| `externally-managed-environment` | `pip` bloqueado por el SO | Usa un entorno virtual |
| `ModuleNotFoundError` | Dependencias no instaladas | `pip install -r requirements.txt` |
| `command not found: python3` | Python no instalado | `sudo apt install python3` (Kali/Parrot) o `sudo pacman -S python` (Arch) |
| Escaneo muy lento | Timeout alto / pocos hilos | Baja `-T`, sube `-t` |
| Falsos positivos | Firmas genéricas | Revisa manualmente o quita `--no-verify` |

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