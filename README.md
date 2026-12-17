# Lingua - Language Translation Platform

Lingua is a web-based language translation application developed using Python and Streamlit. It allows users to translate text between multiple languages, automatically detect the input language, and maintain a searchable translation history.

Developed as part of the CodeAlpha AI Internship.

## Features

- **Multi-language Translation:** Translate text between 22 supported languages.
- **Automatic Language Detection:** Detect the source language automatically.
- **Translation History:** Save translations permanently using SQLite.
- **Search and Filter:** Search saved translations and filter by source or target language.
- **History Management:** Delete individual translations or clear all history.
- **Download Translations:** Download translated text as a `.txt` file.
- **Translation Statistics:** View saved translation statistics.
- **Duplicate Request Protection:** Prevent repeated translation requests within a short time.
- **Automatic Retry:** Retry translation requests after temporary service failures.
- **Dark and Purple UI:** User-friendly interface with improved readability.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| deep-translator | Translation service integration |
| MyMemory Translation Service | Translation provider |
| langdetect | Automatic language detection |
| SQLite | Persistent translation history |
| HTML and CSS | UI customization |

## Supported Languages

English, Hindi, Marathi, French, German, Spanish, Japanese, Chinese, Arabic, Bengali, Gujarati, Tamil, Telugu, Kannada, Malayalam, Punjabi, Urdu, Russian, Italian, Portuguese, Korean, and Nepali.

## Project Structure

```text
CodeAlpha_LanguageTranslationTool/
|
|-- app.py
|-- assets.py
|-- database.py
|-- translation_service.py
|-- requirements.txt
|-- README.md
|-- .gitignore
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone 

No commits yet

Untracked files:
  (use "git add <file>..." to include in what will be committed)
        .gitignore
        README.md
        app.py
        assets.py
        database.py
        requirements.txt
        translation_service.py

nothing added to commit but untracked files present (use "git add" to track)
(venv) PS C:\Users\chanc\OneDrive\02_PROJECTS\CodeAlpha_LanguageTranslationTool> git add .
(venv) PS C:\Users\chanc\OneDrive\02_PROJECTS\CodeAlpha_LanguageTranslationTool> git status
On branch main

No commits yet

Changes to be committed:
  (use "git rm --cached <file>..." to unstage)
        new file:   .gitignore
        new file:   README.md
        new file:   app.py
        new file:   assets.py
        new file:   database.py
        new file:   requirements.txt
        new file:   translation_service.py

(venv) PS C:\Users\chanc\OneDrive\02_PROJECTS\CodeAlpha_LanguageTranslationTool> git commit -m "Initial commit: Lingua Language Translation Platform"
[main (root-commit) 8147998] Initial commit: Lingua Language Translation Platform
 7 files changed, 1381 insertions(+)
 create mode 100644 .gitignore
 create mode 100644 README.md
 create mode 100644 app.py
 create mode 100644 assets.py
 create mode 100644 database.py
 create mode 100644 requirements.txt
 create mode 100644 translation_service.py
(venv) PS C:\Users\chanc\OneDrive\02_PROJECTS\CodeAlpha_LanguageTranslationTool> git log --oneline
8147998 (HEAD -> main) Initial commit: Lingua Language Translation Platform
(venv) PS C:\Users\chanc\OneDrive\02_PROJECTS\CodeAlpha_LanguageTranslationTool> git remote add origin https://github.com/chanchalbisen2005/Lingua-Language-Translation-Platform.git
(venv) PS C:\Users\chanc\OneDrive\02_PROJECTS\CodeAlpha_LanguageTranslationTool> git push -u origin main
Enumerating objects: 9, done.
Counting objects: 100% (9/9), done.
Delta compression using up to 12 threads
Compressing objects: 100% (7/7), done.
Writing objects: 100% (9/9), 8.86 KiB | 1.48 MiB/s, done.
Total 9 (delta 0), reused 0 (delta 0), pack-reused 0 (from 0)
To https://github.com/chanchalbisen2005/Lingua-Language-Translation-Platform.git
 * [new branch]      main -> main
branch 'main' set up to track 'origin/main'.
(venv) PS C:\Users\chanc\OneDrive\02_PROJECTS\CodeAlpha_LanguageTranslationTool> 
```

### 2. Navigate to the Project Folder

```bash
cd CodeAlpha_LanguageTranslationTool
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

For Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at:

```text
http://localhost:8501
```

## How to Use

1. Open the Lingua application.
2. Select the source language or choose Auto Detect.
3. Select the target language.
4. Enter the text you want to translate.
5. Click the Translate Text button.
6. View and download your translation.
7. Access previous translations in the Translation History section.

## Screenshots

Add screenshots of your application here.

Recommended screenshots:

- Main application interface
- Language selection and translation panel
- Translation history
- Search and filter functionality

## Translation Service

Lingua uses the `deep-translator` Python library to connect to the MyMemory translation service.

Translation availability depends on the external service and its supported language pairs.

## Project Objective

The objective of this project is to develop a simple and user-friendly language translation platform that demonstrates Python programming, API integration, database management, automatic language detection, and web application development.

## Developer

**Chanchal Ankush Bisen**

B.Tech - Artificial Intelligence

Developed as part of the CodeAlpha AI Internship.
