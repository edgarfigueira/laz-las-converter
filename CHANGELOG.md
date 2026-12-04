# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.3.0] - 2026-12-04

### Added
- **Multilingual support (PT / EN / ES):** Language selector in the GUI (Portuguese, English, and Spanish) and multilingual `README.md` documentation.
- **`requirements.txt`:** Explicit dependency list (`laspy[lazrs]`) for running from source.
- **Automated Windows builds (GitHub Actions):** Added `.github/workflows/release.yml` to build `LAZ_LAS_Converter.exe` with PyInstaller and attach it (along with a `SHA256` checksum) to GitHub Releases on `v*` tags.
- **Mixed-folder warning:** In `auto` mode, logs a warning when both `.laz` and `.las` files exist in the input folder, indicating which direction was selected.

### Fixed
- **Empty and overlapping folder validation:** Prevent empty Input/Output fields from resolving to `.`, and block selecting an output folder that is identical to or inside the input folder.
- **Case-insensitive extensions:** Support `.LAZ`, `.LAS`, `.Laz`, etc. during recursive file discovery.
- **Atomic writes & responsive cancellation:** Write converted output to a `.tmp` file first and rename on completion, while checking `stop_flag` per chunk to avoid leaving corrupted files on cancel or error.
- **Log scrollbars:** Added vertical and horizontal scrollbars to the log panel.

### Changed
- **Stable entry point:** Renamed `app/LAZ_LAS_Converter_Public_v1_2_1.py` to `app/main.py`.

## [1.2.1] - 2025-08-28

### Added
- Initial public release of the Tkinter GUI LAZ ⇄ LAS converter powered by `laspy[lazrs]`.
- Recursive directory conversion with subfolder preservation, skip-existing option, contextual help, and About dialog.
