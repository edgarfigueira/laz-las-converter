# LAZ ⇄ LAS Converter (v1.3.0)

[![Release](https://img.shields.io/github/v/release/edgarfigueira/laz-las-converter)](https://github.com/edgarfigueira/laz-las-converter/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

**English** | [Português](#português) | [Español](#español)

---

## English

A simple **Tkinter** desktop GUI to batch-convert between **LAZ** (compressed) and **LAS** (uncompressed) LiDAR point clouds, powered by `laspy[lazrs]`.
No PDAL, LAStools, or command-line setup required for end users.

### Features
- **Multilingual UI:** Switch between **English (EN)**, **Português (PT)**, and **Español (ES)** directly in the app.
- **Recursive batch conversion:** Processes subfolders and optionally preserves directory hierarchy.
- **Auto mode:** Automatically detects `.laz` (LAZ → LAS) or `.las` (LAS → LAZ), case-insensitively.
- **Safe & resilient:** Atomic `.tmp` writes, chunked streaming for large files, skip-existing option, and detailed `.log` output.
- **Keyboard shortcuts:** `F1` Help • `F5` Start • `Esc` Stop.

### Download (Windows)
1. Open the latest release: https://github.com/edgarfigueira/laz-las-converter/releases/latest
2. Download **`LAZ_LAS_Converter.exe`** under **Assets**.
3. Run the `.exe` (no installation needed). If Windows SmartScreen appears, click **More info → Run anyway**.

### Run from source
```bash
pip install -r requirements.txt
python app/main.py
```

### Build executable (PyInstaller)
```bash
pyinstaller --onefile --noconsole -n LAZ_LAS_Converter app/main.py
```

---

## Português

GUI em **Tkinter** para converter em lote entre **LAZ** (comprimido) e **LAS** (não comprimido), baseada em `laspy[lazrs]`.
Sem necessidade de PDAL, LAStools nem linha de comandos para o utilizador final.

### Funcionalidades
- **Interface multilíngua:** Escolha entre **Português (PT)**, **English (EN)** e **Español (ES)** diretamente na app.
- **Conversão recursiva:** Procura em subpastas e preserva a estrutura de pastas (opcional).
- **Modo automático:** Deteta `.laz` (LAZ → LAS) ou `.las` (LAS → LAZ), ignorando maiúsculas/minúsculas.
- **Segura e resiliente:** Escrita atómica (`.tmp`), processamento por blocos, opção para saltar existentes e registo em `.log`.
- **Atalhos:** `F1` Ajuda • `F5` Iniciar • `Esc` Parar.

### Como descarregar (Windows)
1. Abra a última release: https://github.com/edgarfigueira/laz-las-converter/releases/latest
2. Na secção **Assets**, faça download de **`LAZ_LAS_Converter.exe`**.
3. Execute o `.exe` (não precisa de instalar). Se surgir o *SmartScreen*, clique em **Mais informações → Executar mesmo assim**.

### Correr a partir do código
```bash
pip install -r requirements.txt
python app/main.py
```

---

## Español

Interfaz gráfica en **Tkinter** para convertir por lotes entre **LAZ** (comprimido) y **LAS** (sin comprimir), basada en `laspy[lazrs]`.
Sin necesidad de PDAL, LAStools ni línea de comandos para el usuario final.

### Características
- **Interfaz multilingüe:** Cambia entre **Español (ES)**, **Português (PT)** y **English (EN)** directamente en la aplicación.
- **Conversión recursiva:** Busca en subcarpetas y preserva la jerarquía de directorios (opcional).
- **Modo automático:** Detecta `.laz` (LAZ → LAS) o `.las` (LAS → LAZ), sin distinguir mayúsculas/minúsculas.
- **Segura y resiliente:** Escritura atómica (`.tmp`), procesamiento por bloques, opción para omitir existentes y archivo `.log`.
- **Atajos:** `F1` Ayuda • `F5` Iniciar • `Esc` Detener.

### Descarga (Windows)
1. Abre la última release: https://github.com/edgarfigueira/laz-las-converter/releases/latest
2. En **Assets**, descarga **`LAZ_LAS_Converter.exe`**.
3. Ejecuta el `.exe` (no requiere instalación). Si aparece Windows SmartScreen, haz clic en **Más información → Ejecutar de todas formas**.

### Ejecutar desde el código fuente
```bash
pip install -r requirements.txt
python app/main.py
```

---

## Changelog
See [CHANGELOG.md](CHANGELOG.md) for the full release history.

## Author / Contactos
- **LinkedIn:** https://www.linkedin.com/in/edgarfigueira/
- **ResearchGate:** https://www.researchgate.net/profile/Edgar-Figueira-2?ev=hdr_xprf
- **GitHub:** https://github.com/edgarfigueira
- **Email:** edgarjunceiro@gmail.com
