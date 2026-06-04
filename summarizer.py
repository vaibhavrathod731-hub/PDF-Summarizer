"""
summarizer.py
Core NLP summarization engine — frequency-based extractive summarization.
"""

import heapq
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize
from collections import defaultdict

# Download required NLTK data silently
for pkg in ["punkt", "punkt_tab", "stopwords"]:
    try:
        nltk.download(pkg, quiet=True)
    except Exception:
        pass


def clean_text(text: str) -> str:
    """Remove noise from extracted PDF text."""
    # Remove excessive whitespace and newlines
    text = re.sub(r"\s+", " ", text)
    # Remove page numbers like "Page 1 of 10" or lone digits on a line
    text = re.sub(r"\bPage\s+\d+\s+(of\s+\d+)?\b", "", text, flags=re.IGNORECASE)
    # Remove URLs
    text = re.sub(r"http\S+|www\.\S+", "", text)
    # Remove non-ASCII characters
    text = re.sub(r"[^\x00-\x7F]+", " ", text)
    return text.strip()


def compute_word_frequencies(text: str) -> dict:
    """
    Build a word frequency table.
    Steps:
      1. Tokenize into words
      2. Lowercase
      3. Remove stopwords and punctuation
      4. Normalize frequencies to range [0, 1]
    """
    stop_words = set(stopwords.words("english"))
    words = word_tokenize(text.lower())

    freq_table = defaultdict(int)
    for word in words:
        if word.isalpha() and word not in stop_words:
            freq_table[word] += 1

    if not freq_table:
        return {}

    # Normalize: divide every count by the max frequency
    max_freq = max(freq_table.values())
    for word in freq_table:
        freq_table[word] /= max_freq

    return dict(freq_table)


def score_sentences(sentences: list, freq_table: dict) -> dict:
    """
    Score each sentence by summing the normalized frequencies
    of its constituent words.
    """
    sentence_scores = {}
    for sentence in sentences:
        words = word_tokenize(sentence.lower())
        word_count = len([w for w in words if w.isalpha()])
        if word_count == 0:
            continue
        score = sum(freq_table.get(word, 0) for word in words if word.isalpha())
        # Normalize by sentence length to avoid bias toward long sentences
        sentence_scores[sentence] = score / word_count
    return sentence_scores


def summarize(text: str, num_sentences: int = 5) -> dict:
    """
    Main summarization function.

    Args:
        text: Raw text extracted from a PDF.
        num_sentences: Number of bullet points to return.

    Returns:
        dict with keys:
          - 'bullets': list of summary sentences (in document order)
          - 'word_count': total words in original text
          - 'sentence_count': total sentences in original text
          - 'top_keywords': list of top 10 keywords by frequency
    """
    text = clean_text(text)
    if not text:
        return {"bullets": [], "word_count": 0, "sentence_count": 0, "top_keywords": []}

    sentences = sent_tokenize(text)
    # Filter out very short sentences (likely noise)
    sentences = [s.strip() for s in sentences if len(s.split()) > 4]

    if len(sentences) == 0:
        return {"bullets": [], "word_count": 0, "sentence_count": 0, "top_keywords": []}

    freq_table = compute_word_frequencies(text)
    if not freq_table:
        return {"bullets": [], "word_count": 0, "sentence_count": 0, "top_keywords": []}

    scores = score_sentences(sentences, freq_table)

    # Clamp num_sentences to available sentences
    k = min(num_sentences, len(scores))
    top_sentences = heapq.nlargest(k, scores, key=scores.get)

    # Restore document order for readable output
    ordered = [s for s in sentences if s in top_sentences]

    # Top keywords
    top_keywords = heapq.nlargest(10, freq_table, key=freq_table.get)

    words = word_tokenize(text)
    word_count = len([w for w in words if w.isalpha()])

    return {
        "bullets": ordered,
        "word_count": word_count,
        "sentence_count": len(sentences),
        "top_keywords": top_keywords,
    }
