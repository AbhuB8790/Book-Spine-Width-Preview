# Book Spine Width Preview

A simple Python Tkinter desktop application that estimates the spine width of a
printed book based on its page count and paper thickness, and displays the result
as a visual book illustration.

---

## Features

- **Input fields** for Page Count and Paper Thickness (mm per sheet).
- **Spine width calculation** using the formula:
  ```
  Number of Sheets = ceil(Page Count / 2)   ← double-sided printing
  Spine Width (mm) = Number of Sheets × Paper Thickness (mm)
  Spine Width (cm) = Spine Width (mm) / 10
  ```
- **Result panel** showing total pages, number of sheets, paper thickness,
  spine width in mm, and spine width in cm.
- **Book illustration** drawn on a Tkinter Canvas — front cover, spine and
  back cover adjust visually as the spine width changes.
- **Measurement arrow** across the spine with the calculated width labelled.
- **Input validation** with clear error messages for non-numeric or invalid values.
- **Three action buttons:** Calculate Spine Width, Reset to Defaults, Clear Inputs.

> **Note:** The calculation estimates the paper block thickness only. It excludes
> covers, glue, binding allowances and compression.

---

## Requirements

- Python 3.7 or later
- No third-party packages — uses only the Python standard library (`tkinter`, `math`)

---

## How to Run

1. Open a terminal or command prompt.
2. Navigate to the project folder:
   ```
   cd "C:\Users\SAKSHI\Desktop\IBM BOB\Book_Spine_Width_Preview"
   ```
3. Run the application:
   ```
   python main.py
   ```

---

## Project Structure

```
Book_Spine_Width_Preview/
├── main.py      ← All application code
└── README.md    ← This file
```

---

## Usage

| Field                        | Default | Description                              |
|------------------------------|---------|------------------------------------------|
| Page Count                   | 200     | Total number of pages (whole number > 0) |
| Paper Thickness (mm / sheet) | 0.10    | Thickness of one sheet of paper in mm    |

1. Enter a **Page Count** (e.g. `350`).
2. Enter a **Paper Thickness** (e.g. `0.10` for standard copy paper, `0.07` for thin paper).
3. Click **Calculate Spine Width**.
4. Read the results in the Results panel and view the updated book illustration.
5. Click **Reset to Defaults** to restore the default values.
6. Click **Clear Inputs** to empty all fields.

---

## Typical Paper Thickness Values

| Paper Type               | Thickness (mm/sheet) |
|--------------------------|----------------------|
| Standard copy paper 80 gsm | 0.10               |
| Thin / Bible paper       | 0.05 – 0.07          |
| Thick / Card stock       | 0.15 – 0.25          |
