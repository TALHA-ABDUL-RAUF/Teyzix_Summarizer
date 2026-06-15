# TEYZIX CORE — AI-Powered Document Summarization System

## 📖 Overview

TEYZIX CORE is an AI-powered document summarization platform designed to extract meaningful insights from large textual documents. The system processes PDF and TXT files, applies Natural Language Processing (NLP) techniques, and generates concise extractive summaries while preserving the original context and readability of the document.

The project was developed using Python, Streamlit, SpaCy, and PyPDF, combining efficient text processing with an interactive web-based interface.

---

## 🚀 Features

* 📄 Support for both PDF and TXT document formats
* 🧠 NLP-based text preprocessing using SpaCy
* 🔍 Stopword and punctuation removal
* 📊 Word frequency analysis and sentence scoring
* 📝 Automatic extractive summary generation
* 📈 Keyword density and document analytics
* 🎨 Interactive Streamlit user interface
* 💾 Export generated summaries instantly

---

## 🏗️ System Architecture

The application follows a modular architecture:

### `summarizer.py`

Core NLP processing engine responsible for:

* Document loading
* Text preprocessing
* Tokenization
* Frequency analysis
* Sentence scoring
* Summary generation

### `app.py`

Frontend application built with Streamlit providing:

* File upload functionality
* Summary visualization
* Analytics dashboard
* User interaction controls

---

## 📂 Project Structure

```text
TEYZIX_SUMMARIZER/
│
├── app.py
├── summarizer.py
├── README.md
├── requirements.txt
│
├── samples/
│   ├── sample.pdf
│   └── sample.txt
│
├── screenshots/
│   ├── dashboard.png
│   ├── upload.png
│   ├── summary.png
│   └── analytics.png
```

---

## 🛠️ Technologies Used

* Python 3.14.5
* Streamlit
* SpaCy
* PyPDF
* Natural Language Processing (NLP)

---

## ⚙️ Installation

Clone the repository:

```bash
git clone https://github.com/your-username/TEYZIX_SUMMARIZER.git
cd TEYZIX_SUMMARIZER
```

Create and activate a virtual environment:

```bash
# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Download the SpaCy language model:

```bash
python -m spacy download en_core_web_sm
```

---

## ▶️ Running the Application

Launch the Streamlit application:

```bash
streamlit run app.py
```

The application will open automatically in your browser.

---

## 📸 Screenshots

### Dashboard

![Dashboard](screenshots/dashboard.png)

### Document Upload

![Upload](screenshots/upload.png)

### Generated Summary

![Summary](screenshots/summary.png)

### Analytics Panel

![Analytics](screenshots/analytics.png)

---

## 📊 Workflow

1. Upload a PDF or TXT document.
2. Extract text from the document.
3. Preprocess text using SpaCy.
4. Calculate word frequencies.
5. Score sentences based on keyword importance.
6. Generate an extractive summary.
7. Display analytics and export results.

---

## 🎯 Future Improvements

* Support for DOCX files
* Abstractive summarization using Transformer models
* Multi-document summarization
* Keyword highlighting
* User authentication and cloud deployment

---

## 👨‍💻 Author

**Talha Abdul Rauf**

AI & Machine Learning Enthusiast | Agentic AI Learner | Python Developer
