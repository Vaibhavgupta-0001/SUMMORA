
"""
SUMMORA - Extractive Summarisation Engine

This engine selects important sentences from the original text.
It does not rewrite or paraphrase those sentences.
"""

import re
import math
from collections import Counter

# Common words that carry little meaning for sentence ranking.
STOP_WORDS = {
    "a", "an", "the", "is", "am", "are", "was", "were",
    "be", "been", "being", "to", "of", "in", "on", "at",
    "for", "from", "by", "with", "about", "as", "and",
    "or", "but", "if", "then", "than", "so", "it", "its",
    "this", "that", "these", "those", "he", "she", "they",
    "we", "you", "i", "me", "him", "her", "them", "us",
    "my", "your", "our", "their", "his", "hers",
    "what", "which", "who", "whom", "when", "where",
    "why", "how", "can", "could", "will", "would",
    "shall", "should", "may", "might", "must", "do",
    "does", "did", "have", "has", "had", "not",
    "no", "yes", "also", "very", "there", "here"
}

def split_sentences(text):
    """Divide input text into individual sentences."""

    text = re.sub(r"\s+", " ", text.strip())

    if not text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", text)

    return [sentence.strip() for sentence in sentences if sentence.strip()]

def tokenize(sentence):
    """Convert a sentence into useful lowercase words."""

    words = re.findall(r"\b[a-zA-Z0-9]+\b", sentence.lower())

    return [
        word for word in words
        if word not in STOP_WORDS and len(word) > 1
    ]

def cosine_similarity(vector_a, vector_b):
    """Calculate similarity between two word-frequency vectors."""

    common_words = set(vector_a) & set(vector_b)

    dot_product = sum(
        vector_a[word] * vector_b[word]
        for word in common_words
    )

    magnitude_a = math.sqrt(sum(value ** 2 for value in vector_a.values()))
    magnitude_b = math.sqrt(sum(value ** 2 for value in vector_b.values()))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0.0

    return dot_product / (magnitude_a * magnitude_b)

def calculate_sentence_scores(sentences):
    """Rank sentences using a TextRank-style algorithm."""

    word_vectors = [
        Counter(tokenize(sentence))
        for sentence in sentences
    ]

    sentence_count = len(sentences)

    if sentence_count == 1:
        return [1.0]

    # Build a similarity graph between sentences.
    similarity_matrix = [
        [0.0] * sentence_count
        for _ in range(sentence_count)
    ]

    for i in range(sentence_count):
        for j in range(sentence_count):

            if i != j:
                similarity_matrix[i][j] = cosine_similarity(
                    word_vectors[i],
                    word_vectors[j]
                )

    # Initialise all sentence scores equally.
    scores = [1.0] * sentence_count

    damping_factor = 0.85
    iterations = 30

    # Iteratively calculate TextRank scores.
    for _ in range(iterations):

        new_scores = [1.0 - damping_factor] * sentence_count

        for i in range(sentence_count):

            for j in range(sentence_count):

                if i == j:
                    continue

                outgoing_total = sum(similarity_matrix[j])

                if outgoing_total > 0:
                    new_scores[i] += (
                        damping_factor
                        * similarity_matrix[j][i]
                        * scores[j]
                        / outgoing_total
                    )

        scores = new_scores

    return scores

def summarize_extractive(text, length="medium"):
    """
    Generate an extractive summary.

    Parameters:
        text: Original text supplied by the user.
        length: short, medium, or detailed.

    Returns:
        A string containing selected original sentences.
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Please provide some text to summarise.")

    if length not in {"short", "medium", "detailed"}:
        raise ValueError("Invalid summary length.")

    words = text.split()

    if len(words) > 1000:
        raise ValueError("Text cannot exceed 1,000 words.")

    sentences = split_sentences(text)

    if not sentences:
        raise ValueError("No readable sentences were found.")

    if len(sentences) == 1:
        return sentences[0]

    # Decide how many sentences to select.
    length_ratios = {
        "short": 0.20,
        "medium": 0.35,
        "detailed": 0.50
    }

    selected_count = max(
        1,
        math.ceil(len(sentences) * length_ratios[length])
    )

    selected_count = min(selected_count, len(sentences))

    # Calculate importance scores.
    scores = calculate_sentence_scores(sentences)

    # Select the highest-scoring sentences.
    ranked_indices = sorted(
        range(len(sentences)),
        key=lambda index: scores[index],
        reverse=True
    )

    selected_indices = sorted(ranked_indices[:selected_count])

    # Preserve the original order and wording.
    summary = " ".join(
        sentences[index]
        for index in selected_indices
    )

    return summary
