# 🔧 Other Utilities

Miscellaneous Python utilities that don't fit neatly into the other categories.

---

## Scripts

| File | Description |
|------|-------------|
| `Markdown_to_Docx.py` | Converts a Markdown (`.md`) text file into a formatted Word document (`.docx`). Useful for turning notes or documentation written in Markdown into a shareable Word file. |
| `PDF_Chapter_Splitter.py` | Splits a PDF file into individual chapters or sections. Provide the input PDF and define the page ranges for each chapter — outputs separate PDF files for each. |
| `organize_scripts.py` | Utility for organising Python script files into folders by category. Can be adapted to auto-sort files based on naming conventions. |

---

## How to Run

```bash
python Markdown_to_Docx.py
```

Edit the input/output file path variables at the top of each script before running.

---

## Dependencies

```bash
pip install python-docx PyPDF2 markdown
```
