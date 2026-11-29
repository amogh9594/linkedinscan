<<<<<<< HEAD
# linkedinscan
linkedinscan
=======
# Profile Worth

A Streamlit app that reads a resume, suggests profile details, and estimates an
indicative compensation range.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
streamlit run app.py
```

Scanned PDF pages use Tesseract OCR. Install the Tesseract executable once:

```bash
# macOS
brew install tesseract

# Debian/Ubuntu
sudo apt-get install tesseract-ocr
```

On Windows, install Tesseract OCR and make sure `tesseract.exe` is on `PATH`.
DOCX files are read directly; OCR is only needed for scanned PDFs.

## Resume processing

- Upload one PDF or DOCX file up to 10 MB.
- The app extracts text locally and uses OCR for PDF pages without readable text.
- It suggests a role family, experience, location, skills, and profile evidence
  when it finds recognizable details. Review and correct these values before
  generating an estimate.
- Role families cover technology and non-technology fields, including healthcare,
  education, law, engineering, science, public services, and skilled trades. They
  also include banking, retail, arts, sports, and real estate. They are broad
  categories rather than a list of every occupation; choose the closest match or
  "Other" when needed.
- Resume content is processed in the app server's memory and is not sent to an
  external API or saved by the app. If deployed, the uploaded file is transmitted
  to that app server for processing.

Run the tests with:

```bash
python3 -m unittest discover -s tests -v
```

## How estimates work

- Role-family anchors in `estimator.py` are illustrative INR lakhs-per-annum
  (LPA) inputs for broad career families, not sourced or verified current market
  data. They are not occupation-specific salary surveys.
- The estimate adjusts the anchor for experience, location, and optional skills
  and profile evidence, then displays a broad range around the midpoint.
- The improvement estimate models recommendations as a scenario and caps its
  uplift at 25%. This is not a prediction or salary guarantee.

This tool is for exploration and career planning, not financial or employment
advice.
>>>>>>> 16c6558 (Initial commit)
