# 🔍 Text Information Extractor

A robust and premium command-line tool built in Python to extract and standardize **Emails**, **Phone Numbers**, and **Dates** from raw text. This tool is designed to demonstrate key concepts of Python's `re` module—including `findall()`, `search()`, `sub()`, and capturing groups—while offering a gorgeous visual CLI.

---

## 🛠️ Features

*   **📧 Email Extraction**: Handles standard and complex subdomain email addresses, and automatically sanitizes them (lowercasing).
*   **📱 Phone Number Standardization**: Recognizes various phone formats (e.g. `(123) 456-7890`, `123-456-7890`, `+91 98765 43210`) and standardizes them using capture groups to `+CC (AAA) BBB-CCCC` or `(AAA) BBB-CCCC`.
*   **📅 Date Standardization**: Utilizes named capture groups and alternation to match multiple numeric & textual date formats in a single pass (ISO `YYYY-MM-DD`, US `MM/DD/YYYY`, UK/EU/IN `DD-MM-YYYY`, and textual dates like `15th June 2026` or `June 15, 2026`) and converts them to ISO standard `YYYY-MM-DD`.
*   **💻 Interactive CLI Mode**: A live terminal workspace featuring menus, color-coded visual representations, and side-by-side comparative views of raw text vs. standardized text.
*   **📂 File & Export Mode**: Process raw text files directly, export extracted properties to JSON files, or print the fully standardized text.
*   **🎓 Educational Explanations**: A built-in regex syntax and group guide accessible via the CLI.

---

## 📚 Concepts Covered

This project showcases core functionalities of Python's standard `re` module:

1.  **`re.findall(pattern, string)`**: Returns all non-overlapping matches of pattern in string as a list of strings. Used in the email extraction module where capture groups are not needed.
2.  **`re.finditer(pattern, string)`**: Returns an iterator over Match objects. Used in phone and date parsing to capture individual match positions and sub-group data.
3.  **`re.sub(pattern, replacement_callable_or_string, string)`**: Performs substitutions. We pass standardizing functions as callable arguments to `re.sub` to clean matches dynamically on the fly based on their matched capture groups.
4.  **Groups and Pattern Matching**: 
    *   *Positional Groups*: Used in the phone regex (e.g., `group(1)` country code, `group(2)` area code) to reconstruct formatted output.
    *   *Named Groups*: Used in the combined date regex (e.g., `(?P<iso_y>\d{4})`) to clearly identify and route matching sub-components.
    *   *Alternation*: Used in the date regex (`pattern1|pattern2|pattern3`) to match different date formats linearly without overlaps.

---

## ⚙️ Setup and Installation

### 1. Prerequisites
Ensure you have **Python 3.8+** installed.

### 2. Install Dependencies
Install the required dependencies (primarily `rich` for formatting and `pytest` for testing):
```bash
pip install -r requirements.txt
```

---

## 🚀 Usage Guide

### 1. Run Interactive Mode
To start the interactive console menu:
```bash
python extractor.py
```

### 2. Process a File & Output to Console
To extract and display structure from an existing file:
```bash
python extractor.py sample.txt
```

### 3. Clean and Standardize Text
To output the fully cleaned and standardized version of a file directly:
```bash
python extractor.py sample.txt --clean
```

### 4. Export Extracted Info to JSON
To extract data and save the structure as a JSON file:
```bash
python extractor.py sample.txt --output results.json
```

### 5. View Regex Explanations
To view details about the underlying regex patterns and capture groups directly in your terminal:
```bash
python extractor.py --explain
```

---

## 🔬 Regex Explanations

Here are the exact regular expressions utilized under the hood:

### 1. Emails
```regex
\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*\.[a-zA-Z]{2,}\b
```
*   `\b` prevents matching partial elements.
*   `[a-zA-Z0-9._%+-]+` matches the username.
*   `@[a-zA-Z0-9-]+` matches the domain name.
*   `(?:\.[a-zA-Z0-9-]+)*` prevents consecutive dots while supporting nested subdomains.
*   `\.[a-zA-Z]{2,}` matches the top-level extension.

### 2. Phone Numbers (Grouping)
```regex
(?:\+(\d{1,4})[\s.-]?)?\(?(\d{3})\)?[\s.-]?(\d{3})[\s.-]?(\d{4})\b
```
*   **Group 1** `(\d{1,4})`: Captured country code digits.
*   **Group 2** `(\d{3})`: Area code digits.
*   **Group 3** `(\d{3})`: Exchange code.
*   **Group 4** `(\d{4})`: Subscriber line number.

### 3. Dates (Combined Alternation & Named Groups)
```regex
(?P<iso>\b(?P<iso_y>\d{4})[-/.](?P<iso_m>\d{1,2})[-/.](?P<iso_d>\d{1,2})\b)|(?P<us>\b(?P<us_m>\d{1,2})[-/.](?P<us_d>\d{1,2})[-/.](?P<us_y>\d{4})\b)|(?P<text1>\b(?P<t1_d>\d{1,2})(?:st|nd|rd|th)?\s+(?P<t1_m>Jan(?:uary)?|...)\s+(?P<t1_y>\d{4})\b)|(?P<text2>\b(?P<t2_m>Jan(?:uary)?|...)\s+(?P<t2_d>\d{1,2})(?:st|nd|rd|th)?,?\s+(?P<t2_y>\d{4})\b)
```
*   **iso**: Matches `YYYY-MM-DD` styles.
*   **us**: Matches `MM/DD/YYYY` or `DD-MM-YYYY` formats (heurstics verify range values to correctly map day vs. month).
*   **text1**: Matches British/EU string layouts like `25th June 2026`.
*   **text2**: Matches US string layouts like `June 25, 2026`.

---

## 🧪 Testing

To run the unit tests:
```bash
python -m pytest
```
All tests verify edge cases, formatting rules, named group matching, and substitution behavior.
