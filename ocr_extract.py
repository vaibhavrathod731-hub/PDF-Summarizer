"""
ocr_extract.py
Extracts text from scanned/image-based PDFs using Tesseract OCR,
then runs the summarizer on the extracted text.

Usage:
    python ocr_extract.py sample_pdfs\notes.pdf
    python ocr_extract.py sample_pdfs\notes.pdf --sentences 7 --wordcloud
"""

import sys
import os
import argparse
import pytesseract
from pdf2image import convert_from_path

# ── Path configuration ─────────────────────────────────────────────────────
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
POPPLER_PATH = r"C:\poppler-26.02.0\Library\bin"

# ── Import project modules ─────────────────────────────────────────────────
from summarizer import summarize
from visualizer import generate_wordcloud

try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
except ImportError:
    class _Fake:
        def __getattr__(self, _): return ""
    Fore = Style = _Fake()


def extract_text_ocr(pdf_path: str) -> str:
    """Convert each PDF page to image and run Tesseract OCR on it."""
    print(f"{Fore.CYAN}  Converting PDF pages to images...{Style.RESET_ALL}")
    images = convert_from_path(pdf_path, dpi=300, poppler_path=POPPLER_PATH)
    print(f"  Found {len(images)} page(s). Running OCR...")

    full_text = []
    for i, image in enumerate(images, 1):
        print(f"  OCR on page {i}/{len(images)}...", end="\r")
        text = pytesseract.image_to_string(image, lang="eng")
        full_text.append(text)

    print(f"\n{Fore.GREEN}  OCR complete!{Style.RESET_ALL}              ")
    return "\n".join(full_text)


def main():
    parser = argparse.ArgumentParser(
        prog="ocr-summarizer",
        description="Summarize scanned PDFs using OCR + NLP"
    )
    parser.add_argument("pdf", help="Path to scanned PDF file")
    parser.add_argument("-s", "--sentences", type=int, default=7,
                        help="Number of bullet points (default: 7)")
    parser.add_argument("-w", "--wordcloud", action="store_true",
                        help="Generate word cloud PNG")
    parser.add_argument("-o", "--output", type=str, default=None,
                        help="Save extracted text to .txt file")
    args = parser.parse_args()

    if not os.path.exists(args.pdf):
        print(f"{Fore.RED}  Error: File not found → {args.pdf}{Style.RESET_ALL}")
        sys.exit(1)

    filename = os.path.basename(args.pdf)

    print(f"\n{Fore.CYAN}{'═' * 60}")
    print(f"   PDF OCR Summarizer  |  Scanned PDF Support")
    print(f"{'═' * 60}{Style.RESET_ALL}")
    print(f"\n  Processing: {filename}\n")

    # ── Step 1: OCR ──
    raw_text = extract_text_ocr(args.pdf)

    if not raw_text.strip():
        print(f"{Fore.RED}  OCR returned no text. Try a higher DPI or check the PDF.{Style.RESET_ALL}")
        sys.exit(1)

    # ── Step 2: Save raw text if requested ──
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(raw_text)
        print(f"  Raw text saved → {Fore.YELLOW}{args.output}{Style.RESET_ALL}")

    # ── Step 3: Summarize ──
    print(f"{Fore.CYAN}  Running NLP summarization...{Style.RESET_ALL}")
    result = summarize(raw_text, num_sentences=args.sentences)

    # ── Step 4: Word cloud ──
    if args.wordcloud:
        wc_path = os.path.splitext(args.pdf)[0] + "_wordcloud.png"
        print(f"{Fore.CYAN}  Generating word cloud...{Style.RESET_ALL}")
        generate_wordcloud(raw_text, output_path=wc_path)
        print(f"  Word cloud saved → {Fore.YELLOW}{wc_path}{Style.RESET_ALL}")

    # ── Display results ──
    print(f"\n{Fore.YELLOW}  Document Stats{Style.RESET_ALL}")
    print(f"  Words     : {result['word_count']:,}")
    print(f"  Sentences : {result['sentence_count']:,}")

    print(f"\n{Fore.YELLOW}  Summary ({args.sentences} key points){Style.RESET_ALL}")
    for sentence in result["bullets"]:
        print(f"{Fore.GREEN}  •  {Style.RESET_ALL}{sentence}")

    if result["top_keywords"]:
        print(f"\n{Fore.YELLOW}  Top Keywords{Style.RESET_ALL}")
        print("  " + "  ".join(f"{Fore.MAGENTA}[{kw}]{Style.RESET_ALL}" for kw in result["top_keywords"]))

    print(f"\n{Fore.CYAN}{'═' * 60}{Style.RESET_ALL}\n")


if __name__ == "__main__":
    main()
