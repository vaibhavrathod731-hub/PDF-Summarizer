#!/usr/bin/env python3
"""
main.py
PDF Text Summarizer — CLI entry point.

Usage:
    python main.py document.pdf
    python main.py document.pdf --sentences 7
    python main.py document.pdf --sentences 5 --wordcloud
    python main.py document.pdf --output summary.txt
    python main.py *.pdf --sentences 5            # batch mode
"""

import argparse
import os
import sys
import time

try:
    from colorama import Fore, Style, init as colorama_init
    colorama_init(autoreset=True)
    HAS_COLOR = True
except ImportError:
    HAS_COLOR = False
    class _Fake:
        def __getattr__(self, _):
            return ""
    Fore = Style = _Fake()

from pdf_reader import extract_text
from summarizer import summarize
from visualizer import generate_wordcloud


# ── Helpers ────────────────────────────────────────────────────────────────

def print_header(text: str):
    width = 60
    print(f"\n{Fore.CYAN}{'─' * width}")
    print(f"  {text}")
    print(f"{'─' * width}{Style.RESET_ALL}")


def print_bullet(i: int, sentence: str):
    prefix = f"{Fore.GREEN}  •  {Style.RESET_ALL}"
    # Wrap long sentences neatly at ~80 chars
    words = sentence.split()
    line, lines = [], []
    for word in words:
        if len(" ".join(line + [word])) > 76:
            lines.append(" ".join(line))
            line = [word]
        else:
            line.append(word)
    if line:
        lines.append(" ".join(line))

    print(f"{prefix}{lines[0]}")
    for extra in lines[1:]:
        print(f"       {extra}")


def print_keywords(keywords: list):
    print(f"\n{Fore.YELLOW}  Top Keywords:{Style.RESET_ALL}")
    tags = "  " + "  ".join(
        f"{Fore.MAGENTA}[{kw}]{Style.RESET_ALL}" for kw in keywords
    )
    print(tags)


def write_output(path: str, pdf_name: str, result: dict, metadata: dict):
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"PDF SUMMARY REPORT\n{'=' * 50}\n")
        f.write(f"File   : {pdf_name}\n")
        f.write(f"Title  : {metadata.get('title', 'N/A')}\n")
        f.write(f"Author : {metadata.get('author', 'N/A')}\n")
        f.write(f"Pages  : {metadata.get('pages', 'N/A')}\n")
        f.write(f"Words  : {result['word_count']:,}\n")
        f.write(f"{'=' * 50}\n\n")

        f.write("SUMMARY\n-------\n")
        for sentence in result["bullets"]:
            f.write(f"• {sentence}\n\n")

        f.write("\nTOP KEYWORDS\n------------\n")
        f.write(", ".join(result["top_keywords"]) + "\n")


# ── Core processor ─────────────────────────────────────────────────────────

def process_pdf(pdf_path: str, num_sentences: int, show_wordcloud: bool, output_file: str | None):
    """Process a single PDF and display results."""
    if not os.path.exists(pdf_path):
        print(f"{Fore.RED}  Error: File not found → {pdf_path}{Style.RESET_ALL}")
        return

    filename = os.path.basename(pdf_path)
    print_header(f"Processing: {filename}")

    # ── Step 1: Extract text ──
    print(f"{Fore.CYAN}  [1/3] Extracting text...{Style.RESET_ALL}", end="", flush=True)
    t0 = time.time()
    try:
        raw_text, metadata = extract_text(pdf_path)
    except Exception as e:
        print(f"\n{Fore.RED}  Failed to read PDF: {e}{Style.RESET_ALL}")
        return

    if not raw_text.strip():
        print(f"\n{Fore.RED}  No readable text found. The PDF may be scanned/image-based.{Style.RESET_ALL}")
        return

    print(f" done ({time.time() - t0:.1f}s)")

    # ── Step 2: Summarize ──
    print(f"{Fore.CYAN}  [2/3] Running NLP analysis...{Style.RESET_ALL}", end="", flush=True)
    t1 = time.time()
    result = summarize(raw_text, num_sentences=num_sentences)
    print(f" done ({time.time() - t1:.1f}s)")

    # ── Step 3: Word cloud ──
    if show_wordcloud:
        wc_path = os.path.splitext(pdf_path)[0] + "_wordcloud.png"
        print(f"{Fore.CYAN}  [3/3] Generating word cloud...{Style.RESET_ALL}", end="", flush=True)
        t2 = time.time()
        generate_wordcloud(raw_text, output_path=wc_path)
        print(f" done ({time.time() - t2:.1f}s)")
        print(f"  Word cloud saved → {Fore.YELLOW}{wc_path}{Style.RESET_ALL}")
    else:
        print(f"{Fore.CYAN}  [3/3] Skipped word cloud (use --wordcloud to enable){Style.RESET_ALL}")

    # ── Display metadata ──
    print(f"\n{Fore.YELLOW}  Document Info{Style.RESET_ALL}")
    print(f"  {'Title  '} : {metadata.get('title', 'N/A')}")
    print(f"  {'Author '} : {metadata.get('author', 'N/A')}")
    print(f"  {'Pages  '} : {metadata.get('pages', 0)}")
    print(f"  {'Words  '} : {result['word_count']:,}")
    print(f"  {'Sentences'}: {result['sentence_count']:,}")

    # ── Display summary ──
    print(f"\n{Fore.YELLOW}  Summary ({num_sentences} key points){Style.RESET_ALL}")
    if result["bullets"]:
        for i, sentence in enumerate(result["bullets"], 1):
            print_bullet(i, sentence)
    else:
        print(f"  {Fore.RED}Could not extract meaningful summary.{Style.RESET_ALL}")

    # ── Display keywords ──
    if result["top_keywords"]:
        print_keywords(result["top_keywords"])

    # ── Save output if requested ──
    if output_file:
        write_output(output_file, filename, result, metadata)
        print(f"\n  Summary saved → {Fore.YELLOW}{output_file}{Style.RESET_ALL}")


# ── CLI setup ──────────────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdf-summarizer",
        description="📄 PDF Text Summarizer — frequency-based NLP extraction",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py report.pdf
  python main.py report.pdf --sentences 7 --wordcloud
  python main.py report.pdf --output summary.txt
  python main.py *.pdf --sentences 5
        """,
    )
    parser.add_argument("pdfs", nargs="+", metavar="PDF", help="PDF file(s) to summarize")
    parser.add_argument(
        "-s", "--sentences",
        type=int,
        default=5,
        metavar="N",
        help="Number of bullet-point sentences in summary (default: 5)",
    )
    parser.add_argument(
        "-w", "--wordcloud",
        action="store_true",
        help="Generate a word cloud PNG alongside the summary",
    )
    parser.add_argument(
        "-o", "--output",
        type=str,
        default=None,
        metavar="FILE",
        help="Save summary to a .txt file",
    )
    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.sentences < 1:
        parser.error("--sentences must be at least 1")

    print(f"\n{Fore.CYAN}{'═' * 60}")
    print(f"   PDF Text Summarizer  |  NLP Frequency-Based Extraction")
    print(f"{'═' * 60}{Style.RESET_ALL}")

    for pdf_path in args.pdfs:
        # If output is given but multiple PDFs, auto-name per file
        out = args.output
        if out and len(args.pdfs) > 1:
            base = os.path.splitext(os.path.basename(pdf_path))[0]
            out = f"{base}_summary.txt"
        process_pdf(pdf_path, args.sentences, args.wordcloud, out)

    print(f"\n{Fore.CYAN}{'═' * 60}{Style.RESET_ALL}\n")


if __name__ == "__main__":
    main()
