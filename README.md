# Spreadsheet Cleaner

**Send it a messy spreadsheet, get back clean, standardized data.**

Real-world CSV and Excel files are messy: inconsistent capitalization, extra
spaces, five different phone-number formats, dates written ten different ways,
duplicate rows, and blanks marked as "N/A", "-", "?", or nothing at all. This
tool fixes all of that in one command — turning hours of manual cleanup into
seconds.

Works on `.csv`, `.xlsx`, `.xls`, and `.tsv` files.

---

## See it in action

**Before** (`sample_messy.csv`):

```
Full Name , Email Address,Phone Number,City,Signup Date,Notes
  john SMITH  ,JOHN.SMITH@GMAIL.COM,555-123-4567,new york,01/15/2023,
Jane Doe,jane.doe@yahoo.com  ,(555) 234.5678,  Los Angeles,2023-02-20,N/A
JANE doe,jane.doe@yahoo.com,(555) 234.5678,Los Angeles,2023-02-20,N/A
Bob   Johnson,bob_j@hotmail.com,5559876543,chicago,March 3 2023,VIP
maria garcia,MARIA@company.IO,+1 555 111 2222,houston,2023/04/10,-
,,,,,
...
```

**After** (`sample_cleaned.csv`):

```
full_name,email_address,phone_number,city,signup_date,notes
John Smith,john.smith@gmail.com,(555) 123-4567,New York,2023-01-15,
Jane Doe,jane.doe@yahoo.com,(555) 234-5678,Los Angeles,2023-02-20,
Bob Johnson,bob_j@hotmail.com,(555) 987-6543,Chicago,2023-03-03,VIP
Maria Garcia,maria@company.io,(555) 111-2222,Houston,2023-04-10,
...
```

Notice: tidy column names, proper-cased names and cities, lowercased emails,
one consistent phone format, ISO dates, junk "N/A"/"-" values blanked, the empty
row removed, and the duplicate Bob Johnson + differently-capitalized Jane Doe
rows collapsed.

---

## What it cleans

**Always (automatic):**
- Standardizes column names to `snake_case`
- Trims and collapses whitespace
- Unifies missing-value markers (`N/A`, `null`, `-`, `?`, `unknown`, …) to blank
- Removes fully-empty rows and columns
- Removes duplicate rows

**On request (when you name the columns):**
- `--title-case` — proper-case names, cities, etc.
- `--email` — lowercase email addresses
- `--phone` — format US phone numbers as `(XXX) XXX-XXXX`
- `--date` — parse mixed date formats into `YYYY-MM-DD`

---

## Usage

```bash
pip install -r requirements.txt

# Basic clean (automatic steps only)
python clean.py messy.csv

# Full clean with column-specific rules
python clean.py sample_messy.csv \
    --title-case "Full Name" City \
    --email "Email Address" \
    --phone "Phone Number" \
    --date "Signup Date"

# Excel in, Excel out
python clean.py data.xlsx --out cleaned.xlsx
```

The tool prints a short report (rows in/out, duplicates removed, remaining
blanks) so you can see exactly what happened.

---

## Tested

The cleaning logic has unit tests:

```bash
python test_cleaner.py
```

---

## How it's structured

- `cleaner.py` — the cleaning engine (small, independent, testable functions)
- `clean.py` — command-line interface
- `test_cleaner.py` — unit tests
- `sample_messy.csv` / `sample_cleaned.csv` — example input and output

---

## Tech

Python · pandas · openpyxl
