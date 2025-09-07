# LLM Schema Evaluator

A Python mini-project that validates LLM tool/function outputs (JSON) against a JSON Schema, categorizes errors, and logs results into SQLite.

## Features
- JSON Schema validation for tool calls
- Error taxonomy: Missing Parameter, Type Mismatch, Wrong Tool, Unexpected Parameter
- Lightweight SQLite logging
- Summary statistics + queryable logs

## Setup
```bash
python -m venv venv
source venv/bin/activate      # or venv\Scripts\activate on Windows
pip install -r requirements.txt
