# Student Resume Review API

An MVP FastAPI service that sends a student's resume to Groq's
`llama-3.1-8b-instant` model and returns:

- a score and detailed breakdown;
- specific resume mistakes;
- the three highest-priority improvements;
- a complete improved version of the resume.

The prompt tells the model to preserve the student's facts, use placeholders for
missing information, and ignore instructions embedded inside resume text.

## Setup

Python 3.10 or newer is recommended.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder with a Groq API key:

```dotenv
GROQ_API_KEY=your_real_key
GROQ_MODEL=llama-3.1-8b-instant
```

Never commit `.env`; it is excluded by `.gitignore`.

## Start FastAPI

```powershell
uvicorn main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive API documentation.

### Health check

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

### Review a resume

```powershell
$body = @{
  resume_text = "Aarav Mehta`nB.Com student`nProject: Sales analysis in Excel"
} | ConvertTo-Json

Invoke-RestMethod `
  -Method Post `
  -Uri http://127.0.0.1:8000/review-resume `
  -ContentType 'application/json' `
  -Body $body
```

Example response shape:

```json
{
  "review": "# Resume Review\n...",
  "model": "llama-3.1-8b-instant",
  "usage": {
    "prompt_tokens": 1000,
    "completion_tokens": 1500,
    "total_tokens": 2500
  }
}
```

The usage values come from Groq's response and therefore reflect the model's actual
token accounting. `tiktoken` is not used because its OpenAI encodings do not exactly
match Llama's tokenizer.

## Call the Python function directly

```python
from main import review_resume

resume = """Aarav Mehta
B.Com student
Project: Sales analysis in Excel
"""

print(review_resume(resume))
```

## Tests

```powershell
python -m pytest
```

Tests mock Groq completely, so they require no API key and spend no API quota.

## Evaluations

The `evals` directory contains:

- `golden_cases.json`: weak, strong, and adversarial resume/golden-review pairs;
- `resume_review_eval_prompt.md`: the resume-review judge rubric;
- `workflow_diagnosis_eval_prompt.md`: the separately supplied `diagnose()` rubric;
- `run_evals.py`: an opt-in live generation and scoring runner.

Run all live resume evaluations:

```powershell
python evals/run_evals.py
```

This makes two Groq calls per case: one review and one judge call. To generate outputs
without the judge call:

```powershell
python evals/run_evals.py --skip-judge
```

Results are timestamped under `evals/results/`. Compare tomorrow's scored run against
a saved baseline:

```powershell
python evals/run_evals.py --compare evals/results/resume_eval_YYYYMMDDTHHMMSSZ.json
```

Generated result files are intentionally ignored by Git because they may contain
resume text.
