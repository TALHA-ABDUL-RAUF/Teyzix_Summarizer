"""
summarizer.py
Extractive Text Summarizer (TXT/PDF) using spaCy.

Modules:
    1. Input & Preprocessing
    2. Word Frequency Analysis
    3. Sentence Scoring & Ranking
    4. Summary Generation & Output
    5. Analytics
    6. File Handling (Read/Write, TXT/PDF)
"""

import os
import spacy
from collections import Counter
from pypdf import PdfReader

# Load spaCy's small English pipeline once at startup.
nlp = spacy.load("en_core_web_sm")


# ---------------------------------------------------------------------------
# MODULE 1 & 6: INPUT / FILE HANDLING
# ---------------------------------------------------------------------------

def load_text_file(file_path):
    """
    Safely opens and reads a .txt file.

    Returns:
        str: File content, or None if an error occurred.
    """
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            if not content.strip():
                print(f"Error: The file '{file_path}' is empty.")
                return None
            return content
    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
        return None
    except IOError as e:
        print(f"Error: Could not read the file '{file_path}'. Details: {e}")
        return None
    except UnicodeDecodeError as e:
        print(f"Error: The file '{file_path}' is not valid UTF-8 text. Details: {e}")
        return None


def load_pdf_file(file_path):
    """
    Extracts text from a PDF file using pypdf.

    Iterates through every page, extracts text, and concatenates it into
    a single cleaned string. Handles missing files, corrupted/encrypted
    PDFs, and pages that fail to extract text individually.

    Returns:
        str: Extracted text, or None if an error occurred / no text found.
    """
    try:
        reader = PdfReader(file_path)
    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
        return None
    except Exception as e:
        # pypdf raises various exceptions (PdfReadError, etc.) for
        # corrupted or malformed PDF files. Catch broadly here since
        # the goal is to fail gracefully, not crash.
        print(f"Error: '{file_path}' could not be opened as a PDF. Details: {e}")
        return None

    # Some PDFs are encrypted. Attempt a blank-password decrypt; if that
    # fails, we can't safely extract text.
    if reader.is_encrypted:
        try:
            reader.decrypt("")
        except Exception:
            print(f"Error: '{file_path}' is encrypted and could not be decrypted.")
            return None

    extracted_pages = []
    for page_num, page in enumerate(reader.pages, start=1):
        try:
            page_text = page.extract_text()
            if page_text:
                extracted_pages.append(page_text)
        except Exception as e:
            # If one page fails to decode, skip it but keep going —
            # a single bad page shouldn't kill the whole extraction.
            print(f"Warning: Could not extract text from page {page_num}. Details: {e}")
            continue

    full_text = "\n".join(extracted_pages)

    if not full_text.strip():
        print(f"Error: No extractable text found in '{file_path}'. "
              f"It may be a scanned/image-based PDF with no embedded text.")
        return None

    # Basic cleanup: collapse repeated whitespace/newlines that often
    # result from PDF text extraction artifacts.
    cleaned_text = " ".join(full_text.split())
    return cleaned_text


def load_document(file_path):
    """
    Routes a file path to the appropriate loader based on its extension.

    Supports: .txt, .pdf

    Returns:
        str: Loaded text, or None if the file couldn't be loaded or
             the extension is unsupported.
    """
    if not os.path.exists(file_path):
        print(f"Error: The file '{file_path}' does not exist.")
        return None

    _, ext = os.path.splitext(file_path)
    ext = ext.lower()

    if ext == ".txt":
        return load_text_file(file_path)
    elif ext == ".pdf":
        return load_pdf_file(file_path)
    else:
        print(f"Error: Unsupported file type '{ext}'. Please provide a .txt or .pdf file.")
        return None


def save_summary_to_file(summary_text, output_path):
    """
    Writes the summary text to a .txt file.
    Returns True on success, False on failure.
    """
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(summary_text)
        print(f"Summary successfully saved to '{output_path}'.")
        return True
    except IOError as e:
        print(f"Error: Could not write to file '{output_path}'. Details: {e}")
        return False


# ---------------------------------------------------------------------------
# MODULE 1: PREPROCESSING
# ---------------------------------------------------------------------------

def preprocess_text(raw_text):
    """
    Runs the spaCy pipeline on raw_text.

    Returns:
        sentences (list of str): Sentence-segmented text (doc.sents).
        clean_tokens (list of str): Lowercased tokens, excluding
                                     stopwords and punctuation.
    """
    doc = nlp(raw_text)

    sentences = [sent.text.strip() for sent in doc.sents if sent.text.strip()]

    clean_tokens = [
        token.text.lower()
        for token in doc
        if not token.is_stop and not token.is_punct and not token.is_space
    ]

    return sentences, clean_tokens


# ---------------------------------------------------------------------------
# MODULE 3: SCORING & RANKING
# ---------------------------------------------------------------------------

def calculate_word_frequencies(clean_tokens):
    """Returns a dict mapping word -> frequency count."""
    return dict(Counter(clean_tokens))


def score_and_rank_sentences(sentences, word_frequencies):
    """
    Scores each sentence by summing the frequencies of its words.
    Returns a list of (sentence_text, score) tuples, sorted by score
    descending.
    """
    scored_sentences = []

    for sentence in sentences:
        sent_doc = nlp(sentence)
        score = 0
        for token in sent_doc:
            word = token.text.lower()
            if word in word_frequencies:
                score += word_frequencies[word]
        scored_sentences.append((sentence, score))

    scored_sentences.sort(key=lambda x: x[1], reverse=True)
    return scored_sentences


# ---------------------------------------------------------------------------
# MODULE 4: SUMMARY GENERATION
# ---------------------------------------------------------------------------

def generate_summary(sentences, ranked_sentences, num_sentences):
    """
    Selects the top `num_sentences` (by score) and reorders them to
    match their original position in `sentences`, so the summary
    reads in a natural, chronological flow.

    Returns:
        str: The final summary text.
    """
    num_sentences = max(1, min(num_sentences, len(sentences)))

    top_sentences_text = {s for s, _ in ranked_sentences[:num_sentences]}

    ordered_summary = [s for s in sentences if s in top_sentences_text]

    return " ".join(ordered_summary)


def calculate_summary_length(total_sentences, percentage):
    """
    Converts a summary size percentage into a sentence count.

    Args:
        total_sentences (int): Total number of sentences in the document.
        percentage (float): Desired summary size as a percentage (e.g., 20
                             for 20%).

    Returns:
        int: Number of sentences to include (minimum 1).
    """
    num_sentences = round(total_sentences * (percentage / 100))
    # Always include at least one sentence, even for very short
    # documents or very small percentages.
    return max(1, num_sentences)


# ---------------------------------------------------------------------------
# MODULE 5: ANALYTICS
# ---------------------------------------------------------------------------

def get_keyword_analytics(word_frequencies, total_tokens, top_n=5):
    """
    Builds an analytics report for the top N keywords, including both
    raw frequency counts and density (percentage of total tokens).

    Args:
        word_frequencies (dict): word -> count.
        total_tokens (int): Total number of clean tokens in the document
                             (used as the denominator for density).
        top_n (int): How many top keywords to report.

    Returns:
        list of tuple: (word, count, density_percentage)
    """
    if total_tokens == 0:
        return []

    top_keywords = Counter(word_frequencies).most_common(top_n)

    analytics = [
        (word, count, (count / total_tokens) * 100)
        for word, count in top_keywords
    ]
    return analytics


# ---------------------------------------------------------------------------
# MAIN PROGRAM / INTERACTIVE MENU
# ---------------------------------------------------------------------------

SAMPLE_TEXT = (
    "Natural language processing is a fascinating field of artificial "
    "intelligence. It combines linguistics and computer science to help "
    "machines understand human language. spaCy is a popular open-source "
    "library used for building NLP applications. Many developers use "
    "spaCy to build text summarizers, chatbots, and information extraction "
    "systems. Tokenization is one of the first steps in any NLP pipeline, "
    "as it breaks text into individual words or tokens. Understanding "
    "language is a core goal of artificial intelligence research. "
    "Extractive summarization works by selecting the most important "
    "sentences from a document rather than generating new text. "
    "This approach is simpler and faster than abstractive summarization, "
    "which requires deep learning models to generate new sentences. "
    "As NLP techniques continue to improve, applications such as "
    "summarization, translation, and sentiment analysis are becoming "
    "more accurate and widely used across industries."
)


def get_summary_percentage():
    """
    Prompts the user for a summary size percentage between 10 and 50.
    Re-prompts on invalid input. Returns a float.
    """
    while True:
        raw = input("Enter desired summary size as a percentage (10-50): ").strip()
        try:
            pct = float(raw)
        except ValueError:
            print("Please enter a valid number.")
            continue

        if pct < 10 or pct > 50:
            print("Please enter a value between 10 and 50.")
            continue

        return pct


def main():
    print("=== Extractive Text Summarizer ===\n")

    # --- Step 1: Get input source ---
    file_path = input(
        "Enter a path to a .txt or .pdf file, or type 'test' to use a sample text: "
    ).strip()

    if file_path.lower() == "test":
        raw_text = SAMPLE_TEXT
        print("\nUsing built-in sample text.\n")
    else:
        raw_text = load_document(file_path)
        if raw_text is None:
            print("Falling back to built-in sample text.\n")
            raw_text = SAMPLE_TEXT

    # --- Step 2: Preprocess ---
    sentences, clean_tokens = preprocess_text(raw_text)

    if not sentences or not clean_tokens:
        print("Error: No usable text content was found after preprocessing. Exiting.")
        return

    total_sentences = len(sentences)
    total_tokens = len(clean_tokens)

    # --- Step 3: Get summary size as a percentage ---
    percentage = get_summary_percentage()
    num_sentences = calculate_summary_length(total_sentences, percentage)

    print(f"\nDocument contains {total_sentences} sentence(s). "
          f"Summary will include {num_sentences} sentence(s) "
          f"(~{percentage:.0f}% of original).")

    # --- Step 4: Run scoring/ranking/summary pipeline ---
    word_frequencies = calculate_word_frequencies(clean_tokens)
    ranked_sentences = score_and_rank_sentences(sentences, word_frequencies)
    summary_text = generate_summary(sentences, ranked_sentences, num_sentences)

    # --- Step 5: Display results ---
    print("\n" + "=" * 50)
    print("ORIGINAL TEXT")
    print("=" * 50)
    print(raw_text.strip())

    print("\n" + "=" * 50)
    print("SUMMARIZED TEXT")
    print("=" * 50)
    print(summary_text)

    # --- Step 6: Analytics ---
    print("\n" + "=" * 50)
    print("ANALYTICS - TOP 5 KEYWORDS (Count / Density)")
    print("=" * 50)
    analytics = get_keyword_analytics(word_frequencies, total_tokens, top_n=5)
    for word, count, density in analytics:
        print(f"{word:<15} count: {count:<5} density: {density:.2f}%")

    # --- Step 7: Optional save to file ---
    print("\n" + "=" * 50)
    save_choice = input("Would you like to save the summary to a file? (y/n): ").strip().lower()

    if save_choice == "y":
        output_filename = input("Enter the output file name (e.g., summary.txt): ").strip()
        if not output_filename.lower().endswith(".txt"):
            output_filename += ".txt"
        save_summary_to_file(summary_text, output_filename)
    else:
        print("Summary not saved.")

    print("\nDone.")


if __name__ == "__main__":
    main()