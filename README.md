# Databricks Course Extractor

This Python script extracts course information from the Databricks training catalog and saves it to JSON and CSV formats.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python extract_databricks_courses.py
```

## Output

The script generates two files:
- `databricks_courses.json` - Complete course data in JSON format
- `databricks_courses.csv` - Course data in CSV format for spreadsheet analysis

## Extracted Data

For each course, the script extracts:
- Course ID and title
- Full URL
- Price and duration
- Description (HTML cleaned)
- Lab availability and instructor-led status
- Course type, skill level, and cost type
- Target role
- Upcoming session information
- Extraction timestamp

## Features

- Fetches real-time data from Databricks API
- Cleans HTML content from descriptions
- Provides detailed summary statistics
- Exports to both JSON and CSV formats
- Error handling and validation
