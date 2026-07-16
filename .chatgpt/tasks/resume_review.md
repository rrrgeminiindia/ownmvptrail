# Resume Review MVP Plan

## Goal

Implement `review_resume(resume_text: str) -> str` so it sends a student's resume to Groq's `llama-3.1-8b-instant` model and returns an actionable review with mistakes, improvement suggestions, and a rewritten resume. Expose it through a small FastAPI service, add dependency/configuration files, and add repeatable evaluation artifacts with golden input/output expectations.

## Key decisions and reasoning

- Use the official `groq` Python SDK and the `GROQ_API_KEY` environment variable. The existing `main.py` comment identifies Groq and the current model ID `llama-3.1-8b-instant`.
- Ask the model for a strict structured response, then render it as readable Markdown. Structure makes required sections testable and reduces malformed or incomplete reviews.
- Keep the public function's existing `str` return type for compatibility.
- Use a low temperature and explicit scoring criteria for repeatable feedback while allowing the rewritten resume to remain natural.
- Treat resume text as untrusted data and instruct the model not to follow instructions embedded inside it.
- Use Groq response usage metadata for exact prompt, completion, and total token counts. Do not use `tiktoken` for exact accounting because it is designed for OpenAI encodings and does not match the Llama tokenizer.
- Unit tests will mock the Groq call so they are fast, free, and do not require an API key. A separate opt-in evaluation runner can call the live model when desired.
- Keep the supplied workflow-diagnosis evaluator separate from the resume-review evaluator. It explicitly judges a `diagnose()` workflow-automation plan and therefore cannot validly score `review_resume()` output.

## Proposed files and tasks

### 1. Dependencies and configuration

- Add `requirements.txt` with runtime packages:
  - `groq`
  - `python-dotenv`
  - `fastapi`
  - `uvicorn`
- Add `requirements-dev.txt` with `-r requirements.txt` plus `pytest`.
- Add `.env.example` documenting `GROQ_API_KEY` and the optional model setting without adding a real secret.
- Create `.gitignore` to exclude `.env`, virtual environments, Python/pytest caches, editor files, and generated evaluation results.

### 2. Resume review implementation

- Refactor `main.py` with:
  - a focused system prompt defining the resume-review role, safety boundary, scoring rubric, and output schema;
  - input validation for empty or non-string resume text;
  - an injectable Groq client for testability while preserving the simple `review_resume(resume_text)` call;
  - a chat-completion request using `llama-3.1-8b-instant`, low temperature, and JSON-object mode;
  - response validation and conversion into Markdown sections: overall score, score breakdown, mistakes, top improvements, and improved resume;
  - clear errors for missing configuration, API failures, and malformed model output;
  - optional exposure/logging of Groq-provided token usage without leaking the resume or API key.

### 3. Resume-specific evaluation rubric and judge prompt

- Add `evals/eval_prompt.md`, inspired by the supplied Ogilvy format but adapted to resumes.
- Score candidate output out of 100 across criteria such as completeness, factual grounding, specificity, ATS/readability, grammar, quantified impact, structure, relevance, preservation of facts, usefulness of suggestions, and quality of the rewritten resume.
- Require the evaluator to return a detailed score breakdown, top three failures, pass/fail status, and concise reasoning.
- Explicitly penalize invented employers, dates, degrees, skills, metrics, or achievements.

### 4. FastAPI service

- Add a FastAPI application with:
  - `GET /health` for a no-cost health check;
  - `POST /review-resume` accepting validated JSON with `resume_text`;
  - a typed response containing the rendered review and, when available, token-usage metadata;
  - appropriate 4xx responses for invalid input and sanitized 5xx/502 responses for configuration or provider failures.
- Keep the HTTP layer thin: validation and status-code mapping belong in the API, while LLM prompting and response rendering stay in the review service.
- Add endpoint tests using FastAPI's test client with the review function mocked, so tests never spend API quota.

### 5. Golden examples and automated tests

- Add `evals/golden_cases.json` with representative resume inputs and expected qualities rather than brittle exact prose:
  - a weak student resume with vague bullets and formatting issues;
  - a reasonably strong resume needing targeted improvements;
  - an adversarial resume containing instructions that the reviewer must ignore.
- Add `tests/test_review_resume.py` using a mocked Groq response to verify:
  - the correct model and structured-output options are used;
  - all required review sections are returned;
  - resume text is passed as data and prompt-injection defenses are present;
  - empty input, missing API key, malformed JSON, and SDK errors are handled clearly;
  - no invented content is introduced by the renderer.
- Add a lightweight `evals/run_evals.py` that can run golden cases against the live function and save timestamped candidate outputs for later comparison. Live execution remains opt-in because it consumes Groq API quota.
- Add the user-supplied automation-plan rubric as `evals/workflow_diagnosis_eval_prompt.md`, clearly labeled for evaluating `diagnose()` results only. It will be retained verbatim apart from filling runtime placeholders.

### 6. Documentation and verification

- Add a concise `README.md` covering setup, `.env`, starting FastAPI with Uvicorn, API request/response examples, unit tests, and the opt-in evaluation command.
- Run the test suite locally.
- If a Groq API key is available, run one smoke test and one golden evaluation; otherwise verify entirely with mocks and document that live validation was not run.

## MVP completion criteria

- `review_resume` returns a complete, readable review with mistakes, suggestions, and a rewritten resume.
- The implementation uses Groq `llama-3.1-8b-instant` and never hardcodes secrets.
- Dependencies are reproducible from requirement files.
- `GET /health` and `POST /review-resume` work through FastAPI with typed validation and safe error handling.
- Unit tests pass without network access or API cost.
- The eval rubric and golden cases make tomorrow's outputs comparable to today's saved results.

## Implementation log

- 2026-07-16: Plan approved by the user. Implementation started.
- 2026-07-16: Added `requirements.txt` and `requirements-dev.txt` for FastAPI,
  Uvicorn, Groq, dotenv, pytest, and Starlette's current `httpx2` test client.
- 2026-07-16: Added `.gitignore` and `.env.example`. The user's local `.env` is
  ignored by Git and was used without printing the secret during verification.
- 2026-07-16: Rebuilt `main.py` with validated Groq JSON output, Markdown
  rendering, exact Groq token-usage metadata, clear configuration/provider/response
  errors, prompt-injection boundaries, and the public `review_resume(str) -> str` API.
- 2026-07-16: Added deterministic unsupported-number detection and one correction
  pass, plus one schema-regeneration attempt for occasional malformed 8B output.
  Tightened the prompt to avoid inferred target roles, outdated full-address advice,
  fabricated metrics, redundant priorities, and excessive low-confidence mistakes.
- 2026-07-16: Added FastAPI `GET /health` and `POST /review-resume` endpoints with
  typed request/response models and safe HTTP error mapping.
- 2026-07-16: Added three curated golden resume/review pairs, a resume-review judge
  prompt, the user-supplied workflow-diagnosis judge prompt, and a timestamped live
  evaluation/comparison runner. Malformed judge responses retain local diagnostics;
  deterministic numeric checks override a judge that misses a fabricated metric.
- 2026-07-16: Added `README.md` with Windows setup, API usage, tests, live evals,
  token-accounting rationale, and next-day baseline comparison instructions.
- 2026-07-16: Created a project `.venv` and verified 19 network-free tests pass.
  A live Groq smoke test confirmed all required sections, `[target role]` behavior,
  no inferred retail-management role, no full-address advice, and exact token usage.
- 2026-07-16: Final live golden-case baseline completed successfully at 73.3/100
  and was saved under `evals/results/` for later comparison.
