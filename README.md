# Smart Resume & Job Matcher

A Streamlit web app that parses PDF resumes using PyMuPDF, matches required skills against job descriptions, shows a circular compatibility score, highlights keyword search snippets, exports reports as CSV, and logs match history in SQLite.

## Tech Stack
- Python
- Streamlit
- PyMuPDF (`fitz`)
- SQLite

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
