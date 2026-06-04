"""
visualizer.py
Generates a word cloud image from extracted text.
"""

import os
import matplotlib.pyplot as plt
from wordcloud import WordCloud
from nltk.corpus import stopwords


def generate_wordcloud(text: str, output_path: str = "wordcloud.png") -> str:
    """
    Generate a word cloud image and save it to disk.

    Args:
        text: Raw or cleaned text.
        output_path: Where to save the PNG.

    Returns:
        Path to the saved image.
    """
    stop_words = set(stopwords.words("english"))

    wc = WordCloud(
        width=800,
        height=400,
        background_color="white",
        stopwords=stop_words,
        max_words=80,
        colormap="viridis",
        collocations=False,
    )
    wc.generate(text)

    plt.figure(figsize=(12, 6))
    plt.imshow(wc, interpolation="bilinear")
    plt.axis("off")
    plt.tight_layout(pad=0)
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()

    return output_path
