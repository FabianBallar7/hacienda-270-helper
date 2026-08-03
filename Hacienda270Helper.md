# Hacienda 270 Helper

## Project idea

A small Python web app to help users in Costa Rica organize monthly transactions that do not have a validated electronic invoice.

The app is intended as a simple preparation tool. It will not submit information directly to the Ministerio de Hacienda or replace professional tax advice.

## Basic functionality

Users should be able to:

- Select the reporting month and year.
- Add transactions manually.
- Record fields such as identification, name, category, amount, and notes.
- View all entered transactions in a table.
- See totals grouped by transaction category.
- Export the monthly records as a CSV or Excel file.

## Initial technical scope

The first version should remain intentionally simple:

- Python
- Streamlit for the interface
- pandas for processing tabular data
- openpyxl for Excel export
- No login system
- No external database
- No direct connection to Hacienda
- No automatic tax calculations

## Docker goal

The final goal is to package the application as a Docker image containing:

- The Python runtime
- All required dependencies
- The application source code
- The command required to start the web server

A user should be able to clone the repository and run the application with commands similar to:

```bash
docker build -t hacienda-270-helper .
docker run --rm -p 8501:8501 hacienda-270-helper