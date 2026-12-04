#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Conversor LAZ ⇄ LAS (Edição Pública, sem CLIs externos)
v1.3.0 — Suporte multilíngua (PT/EN/ES), escrita atómica, validação de pastas e scrollbars

Licença: MIT
"""

import os
import sys
import queue
import threading
import webbrowser
from datetime import datetime
from pathlib import Path

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

# Dependências Python (sem executáveis externos)
try:
    import laspy
except Exception as e:
    laspy = None
    _IMPORT_ERR = e
else:
    _IMPORT_ERR = None

APP_VERSION = "1.3.0 (Public)"
AUTHOR_NAME = "Edgar Figueira"
AUTHOR_EMAIL = "edgarjunceiro@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/edgarfigueira/"
RESEARCHGATE = "https://www.researchgate.net/profile/Edgar-Figueira-2?ev=hdr_xprf"
GITHUB = "https://github.com/edgarfigueira"

LANG_LABELS = {
    "pt": "Português (PT)",
    "en": "English (EN)",
    "es": "Español (ES)",
}
LABEL_TO_LANG = {v: k for k, v in LANG_LABELS.items()}

TRANSLATIONS = {
    "pt": {
        "app_title": "Conversor LAZ ⇄ LAS",
        "lang_label": "Idioma:",
        "btn_about": "Sobre",
        "btn_help": "Ajuda (F1)",
        "frm_io": "Pastas",
        "lbl_in": "Entrada:",
        "lbl_out": "Saída:",
        "btn_choose": "Escolher…",
        "dlg_choose_in": "Escolher pasta de entrada",
        "dlg_choose_out": "Escolher pasta de saída",
        "frm_opts": "Opções",
        "lbl_mode": "Modo:",
        "chk_preserve": "Preservar estrutura de subpastas",
        "chk_overwrite": "Sobrescrever existentes",
        "btn_start": "Iniciar (F5)",
        "btn_stop": "Parar (Esc)",
        "btn_open_out": "Abrir pasta de saída",
        "frm_log": "Log",
        "frm_help": "Ajuda contextual",
        "err_title": "Erro",
        "warn_dep_title": "Dependência em falta",
        "warn_dep_body": (
            "A biblioteca 'laspy' não está disponível.\n\n"
            "Instalação sugerida:\n  pip install \"laspy[lazrs]\"\n\n"
            "De seguida, reabre a aplicação."
        ),
        "err_dep_start": (
            "O módulo 'laspy' não está disponível:\n{err}\n\n"
            "Instala com:\n  pip install \"laspy[lazrs]\""
        ),
        "err_empty_in": "Selecione uma pasta de entrada.",
        "err_empty_out": "Selecione uma pasta de saída.",
        "err_invalid_in": "Pasta de entrada inválida ou inexistente.",
        "err_overlap_dirs": (
            "A pasta de saída não pode ser igual nem estar dentro da pasta de entrada."
        ),
        "err_create_out": "Não foi possível criar a pasta de saída:\n{err}",
        "help_title": "Ajuda",
        "help_full": (
            "Como usar o Conversor LAZ ⇄ LAS\n\n"
            "1) Escolha a PASTA DE ENTRADA (com .laz e/ou .las).\n"
            "2) Escolha a PASTA DE SAÍDA.\n"
            "3) Mantenha o MODO em 'Automático' (recomendado) ou force a direção.\n"
            "4) (Opcional) Ajuste as opções 'Preservar subpastas' e 'Sobrescrever existentes'.\n"
            "5) Carregue em INICIAR (F5).\n\n"
        ),
        "about_title": "Sobre",
        "about_author": "Autor: ",
        "about_license": "Licença: MIT",
        "about_copy": "Copiar",
        "about_copied_title": "Email copiado",
        "about_copied_msg": "O endereço foi copiado para a área de transferência.",
        "about_close": "Fechar",
        "log_start": "Início",
        "log_in": "Entrada",
        "log_out": "Saída",
        "log_opts": "Modo: {mode} | Preservar: {preserve} | Sobrescrever: {overwrite}",
        "log_no_files": "Não há ficheiros .laz ou .las na pasta de entrada.",
        "log_no_files_mode": "Não há ficheiros para processar no modo escolhido.",
        "log_mixed_auto": (
            "[aviso] Encontrados {n_laz} .laz e {n_las} .las na entrada; "
            "modo 'auto' selecionou LAZ → LAS ({n_laz} ficheiro(s))."
        ),
        "log_interrupted": "Interrompido pelo utilizador.",
        "log_exists": "(já existe)",
        "log_summary": "Resumo: Convertidos={conv}  Saltados={skip}  Falhados={fail}",
        "help_entrada": (
            "Pasta de ENTRADA\n\n"
            "Selecione a pasta que contém ficheiros LAS (.las) e/ou LAZ (.laz). "
            "O modo 'Automático' escolhe a direção conforme o tipo que encontrar:\n"
            "  - Se houver LAZ, faz LAZ → LAS.\n"
            "  - Caso contrário, se houver LAS, faz LAS → LAZ.\n\n"
            "A pesquisa é recursiva (inclui subpastas) e ignora maiúsculas/minúsculas na extensão."
        ),
        "help_saida": (
            "Pasta de SAÍDA\n\n"
            "Onde serão guardados os ficheiros convertidos. "
            "Por defeito, a app preserva a estrutura de subpastas da entrada dentro da pasta de saída, "
            "evitando colisões de nomes. Deve ser uma pasta distinta da entrada."
        ),
        "help_modo": (
            "Modo de conversão\n\n"
            "• Automático: deteta se há .laz (faz LAZ→LAS) ou .las (faz LAS→LAZ).\n"
            "• LAZ → LAS: descompressão para ficheiros LAS não comprimidos.\n"
            "• LAS → LAZ: compressão para LAZ (menor tamanho; ideal para arquivar/partilhar)."
        ),
        "help_preservar": (
            "Preservar estrutura de subpastas\n\n"
            "Se ativo, replica a mesma hierarquia de pastas da entrada dentro da saída.\n"
            "Se desligado, todos os ficheiros convertidos são colocados diretamente na pasta de saída "
            "e podem ocorrer colisões de nomes."
        ),
        "help_sobrescrever": (
            "Sobrescrever existentes\n\n"
            "Se ativo, ficheiros de saída já existentes serão substituídos. "
            "Se desativado (recomendado), ficheiros existentes são SALTADOS, poupando tempo."
        ),
        "help_boaspraticas": (
            "Boas práticas & notas:\n"
            "• Espaço em disco: LAS pode ocupar ~5–10× o tamanho do LAZ.\n"
            "• OneDrive/Cloud: pausar a sincronização pode acelerar o processo.\n"
            "• Metadados: sistema de coordenadas, classes e atributos são preservados.\n"
            "• Ficheiros muito grandes: a app processa por blocos e usa escrita atómica (.tmp)."
        ),
    },
    "en": {
        "app_title": "LAZ ⇄ LAS Converter",
        "lang_label": "Language:",
        "btn_about": "About",
        "btn_help": "Help (F1)",
        "frm_io": "Folders",
        "lbl_in": "Input:",
        "lbl_out": "Output:",
        "btn_choose": "Browse…",
        "dlg_choose_in": "Select input folder",
        "dlg_choose_out": "Select output folder",
        "frm_opts": "Options",
        "lbl_mode": "Mode:",
        "chk_preserve": "Preserve subfolder structure",
        "chk_overwrite": "Overwrite existing files",
        "btn_start": "Start (F5)",
        "btn_stop": "Stop (Esc)",
        "btn_open_out": "Open output folder",
        "frm_log": "Log",
        "frm_help": "Contextual help",
        "err_title": "Error",
        "warn_dep_title": "Missing dependency",
        "warn_dep_body": (
            "The 'laspy' library is not available.\n\n"
            "Suggested installation:\n  pip install \"laspy[lazrs]\"\n\n"
            "Then reopen the application."
        ),
        "err_dep_start": (
            "The 'laspy' module is not available:\n{err}\n\n"
            "Install it with:\n  pip install \"laspy[lazrs]\""
        ),
        "err_empty_in": "Please select an input folder.",
        "err_empty_out": "Please select an output folder.",
        "err_invalid_in": "Invalid or non-existent input folder.",
        "err_overlap_dirs": (
            "The output folder cannot be the same as or inside the input folder."
        ),
        "err_create_out": "Could not create the output folder:\n{err}",
        "help_title": "Help",
        "help_full": (
            "How to use LAZ ⇄ LAS Converter\n\n"
            "1) Select the INPUT FOLDER (containing .laz and/or .las files).\n"
            "2) Select the OUTPUT FOLDER.\n"
            "3) Keep MODE on 'auto' (recommended) or force a direction.\n"
            "4) (Optional) Adjust 'Preserve subfolder structure' and 'Overwrite existing files'.\n"
            "5) Click START (F5).\n\n"
        ),
        "about_title": "About",
        "about_author": "Author: ",
        "about_license": "License: MIT",
        "about_copy": "Copy",
        "about_copied_title": "Email copied",
        "about_copied_msg": "The email address was copied to the clipboard.",
        "about_close": "Close",
        "log_start": "Start",
        "log_in": "Input",
        "log_out": "Output",
        "log_opts": "Mode: {mode} | Preserve: {preserve} | Overwrite: {overwrite}",
        "log_no_files": "No .laz or .las files found in the input folder.",
        "log_no_files_mode": "No files to process for the selected mode.",
        "log_mixed_auto": (
            "[warn] Found {n_laz} .laz and {n_las} .las in input; "
            "'auto' mode selected LAZ → LAS ({n_laz} file(s))."
        ),
        "log_interrupted": "Interrupted by user.",
        "log_exists": "(already exists)",
        "log_summary": "Summary: Converted={conv}  Skipped={skip}  Failed={fail}",
        "help_entrada": (
            "INPUT folder\n\n"
            "Select the folder containing LAS (.las) and/or LAZ (.laz) files. "
            "'auto' mode picks the direction based on what is found:\n"
            "  - If LAZ files exist, runs LAZ → LAS.\n"
            "  - Otherwise, if LAS files exist, runs LAS → LAZ.\n\n"
            "Search is recursive (includes subfolders) and case-insensitive."
        ),
        "help_saida": (
            "OUTPUT folder\n\n"
            "Where converted files will be saved. "
            "By default, the app preserves the input subfolder structure inside the output folder "
            "to avoid name collisions. Must be separate from the input folder."
        ),
        "help_modo": (
            "Conversion mode\n\n"
            "• auto: detects .laz (runs LAZ→LAS) or .las (runs LAS→LAZ).\n"
            "• laz2las: decompresses to uncompressed LAS files.\n"
            "• las2laz: compresses to LAZ (smaller size; ideal for archiving/sharing)."
        ),
        "help_preservar": (
            "Preserve subfolder structure\n\n"
            "When enabled, replicates the input folder hierarchy inside the output folder.\n"
            "When disabled, all converted files are placed directly in the output folder "
            "and filename collisions may occur."
        ),
        "help_sobrescrever": (
            "Overwrite existing files\n\n"
            "When enabled, existing output files will be replaced. "
            "When disabled (recommended), existing files are SKIPPED, saving time."
        ),
        "help_boaspraticas": (
            "Best practices & notes:\n"
            "• Disk space: LAS can take ~5–10× the size of LAZ.\n"
            "• OneDrive/Cloud: pausing sync can speed up large batches.\n"
            "• Metadata: CRS, classifications, and attributes are preserved.\n"
            "• Large files: processed in chunks using atomic writes (.tmp)."
        ),
    },
    "es": {
        "app_title": "Conversor LAZ ⇄ LAS",
        "lang_label": "Idioma:",
        "btn_about": "Acerca de",
        "btn_help": "Ayuda (F1)",
        "frm_io": "Carpetas",
        "lbl_in": "Entrada:",
        "lbl_out": "Salida:",
        "btn_choose": "Elegir…",
        "dlg_choose_in": "Seleccionar carpeta de entrada",
        "dlg_choose_out": "Seleccionar carpeta de salida",
        "frm_opts": "Opciones",
        "lbl_mode": "Modo:",
        "chk_preserve": "Preservar estructura de subcarpetas",
        "chk_overwrite": "Sobrescribir existentes",
        "btn_start": "Iniciar (F5)",
        "btn_stop": "Detener (Esc)",
        "btn_open_out": "Abrir carpeta de salida",
        "frm_log": "Registro",
        "frm_help": "Ayuda contextual",
        "err_title": "Error",
        "warn_dep_title": "Dependencia faltante",
        "warn_dep_body": (
            "La biblioteca 'laspy' no está disponible.\n\n"
            "Instalación sugerida:\n  pip install \"laspy[lazrs]\"\n\n"
            "Luego vuelve a abrir la aplicación."
        ),
        "err_dep_start": (
            "El módulo 'laspy' no está disponible:\n{err}\n\n"
            "Instálalo con:\n  pip install \"laspy[lazrs]\""
        ),
        "err_empty_in": "Selecciona una carpeta de entrada.",
        "err_empty_out": "Selecciona una carpeta de salida.",
        "err_invalid_in": "Carpeta de entrada inválida o inexistente.",
        "err_overlap_dirs": (
            "La carpeta de salida no puede ser igual ni estar dentro de la carpeta de entrada."
        ),
        "err_create_out": "No se pudo crear la carpeta de salida:\n{err}",
        "help_title": "Ayuda",
        "help_full": (
            "Cómo usar el Conversor LAZ ⇄ LAS\n\n"
            "1) Elige la CARPETA DE ENTRADA (con archivos .laz y/o .las).\n"
            "2) Elige la CARPETA DE SALIDA.\n"
            "3) Mantén el MODO en 'auto' (recomendado) o fuerza la dirección.\n"
            "4) (Opcional) Ajusta 'Preservar estructura de subcarpetas' y 'Sobrescribir existentes'.\n"
            "5) Pulsa INICIAR (F5).\n\n"
        ),
        "about_title": "Acerca de",
        "about_author": "Autor: ",
        "about_license": "Licencia: MIT",
        "about_copy": "Copiar",
        "about_copied_title": "Correo copiado",
        "about_copied_msg": "La dirección se copió al portapapeles.",
        "about_close": "Cerrar",
        "log_start": "Inicio",
        "log_in": "Entrada",
        "log_out": "Salida",
        "log_opts": "Modo: {mode} | Preservar: {preserve} | Sobrescribir: {overwrite}",
        "log_no_files": "No hay archivos .laz o .las en la carpeta de entrada.",
        "log_no_files_mode": "No hay archivos para procesar en el modo seleccionado.",
        "log_mixed_auto": (
            "[aviso] Se encontraron {n_laz} .laz y {n_las} .las en la entrada; "
            "el modo 'auto' seleccionó LAZ → LAS ({n_laz} archivo(s))."
        ),
        "log_interrupted": "Interrumpido por el usuario.",
        "log_exists": "(ya existe)",
        "log_summary": "Resumen: Convertidos={conv}  Omitidos={skip}  Fallidos={fail}",
        "help_entrada": (
            "Carpeta de ENTRADA\n\n"
            "Selecciona la carpeta que contiene archivos LAS (.las) y/o LAZ (.laz). "
            "El modo 'auto' elige la dirección según lo que encuentre:\n"
            "  - Si hay LAZ, realiza LAZ → LAS.\n"
            "  - De lo contrario, si hay LAS, realiza LAS → LAZ.\n\n"
            "La búsqueda es recursiva (incluye subcarpetas) y no distingue mayúsculas/minúsculas."
        ),
        "help_saida": (
            "Carpeta de SALIDA\n\n"
            "Donde se guardarán los archivos convertidos. "
            "Por defecto, la app preserva la estructura de subcarpetas de la entrada dentro de la salida, "
            "evitando colisiones de nombres. Debe ser distinta de la entrada."
        ),
        "help_modo": (
            "Modo de conversión\n\n"
            "• auto: detecta si hay .laz (hace LAZ→LAS) o .las (hace LAS→LAZ).\n"
            "• laz2las: descompresión a archivos LAS sin comprimir.\n"
            "• las2laz: compresión a LAZ (menor tamaño; ideal para archivar/compartir)."
        ),
        "help_preservar": (
            "Preservar estructura de subcarpetas\n\n"
            "Si está activo, replica la jerarquía de carpetas de la entrada dentro de la salida.\n"
            "Si está desactivado, todos los archivos se guardan directamente en la salida "
            "y pueden ocurrir colisiones de nombres."
        ),
        "help_sobrescrever": (
            "Sobrescribir existentes\n\n"
            "Si está activo, se reemplazarán los archivos de salida existentes. "
            "Si está desactivado (recomendado), los archivos existentes se OMITEN."
        ),
        "help_boaspraticas": (
            "Buenas prácticas y notas:\n"
            "• Espacio en disco: LAS puede ocupar ~5–10× el tamaño de LAZ.\n"
            "• OneDrive/Nube: pausar la sincronización puede acelerar el proceso.\n"
            "• Metadatos: sistema de coordenadas, clases y atributos se preservan.\n"
            "• Archivos grandes: se procesan por bloques con escritura atómica (.tmp)."
        ),
    },
}


class _InterruptedError(Exception):
    """Sinal interno para interromper conversão a meio de um ficheiro."""


def validate_paths(in_raw: str, out_raw: str):
    """Valida caminhos de entrada e saída.

    Retorna (in_dir, out_dir, err_key). Se err_key for None, os caminhos são válidos.
    """
    in_str = (in_raw or "").strip()
    out_str = (out_raw or "").strip()
    if not in_str:
        return None, None, "err_empty_in"
    if not out_str:
        return None, None, "err_empty_out"

    in_dir = Path(in_str)
    out_dir = Path(out_str)
    if not in_dir.exists() or not in_dir.is_dir():
        return None, None, "err_invalid_in"

    try:
        in_res = in_dir.resolve()
        out_res = out_dir.resolve()
        if out_res == in_res or out_res.is_relative_to(in_res):
            return None, None, "err_overlap_dirs"
    except Exception:
        pass

    return in_dir, out_dir, None


def discover_files(in_dir: Path):
    """Procura ficheiros .laz e .las recursivamente (case-insensitive)."""
    laz = []
    las = []
    for p in in_dir.rglob("*"):
        if not p.is_file():
            continue
        suf = p.suffix.lower()
        if suf == ".laz":
            laz.append(p)
        elif suf == ".las":
            las.append(p)
    return sorted(laz), sorted(las)


class ToolTip:
    def __init__(self, widget, text, wrap=70):
        self.widget = widget
        self.text = text
        self.wrap = wrap
        self.tip = None
        widget.bind("<Enter>", self.show)
        widget.bind("<Leave>", self.hide)

    def show(self, event=None):
        if self.tip or not self.text:
            return
        x = self.widget.winfo_rootx() + 18
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5
        self.tip = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(
            tw,
            text=self.text,
            justify="left",
            relief="solid",
            borderwidth=1,
            background="#ffffe0",
            wraplength=self.wrap * 6,
        )
        lbl.pack(ipadx=6, ipady=3)

    def hide(self, event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None


class ConverterThread(threading.Thread):
    def __init__(
        self,
        in_dir: Path,
        out_dir: Path,
        direction: str,
        preserve: bool,
        overwrite: bool,
        q: queue.Queue,
        lang: str = "pt",
        chunk_size: int = 5_000_000,
    ):
        super().__init__(daemon=True)
        self.in_dir = in_dir
        self.out_dir = out_dir
        self.direction = direction
        self.preserve = preserve
        self.overwrite = overwrite
        self.q = q
        self.lang = lang if lang in TRANSLATIONS else "pt"
        self.chunk_size = chunk_size
        self.stop_flag = False
        self.converted = 0
        self.skipped = 0
        self.failed = 0
        self.log_path = None

    def _tr(self, key: str, **kwargs) -> str:
        text = TRANSLATIONS[self.lang][key]
        return text.format(**kwargs) if kwargs else text

    def _log(self, msg: str):
        ts = datetime.now().strftime("%H:%M:%S")
        line = f"{ts} {msg}"
        self.q.put(("log", line))
        if self.log_path:
            with open(self.log_path, "a", encoding="utf-8") as f:
                f.write(line + "\n")

    def _dest(self, src: Path, ext: str) -> Path:
        if self.preserve:
            rel = src.relative_to(self.in_dir)
            dest = self.out_dir.joinpath(rel).with_suffix(ext)
        else:
            dest = self.out_dir.joinpath(src.stem + ext)
        dest.parent.mkdir(parents=True, exist_ok=True)
        return dest

    def _convert_stream(self, src: Path, dest: Path):
        to_laz = dest.suffix.lower() == ".laz"
        tmp_dest = dest.with_name(dest.name + ".tmp")
        try:
            if tmp_dest.exists():
                tmp_dest.unlink()
            with laspy.open(src, mode="r") as reader:
                header = reader.header
                with laspy.open(tmp_dest, mode="w", header=header, do_compress=to_laz) as writer:
                    for pts in reader.chunk_iterator(self.chunk_size):
                        if self.stop_flag:
                            raise _InterruptedError()
                        writer.write_points(pts)
            tmp_dest.replace(dest)
            return True, ""
        except _InterruptedError:
            if tmp_dest.exists():
                try:
                    tmp_dest.unlink()
                except Exception:
                    pass
            return None, "INTERRUPTED"
        except Exception as e:
            if tmp_dest.exists():
                try:
                    tmp_dest.unlink()
                except Exception:
                    pass
            return False, str(e)

    def run(self):
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.log_path = str(self.out_dir / f"convert_{datetime.now():%Y%m%d_%H%M%S}.log")
        with open(self.log_path, "w", encoding="utf-8") as f:
            f.write(f"=== {self._tr('app_title')} {APP_VERSION} ===\n")
            f.write(f"{self._tr('log_start')}: {datetime.now():%Y-%m-%d %H:%M:%S}\n")
            f.write(f"{self._tr('log_in')}: {self.in_dir}\n{self._tr('log_out')}: {self.out_dir}\n")
            f.write(
                self._tr(
                    "log_opts",
                    mode=self.direction,
                    preserve=self.preserve,
                    overwrite=self.overwrite,
                )
                + "\n\n"
            )

        laz, las = discover_files(self.in_dir)

        direction = self.direction
        if direction == "auto":
            if laz and las:
                self._log(self._tr("log_mixed_auto", n_laz=len(laz), n_las=len(las)))
            direction = "laz2las" if laz else ("las2laz" if las else None)
        if direction is None:
            self._log(self._tr("log_no_files"))
            self.q.put(("done", (self.converted, self.skipped, self.failed, self.log_path)))
            return

        src_list = laz if direction == "laz2las" else las
        ext = ".las" if direction == "laz2las" else ".laz"

        total = len(src_list)
        if total == 0:
            self._log(self._tr("log_no_files_mode"))
            self.q.put(("done", (self.converted, self.skipped, self.failed, self.log_path)))
            return

        self.q.put(("total", total))
        for i, src in enumerate(src_list, 1):
            if self.stop_flag:
                self._log(self._tr("log_interrupted"))
                break
            dest = self._dest(src, ext)
            self._log(f"[proc] ({i}/{total}) {src.name}")

            if dest.exists() and not self.overwrite:
                self.skipped += 1
                self._log(f"[skip] {src} -> {dest} {self._tr('log_exists')}")
            else:
                ok, err = self._convert_stream(src, dest)
                if ok is True:
                    self.converted += 1
                    self._log(f"[ok]   {src} -> {dest}")
                elif ok is None:
                    self._log(self._tr("log_interrupted"))
                    break
                else:
                    self.failed += 1
                    self._log(f"[fail] {src} :: {err}")

            self.q.put(("progress", i))

        self.q.put(("done", (self.converted, self.skipped, self.failed, self.log_path)))


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.lang = "pt"
        self.geometry("920x660")
        self.minsize(860, 600)

        self.in_var = tk.StringVar()
        self.out_var = tk.StringVar()
        self.mode_var = tk.StringVar(value="auto")
        self.preserve_var = tk.BooleanVar(value=True)
        self.overwrite_var = tk.BooleanVar(value=False)
        self.lang_var = tk.StringVar(value=LANG_LABELS[self.lang])

        self.q = queue.Queue()
        self.worker = None
        self.current_help_key = "help_boaspraticas"
        self.tooltips = {}

        self._build_ui()
        self._apply_language()
        self.after(120, self._poll_queue)

        self.bind("<F1>", lambda e: self._help_full())
        self.bind("<F5>", lambda e: self._start())
        self.bind("<Escape>", lambda e: self._stop())

        if laspy is None:
            messagebox.showwarning(self._tr("warn_dep_title"), self._tr("warn_dep_body"))

    def _tr(self, key: str, **kwargs) -> str:
        text = TRANSLATIONS[self.lang][key]
        return text.format(**kwargs) if kwargs else text

    def _build_ui(self):
        pad = {"padx": 10, "pady": 6}

        header = ttk.Frame(self)
        header.pack(fill="x", **pad)
        self.lbl_app_title = ttk.Label(header, text="", font=("Segoe UI", 15, "bold"))
        self.lbl_app_title.pack(side="left")
        ttk.Label(header, text=APP_VERSION, foreground="#555").pack(side="left", padx=10)

        self.btn_help = ttk.Button(header, text="", command=self._help_full)
        self.btn_help.pack(side="right")
        self.btn_about = ttk.Button(header, text="", command=self._about_window)
        self.btn_about.pack(side="right", padx=8)

        self.cmb_lang = ttk.Combobox(
            header,
            textvariable=self.lang_var,
            state="readonly",
            values=list(LANG_LABELS.values()),
            width=15,
        )
        self.cmb_lang.pack(side="right", padx=(0, 8))
        self.cmb_lang.bind("<<ComboboxSelected>>", self._on_language_change)
        self.lbl_lang = ttk.Label(header, text="")
        self.lbl_lang.pack(side="right", padx=(0, 4))

        main = ttk.Frame(self)
        main.pack(fill="both", expand=True, **pad)

        left = ttk.Frame(main)
        left.pack(side="left", fill="both", expand=True)

        self.frm_io = ttk.LabelFrame(left, text="")
        self.frm_io.pack(fill="x", **pad)

        self.lbl_in = ttk.Label(self.frm_io, text="")
        self.lbl_in.grid(row=0, column=0, sticky="w", padx=8, pady=6)
        ent_in = ttk.Entry(self.frm_io, textvariable=self.in_var)
        ent_in.grid(row=0, column=1, sticky="ew", padx=8, pady=6)
        self.btn_in = ttk.Button(self.frm_io, text="", command=self._choose_in)
        self.btn_in.grid(row=0, column=2, padx=8, pady=6)
        self.frm_io.columnconfigure(1, weight=1)
        self.tooltips["help_entrada"] = ToolTip(ent_in, "")
        ent_in.bind("<FocusIn>", lambda e: self._set_help_key("help_entrada"))
        self.lbl_in.bind("<Button-1>", lambda e: self._info(self._tr("lbl_in").rstrip(":"), self._tr("help_entrada")))

        self.lbl_out = ttk.Label(self.frm_io, text="")
        self.lbl_out.grid(row=1, column=0, sticky="w", padx=8, pady=6)
        ent_out = ttk.Entry(self.frm_io, textvariable=self.out_var)
        ent_out.grid(row=1, column=1, sticky="ew", padx=8, pady=6)
        self.btn_out = ttk.Button(self.frm_io, text="", command=self._choose_out)
        self.btn_out.grid(row=1, column=2, padx=8, pady=6)
        self.tooltips["help_saida"] = ToolTip(ent_out, "")
        ent_out.bind("<FocusIn>", lambda e: self._set_help_key("help_saida"))
        self.lbl_out.bind("<Button-1>", lambda e: self._info(self._tr("lbl_out").rstrip(":"), self._tr("help_saida")))

        self.frm_adv = ttk.LabelFrame(left, text="")
        self.frm_adv.pack(fill="x", **pad)

        self.lbl_mode = ttk.Label(self.frm_adv, text="")
        self.lbl_mode.grid(row=0, column=0, sticky="w", padx=8, pady=6)
        cmb = ttk.Combobox(
            self.frm_adv,
            textvariable=self.mode_var,
            state="readonly",
            values=("auto", "laz2las", "las2laz"),
            width=12,
        )
        cmb.grid(row=0, column=1, sticky="w", padx=8, pady=6)
        self.tooltips["help_modo"] = ToolTip(cmb, "")
        cmb.bind("<FocusIn>", lambda e: self._set_help_key("help_modo"))
        ttk.Label(self.frm_adv, text=" ").grid(row=0, column=2)

        self.chk_pres = ttk.Checkbutton(self.frm_adv, text="", variable=self.preserve_var)
        self.chk_pres.grid(row=0, column=3, sticky="w", padx=8, pady=6, columnspan=2)
        self.tooltips["help_preservar"] = ToolTip(self.chk_pres, "")
        self.chk_pres.bind("<FocusIn>", lambda e: self._set_help_key("help_preservar"))

        self.chk_over = ttk.Checkbutton(self.frm_adv, text="", variable=self.overwrite_var)
        self.chk_over.grid(row=1, column=3, sticky="w", padx=8, pady=6, columnspan=2)
        self.tooltips["help_sobrescrever"] = ToolTip(self.chk_over, "")
        self.chk_over.bind("<FocusIn>", lambda e: self._set_help_key("help_sobrescrever"))

        self.frm_adv.columnconfigure(5, weight=1)

        btns = ttk.Frame(left)
        btns.pack(fill="x", **pad)
        self.btn_start = ttk.Button(btns, text="", command=self._start)
        self.btn_start.pack(side="left")
        self.btn_stop = ttk.Button(btns, text="", command=self._stop, state="disabled")
        self.btn_stop.pack(side="left", padx=6)
        self.btn_open_out = ttk.Button(btns, text="", command=self._open_out)
        self.btn_open_out.pack(side="right")

        prog = ttk.Frame(left)
        prog.pack(fill="x", **pad)
        self.prog = ttk.Progressbar(prog, orient="horizontal", mode="determinate", maximum=100)
        self.prog.pack(fill="x", expand=True, side="left")
        self.lbl_prog = ttk.Label(prog, text="0/0")
        self.lbl_prog.pack(side="left", padx=10)

        self.frm_log = ttk.LabelFrame(left, text="")
        self.frm_log.pack(fill="both", expand=True, **pad)
        self.frm_log.rowconfigure(0, weight=1)
        self.frm_log.columnconfigure(0, weight=1)

        self.txt = tk.Text(self.frm_log, wrap="none", height=14)
        self.txt.grid(row=0, column=0, sticky="nsew")
        scroll_y = ttk.Scrollbar(self.frm_log, orient="vertical", command=self.txt.yview)
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x = ttk.Scrollbar(self.frm_log, orient="horizontal", command=self.txt.xview)
        scroll_x.grid(row=1, column=0, sticky="ew")
        self.txt.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set, state="disabled")

        self.frm_help = ttk.LabelFrame(main, text="")
        self.frm_help.pack(side="left", fill="both", expand=False, padx=(10, 0), pady=6)
        self.help_txt = tk.Text(self.frm_help, wrap="word", width=42, height=24, background="#fafafa")
        self.help_txt.pack(fill="both", expand=True, padx=6, pady=6)
        self.help_txt.configure(state="disabled")

    def _on_language_change(self, event=None):
        selected = self.lang_var.get()
        new_lang = LABEL_TO_LANG.get(selected, "pt")
        if new_lang != self.lang:
            self.lang = new_lang
            self._apply_language()

    def _apply_language(self):
        self.title(f"{self._tr('app_title')} {APP_VERSION}")
        self.lbl_app_title.config(text=self._tr("app_title"))
        self.lbl_lang.config(text=self._tr("lang_label"))
        self.btn_about.config(text=self._tr("btn_about"))
        self.btn_help.config(text=self._tr("btn_help"))
        self.frm_io.config(text=self._tr("frm_io"))
        self.lbl_in.config(text=self._tr("lbl_in"))
        self.lbl_out.config(text=self._tr("lbl_out"))
        self.btn_in.config(text=self._tr("btn_choose"))
        self.btn_out.config(text=self._tr("btn_choose"))
        self.frm_adv.config(text=self._tr("frm_opts"))
        self.lbl_mode.config(text=self._tr("lbl_mode"))
        self.chk_pres.config(text=self._tr("chk_preserve"))
        self.chk_over.config(text=self._tr("chk_overwrite"))
        self.btn_start.config(text=self._tr("btn_start"))
        self.btn_stop.config(text=self._tr("btn_stop"))
        self.btn_open_out.config(text=self._tr("btn_open_out"))
        self.frm_log.config(text=self._tr("frm_log"))
        self.frm_help.config(text=self._tr("frm_help"))

        for key, tip in self.tooltips.items():
            tip.text = self._tr(key)

        self._set_help_key(self.current_help_key)

    def _choose_in(self):
        d = filedialog.askdirectory(title=self._tr("dlg_choose_in"))
        if d:
            self.in_var.set(d)
            self._set_help_key("help_entrada")

    def _choose_out(self):
        d = filedialog.askdirectory(title=self._tr("dlg_choose_out"))
        if d:
            self.out_var.set(d)
            self._set_help_key("help_saida")

    def _set_help_key(self, key: str):
        self.current_help_key = key
        text = self._tr(key)
        self.help_txt.configure(state="normal")
        self.help_txt.delete("1.0", "end")
        self.help_txt.insert("1.0", text)
        self.help_txt.configure(state="disabled")

    def _info(self, title: str, text: str):
        messagebox.showinfo(title, text)

    def _append_log(self, line: str):
        self.txt.configure(state="normal")
        self.txt.insert("end", line + "\n")
        self.txt.see("end")
        self.txt.configure(state="disabled")

    def _start(self):
        if laspy is None:
            messagebox.showerror(
                self._tr("warn_dep_title"),
                self._tr("err_dep_start", err=_IMPORT_ERR),
            )
            return

        in_dir, out_dir, err_key = validate_paths(self.in_var.get(), self.out_var.get())
        if err_key is not None:
            messagebox.showerror(self._tr("err_title"), self._tr(err_key))
            return

        if not out_dir.exists():
            try:
                out_dir.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                messagebox.showerror(self._tr("err_title"), self._tr("err_create_out", err=e))
                return

        self.txt.configure(state="normal")
        self.txt.delete("1.0", "end")
        self.txt.configure(state="disabled")
        self.prog["value"] = 0
        self.lbl_prog.config(text="0/0")

        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal")

        self.worker = ConverterThread(
            in_dir=in_dir,
            out_dir=out_dir,
            direction=self.mode_var.get(),
            preserve=self.preserve_var.get(),
            overwrite=self.overwrite_var.get(),
            q=self.q,
            lang=self.lang,
        )
        self.worker.start()

    def _stop(self):
        if self.worker:
            self.worker.stop_flag = True

    def _open_out(self):
        out_dir = self.out_var.get().strip()
        if not out_dir:
            return
        try:
            if sys.platform.startswith("win"):
                os.startfile(out_dir)
            elif sys.platform == "darwin":
                import subprocess
                subprocess.run(["open", out_dir])
            else:
                import subprocess
                subprocess.run(["xdg-open", out_dir])
        except Exception:
            pass

    def _help_full(self):
        text = self._tr("help_full") + self._tr("help_boaspraticas")
        messagebox.showinfo(self._tr("help_title"), text)

    def _about_window(self):
        top = tk.Toplevel(self)
        top.title(self._tr("about_title"))
        top.resizable(False, False)
        frm = ttk.Frame(top, padding=12)
        frm.pack(fill="both", expand=True)

        ttk.Label(frm, text=f"{self._tr('app_title')} {APP_VERSION}", font=("Segoe UI", 12, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(frm, text=self._tr("about_author") + AUTHOR_NAME).grid(row=1, column=0, sticky="w", pady=(4, 0))
        ttk.Label(frm, text=self._tr("about_license")).grid(row=2, column=0, sticky="w")

        def hyperlink(parent, text, url, row):
            lbl = tk.Label(parent, text=text, fg="#1a0dab", cursor="hand2", font=("Segoe UI", 10, "underline"))
            lbl.grid(row=row, column=0, sticky="w", pady=2)
            lbl.bind("<Button-1>", lambda e: webbrowser.open(url))

        ttk.Separator(frm, orient="horizontal").grid(row=3, column=0, sticky="ew", pady=8)

        hyperlink(frm, "LinkedIn: " + LINKEDIN, LINKEDIN, 4)
        hyperlink(frm, "ResearchGate: " + RESEARCHGATE, RESEARCHGATE, 5)
        hyperlink(frm, "GitHub: " + GITHUB, GITHUB, 6)

        email_frame = ttk.Frame(frm)
        email_frame.grid(row=7, column=0, sticky="w", pady=(6, 0))
        ttk.Label(email_frame, text="Email: ").pack(side="left")
        ttk.Label(email_frame, text=AUTHOR_EMAIL).pack(side="left")

        def copy_email():
            self.clipboard_clear()
            self.clipboard_append(AUTHOR_EMAIL)
            messagebox.showinfo(self._tr("about_copied_title"), self._tr("about_copied_msg"))

        ttk.Button(email_frame, text=self._tr("about_copy"), command=copy_email).pack(side="left", padx=6)
        ttk.Button(frm, text=self._tr("about_close"), command=top.destroy).grid(row=8, column=0, sticky="e", pady=(12, 0))

    def _poll_queue(self):
        try:
            while True:
                kind, payload = self.q.get_nowait()
                if kind == "total":
                    total = payload
                    self.prog["maximum"] = total
                    self.lbl_prog.config(text=f"0/{total}")
                elif kind == "progress":
                    i = payload
                    self.prog["value"] = i
                    total = int(self.prog["maximum"])
                    self.lbl_prog.config(text=f"{i}/{total}")
                elif kind == "log":
                    self._append_log(payload)
                elif kind == "done":
                    conv, skip, fail, logp = payload
                    self._append_log("")
                    self._append_log(self._tr("log_summary", conv=conv, skip=skip, fail=fail))
                    self._append_log(f"Log: {logp}")
                    self.btn_start.config(state="normal")
                    self.btn_stop.config(state="disabled")
        except queue.Empty:
            pass
        self.after(120, self._poll_queue)


if __name__ == "__main__":
    app = App()
    app.mainloop()
