from pathlib import Path
from typing import List
from PIL import Image
import pytesseract
import requests
from decouple import config


SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_INPUT_FOLDER = SCRIPT_DIR / "images"
DEFAULT_OUTPUT_FILE = SCRIPT_DIR / "images" / "output" / "final_code.py"


class ImageToCodeConverter:
    def __init__(
        self,
        input_folder: str,
        output_file: str,
        language: str,
        ollama_url: str,
        ollama_model: str,
        tesseract_cmd: str | None = None,
    ):
        self.input_folder = Path(input_folder)
        self.output_file = Path(output_file)
        self.language = language.lower()
        self.ollama_url = ollama_url
        self.ollama_model = ollama_model

        self.supported_extensions = {".png", ".jpg", ".jpeg", ".bmp", ".tiff", ".webp"}

        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    def get_image_files(self) -> List[Path]:
        return sorted([
            f for f in self.input_folder.iterdir()
            if f.is_file() and f.suffix.lower() in self.supported_extensions
        ])

    def extract_text(self, image_path: Path) -> str:
        try:
            with Image.open(image_path) as img:
                img = img.convert("L")
                text = pytesseract.image_to_string(
                    img,
                    config="--oem 3 --psm 6 -c preserve_interword_spaces=1"
                )
            return text
        except Exception as e:
            return f"[ERROR: {e}]"

    def format_with_ollama(self, text: str) -> str:
        prompt = f"""
You are an expert OCR code transcription assistant.

Reconstruct the following OCR extracted {self.language} code as faithfully as possible.

Rules:
- Preserve the original content and formatting from the screenshot as closely as possible.
- Preserve comments exactly when present.
- Preserve regex text, slashes, backslashes, quotes, and punctuation exactly.
- Preserve imports and type hints exactly; do not add new imports or change existing ones.
- Do not introduce new symbols like Union, Optional, Any, decorators, docstrings, or comments unless they already exist in the OCR text.
- Only fix obvious OCR mistakes such as broken indentation, missing spaces, or clearly wrong characters.
- If unsure, prefer the OCR text over inventing new code.
- Return ONLY the code.
- Do not add explanations.
- Do not wrap the answer in markdown fences.

OCR text:
{text}
"""

        try:
            response = requests.post(
                self.ollama_url,
                json={
                    "model": self.ollama_model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0
                    }
                },
                timeout=120
            )

            response.raise_for_status()
            return self.clean_ollama_output(response.json()["response"])

        except Exception as e:
            return f"[OLLAMA ERROR: {e}]"

    @staticmethod
    def clean_ollama_output(text: str) -> str:
        text = text.strip()

        if text.startswith("```"):
            lines = text.splitlines()
            lines = lines[1:]
            if lines and lines[-1].strip() == "```":
                lines = lines[:-1]
            text = "\n".join(lines).strip()

        prefixes = (
            "Here is the cleaned-up code:",
            "Here is the cleaned code:",
            "Cleaned-up code:",
            "Cleaned code:",
        )
        for prefix in prefixes:
            if text.startswith(prefix):
                text = text[len(prefix):].strip()

        return text

    def process(self):
        images = self.get_image_files()

        if not images:
            print("No images found.")
            return

        all_text: List[str] = []

        for img in images:
            print(f"Processing: {img.name}")

            raw_text = self.extract_text(img)

            all_text.append(raw_text)

        combined_text = "\n\n".join(all_text)
        formatted_code = self.format_with_ollama(combined_text)

        self.output_file.parent.mkdir(parents=True, exist_ok=True)
        self.output_file.write_text(formatted_code, encoding="utf-8")

        print(f"\n✅ Done! Saved to: {self.output_file}")


if __name__ == "__main__":
    input_folder = config("INPUT_FOLDER", default=str(DEFAULT_INPUT_FOLDER))
    output_file = config("OUTPUT_FILE", default=str(DEFAULT_OUTPUT_FILE))
    language = config("OCR_LANGUAGE", default="python")
    ollama_url = config("OLLAMA_URL", default="http://localhost:11434/api/generate")
    ollama_model = config("OLLAMA_MODEL", default="llama3")
    tesseract_cmd = config("TESSERACT_CMD", default="")

    converter = ImageToCodeConverter(
        input_folder,
        output_file,
        language,
        ollama_url,
        ollama_model,
        tesseract_cmd or None,
    )
    converter.process()