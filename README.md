# OCR Code Extractor

This project contains `python/ocr.py`, a script that reads code screenshots from a folder, extracts text with OCR using Tesseract, and then sends the OCR output to Ollama to reconstruct cleaner code.

## What the script does

1. Reads all supported images from `python/images`
2. Extracts raw text using `pytesseract`
3. Sends the combined OCR text to a local Ollama model
4. Saves the final generated code to `python/images/output/final_code.py`

## Requirements

You need all of the following installed:

1. Python 3
2. Tesseract OCR
3. Ollama
4. Python packages:
   - `pillow`
   - `pytesseract`
   - `requests`
   - `python-decouple`

## Install Python packages

Use your virtual environment if you have one activated.

```powershell
python -m pip install pillow pytesseract requests python-decouple
```

If `python` does not work, try:

```powershell
py -m pip install pillow pytesseract requests python-decouple
```

## Install Tesseract OCR

Install Tesseract for Windows from:

[UB Mannheim Tesseract Installer](https://github.com/UB-Mannheim/tesseract/wiki)

After installing, make sure `tesseract.exe` exists on your system.

Do not hardcode your local install path in the script. Set it through environment variables or a local `.env` file instead.

You can verify Tesseract with:

```powershell
tesseract --version
```

## Install Ollama

Download and install Ollama from:

[Ollama Download](https://ollama.com/download)

Then pull and run the model used by the script:

```powershell
ollama run llama3
```

The script sends requests to:

```text
http://localhost:11434/api/generate
```

So Ollama must be running locally when you execute the script.

## Project folders used by the script

- Input images: `python/images`
- Output file: `python/images/output/final_code.py`

Supported image extensions:

- `.png`
- `.jpg`
- `.jpeg`
- `.bmp`
- `.tiff`
- `.webp`

## How to run

From the project root:

```powershell
python .\python\ocr.py
```

Or from inside the `python` folder:

```powershell
python .\ocr.py
```

## Configuration

The script reads configuration using `python-decouple`.

You can keep values in your shell environment or in a local `.env` file that is ignored by git.

Example `.env`:

```env
INPUT_FOLDER=python/images
OUTPUT_FILE=python/images/output/final_code.py
OCR_LANGUAGE=python
OLLAMA_URL=http://localhost:11434/api/generate
OLLAMA_MODEL=llama3
TESSERACT_CMD=
```

Notes:

- `INPUT_FOLDER` defaults to `python/images`
- `OUTPUT_FILE` defaults to `python/images/output/final_code.py`
- `OCR_LANGUAGE` defaults to `python`
- `OLLAMA_URL` defaults to `http://localhost:11434/api/generate`
- `OLLAMA_MODEL` defaults to `llama3`
- `TESSERACT_CMD` is optional; set it only if `tesseract` is not on your `PATH`

## How OCR + Ollama work here

### OCR part

The script uses:

```python
text = pytesseract.image_to_string(
    img,
    config="--oem 3 --psm 6 -c preserve_interword_spaces=1"
)
```

- `--oem 3` uses Tesseract's default OCR engine
- `--psm 6` treats the image as a uniform text block
- `preserve_interword_spaces=1` helps keep spacing better

### Ollama part

After OCR, the script sends the extracted text to Ollama with a prompt that asks it to:

1. preserve the original code as closely as possible
2. keep comments
3. keep regexes, slashes, quotes, and punctuation
4. avoid inventing imports or symbols
5. return only code

This helps fix some OCR mistakes, but it is still not perfect.

## Important limitation

OCR is not guaranteed to reproduce code exactly from a screenshot.

Common issues:

- indentation may be imperfect
- regex escaping may change
- comments may be missed
- symbols like `/`, `\`, `:`, `_`, `-`, `|`, `(`, `)` may be misread
- Ollama may still "correct" code in ways that were not in the image

For best results:

1. use clear, high-resolution screenshots
2. crop tightly around the code
3. use a readable monospace font
4. avoid blurry or dark screenshots
5. review the generated file manually

## Common errors

### `pip` is not recognized

Use:

```powershell
python -m pip install pillow pytesseract requests
```

### `TesseractNotFoundError`

This means Python can import `pytesseract`, but the Tesseract program is not installed correctly or its path is wrong.

Fix:

1. install Tesseract
2. verify `tesseract --version`
3. update `pytesseract.pytesseract.tesseract_cmd` in `python/ocr.py`

### Ollama connection error

If you get an Ollama error, make sure:

1. Ollama is installed
2. Ollama is running
3. `llama3` is available locally
4. `http://localhost:11434` is reachable

## Quick start

```powershell
python -m pip install pillow pytesseract requests python-decouple
ollama run llama3
python .\python\ocr.py
```