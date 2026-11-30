# PyBrowser — Lightweight Web Browser

PyBrowser is a Python desktop browser built with PyQt6, Qt WebEngine, and SQLite. The default browser interface is English; Chinese and Russian can be selected from the language selector. Website content remains in its original language unless the user explicitly translates it.

## Run from source

The project root includes `requirements.txt`; keep it beside `main.py` and the BAT files when extracting or uploading the project.

- Windows source run requires Python 3.11 or 3.12.
- Double-click `Start_PyBrowser.bat`, or run:

```powershell
python -m pip install -r requirements.txt
python main.py
```

## Build a standalone Windows EXE

The repository includes `.github/workflows/build-windows.yml`. It builds the Windows application in GitHub Actions using PyInstaller `--onedir`. The target computer does not need Python, but the **entire** `PyBrowser` output folder must stay together; do not copy only `PyBrowser.exe`.

1. Upload the contents of this project folder to the root of a GitHub repository, including the hidden `.github` directory.
2. Open **Actions** and run **Build PyBrowser for Windows** (or push to `main`/`master`).
3. Download the `PyBrowser-Windows-x64` artifact from the completed workflow run.
4. Extract it and launch `PyBrowser.exe`.

The source ZIP is not itself a prebuilt EXE.

## Implemented browser features

- English default UI; language selector: English / 中文 / Русский.
- HTTPS security indicator: lock for HTTPS and warning for unencrypted HTTP.
- Private / Incognito tabs use a separate temporary WebEngine profile, do not share cookies with regular tabs, and do not write browsing history. Temporary cookies are not persisted after the browser exits.
- Find in Page with `Ctrl+F`, match count, previous/next navigation, and close control.
- Reader Mode (`Ctrl+Shift+R`) extracts the main article text into a simplified reading view; toggle again to return to the original URL.
- Context menu on links and images: Back, Forward, Reload, Save page, Open link in new tab, Open link in new window, Save link, Copy link address, Save image, Open image, Copy image address, and Translate Page. Save link/image starts a WebEngine download and asks where to save the file.
- Bookmarks, browsing history, download records, tabs, and SQLite persistence.
- Page translation to English, Simplified Chinese, or Russian, with Restore original page. Repeated language changes use the captured original text rather than translating a previous translation.

## Teacher requirements and acceptance checklist

See [`TEACHER_REQUIREMENTS.md`](TEACHER_REQUIREMENTS.md) for the teacher's full wording, priority order, implementation notes, and practical test checklist.

## Translation limitations

Translation is experimental and currently uses Google's public, undocumented web translation endpoint without an API key. It may be rate-limited or unavailable on some networks. Selected page text is sent to that service; do not translate confidential content. Canvas text, images, some dynamic content, code blocks, and cross-origin embedded frames may not be translated.

## Data preservation when upgrading

To keep existing bookmarks and history, copy your previous `pybrowser.sqlite3` into the new project folder before launching it. Back up the database first.

## Verification status

The Python source has been syntax-compiled and the ZIP archive has been integrity-tested. A Windows Qt GUI runtime test and a real website download test are still required on the target Windows computer.
