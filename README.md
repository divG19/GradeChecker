# 🎓 GradeChecker

A Streamlit web app that helps students figure out what grades they need to graduate. Enter your academic progress and it calculates the minimum GPA required in your remaining coursework, flags grades you can't afford to receive, and analyzes your graduation risk.

## Features

- **Overall GPA requirement** — the minimum average GPA you need across all remaining credits to meet your program's graduation GPA.
- **Next-semester requirement** — the minimum average GPA (and equivalent letter grade) you need in next semester's courses specifically.
- **Graduation risk analysis** — identifies letter grades you cannot afford to receive even once without falling below the required GPA.
- **Max courses per grade** — a table showing the maximum number of courses you can receive at each letter grade (assuming A's in the rest) and still graduate.
- **Early warnings** — tells you up front if graduation is no longer mathematically possible with your remaining credits.

## Grade Scale

| Grade | Points | Grade | Points |
|-------|--------|-------|--------|
| A     | 4.00   | B     | 3.00   |
| A-    | 3.67   | B-    | 2.67   |
| B+    | 3.33   | C+    | 2.33   |
|       |        | C     | 2.00   |

The mapping lives in `grade2gradept` in [app.py](app.py) — edit it to match your university's scale.

## Getting Started

### Prerequisites

- Python 3.8+

### Installation

```bash
git clone https://github.com/divG19/GradeChecker.git
cd GradeChecker
pip install -r requirements.txt
```

### Running the App

```bash
streamlit run app.py
```

The app opens in your browser at `http://localhost:8501`.

## Usage

1. Enter your **total credit hours required** for graduation and the **credit hours completed** so far.
2. Enter your **current cumulative GPA**.
3. Set the **number of courses next semester**, **credits per course**, and the **minimum GPA required** to graduate.
4. Click **Calculate** to see your required grades and risk analysis.

## How It Works

The calculator uses standard weighted GPA math:

- **Required remaining average** = (target GPA × total credits − current GPA × completed credits) ÷ remaining credits, rounded up to two decimal places.
- **Forbidden grades** — for each letter grade, it checks whether receiving it even once (with A's in every other remaining course) would make the target GPA unreachable.
- **Max allowed per grade** — for each letter grade, it computes the largest number of courses at that grade (with A's in the rest) that still keeps you on track.

## License

This project is open source and available for educational use.
