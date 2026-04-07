# PDF Tools

A Streamlit web app for common PDF operations.

## Features

- **Image to PDF**: Convert multiple images (jpg, jpeg, png) into a single PDF
- **Combine PDFs**: Merge multiple PDF files into one
- **Split PDF**: Break a PDF into separate pages (as individual PDFs or ZIP)
- **Extract Pages**: Extract specific pages from a PDF using ranges (e.g., "1,3,5-10")

## Installation

1. Install Python 3.12 if not already installed

2. Install dependencies using uv:
   ```bash
   uv sync
   ```

## Usage

1. Run the app:
   ```bash
   uv run streamlit run app.py
   ```

2. The app will open in your browser at `http://localhost:8501`

3. Use the tabs to navigate between different PDF tools

4. Enter an output folder path (or leave empty for default), then click "Save"

## Page Range Format

For "Extract Pages", enter pages as comma-separated values:
- Single pages: `1,3,5`
- Ranges: `1-10`
- Mixed: `1,3,5-10`

## Output Folders

When no folder is selected, files are saved to a new folder named `output_YYYYMMDD` (or `output_YYYYMMDD.1`, etc. if already exists).