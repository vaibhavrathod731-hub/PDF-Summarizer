# 📄 PDF Text Summarizer

A command-line tool that reads any PDF and produces a clean **bullet-point summary** using **frequency-based extractive NLP** — no internet required, no AI API needed.

Built with Python, NLTK, and pypdf.

---

## ✨ Features

- **Extractive summarization** using word frequency scoring (TF-style)
- **Bullet-point output** — N key sentences ranked by relevance
- **Word cloud generation** saved as a PNG image
- **Metadata extraction** — title, author, page count
- **Batch mode** — summarize multiple PDFs at once
- **Save to `.txt`** for offline reference
- **Colorized terminal output** for readability

---

## 🧠 How It Works

```
PDF File
   │
   ▼
[pypdf]  ──── Extract raw text ────────────────────┐
                                                   │
[NLTK]   ──── Sentence tokenization                │
         ──── Word tokenization + stopword removal  │
         ──── Build word frequency table           │
                                                   ▼
[heapq]  ──── Score each sentence by word freqs   │
         ──── Pick top-N highest scoring sentences │
                                                   ▼
                     Bullet-point Summary
```

**Sentence scoring formula:**

```
score(S) = Σ freq(word) for each word in S
           ─────────────────────────────────
                     |words in S|
```

Dividing by sentence length avoids bias toward longer sentences.

---

## 🚀 Installation

```bash
git clone https://github.com/YOUR_USERNAME/pdf-summarizer.git
cd pdf-summarizer

pip install -r requirements.txt

# Download NLTK data (one-time setup)
python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords')"
```

---

## 🖥️ Usage

```bash
# Basic usage — 5 bullet points
python main.py document.pdf

# Custom number of sentences
python main.py document.pdf --sentences 7

# Generate word cloud PNG
python main.py document.pdf --sentences 5 --wordcloud

# Save summary to text file
python main.py document.pdf --output summary.txt

# Batch mode — summarize multiple PDFs
python main.py file1.pdf file2.pdf file3.pdf --sentences 5
```

### All options

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--sentences N` | `-s N` | `5` | Number of bullet points |
| `--wordcloud` | `-w` | off | Save a word cloud PNG |
| `--output FILE` | `-o FILE` | none | Save summary to `.txt` |

---

## 📦 Project Structure

```
pdf-summarizer/
│
├── main.py          # CLI entry point — argument parsing, display
├── summarizer.py    # Core NLP: frequency scoring, sentence ranking
├── pdf_reader.py    # PDF text + metadata extraction via pypdf
├── visualizer.py    # Word cloud generation via wordcloud + matplotlib
├── requirements.txt
└── sample_pdfs/     # Test PDFs (add your own here)
```

---

## 🛠️ Tech Stack

| Library | Purpose |
|---------|---------|
| `pypdf` | PDF text and metadata extraction |
| `nltk` | Sentence/word tokenization, stopword removal |
| `heapq` | Efficient top-N sentence selection |
| `wordcloud` | Word cloud image generation |
| `matplotlib` | Saving word cloud as PNG |
| `colorama` | Colorized terminal output |

---

## 📸 Sample Output

```
════════════════════════════════════════════════════════════
   PDF Text Summarizer  |  NLP Frequency-Based Extraction
════════════════════════════════════════════════════════════

  Processing: research_paper.pdf
  [1/3] Extracting text... done (0.0s)
  [2/3] Running NLP analysis... done (0.1s)
  [3/3] Generating word cloud... done (0.8s)

  Document Info
  Title   : Deep Learning Survey
  Author  : Jane Doe
  Pages   : 12
  Words   : 4,231
  Sentences: 187

  Summary (5 key points)
  •  Deep learning has revolutionized computer vision and natural language processing.
  •  Convolutional neural networks achieve state-of-the-art results on image classification benchmarks.
  •  Transfer learning enables models trained on large datasets to be fine-tuned for specific tasks.
  •  Attention mechanisms have become a foundational component of modern NLP architectures.
  •  Future research directions include explainability, robustness, and energy efficiency.

  Top Keywords:
  [learning]  [deep]  [model]  [neural]  [training]  [data]  [network]  [classification]  [accuracy]  [features]
```

---

## 🔮 Possible Extensions

- [ ] Streamlit web UI — drag-and-drop PDF upload
- [ ] TF-IDF weighting instead of raw frequency
- [ ] Language detection and multilingual support
- [ ] Export summary to PDF using reportlab
- [ ] Sentence clustering to reduce redundancy

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

> **Made by Vaibhav** | B.Tech CSE | RTMNU Nagpur
