# ResumeGenius

**Resume readiness and career preparation studio | Document processing · Applied AI**

ResumeGenius helps students and early-career applicants review a resume against a target role, understand deterministic readiness checks, and refine their own content.

[Hosted application](https://ai-projects-gallery.onrender.com) · [Scoring methodology](#how-scoring-works) · [Local setup](#run) · [Privacy](#privacy)

## Engineering highlights

- Searchable PDF and DOCX text extraction with editable resume input.
- Deterministic scoring with transparent check weights and job-term coverage.
- Optional Gemini integration for coaching and revision suggestions.
- Resume and text report exports; optional Google sign-in and PostgreSQL-backed history.
- Explicit consent for external AI processing and separate local scoring.

**Stack:** Python · Flask · PostgreSQL · Gemini · pdfplumber · python-docx · Gunicorn

**Review note:** Readiness scores are heuristics, not a simulation of a specific ATS or a hiring prediction.

[Open the studio](https://ai-projects-gallery.onrender.com)

Compare a resume with a job posting, review the evidence, edit the source text and export a new resume. Designed for students and early-career applicants.

## Workflow

1. Paste text or extract it from a searchable PDF (up to 15 pages) or DOCX. Check the extracted order and headings. Scans need OCR before upload.
2. Add a target role and optional job description. Choose whether to send these inputs to Gemini.
3. Open the score breakdown for each check. Compare terms found in the job description with your resume. Include only skills you actually have.
4. Use the practice studio with AI enabled to work on bullets, a cover letter, interview answers or a learning plan. Verify generated claims before use.
5. Save a report to compare against another one, or export a text report or print to PDF. Resume exports reformat the edited text in Word or printable form.

## How scoring works

The server calculates readiness independently of Gemini. Contact 10, headings 20, evidence 30, readability 15, dates 10 and skills 15. Each section awards proportional points for passed checks. See scoring.py for the vocabulary and thresholds. Job coverage is the percentage of distinct recognised job terms also found in the resume. It stays blank without recognised terms. Role ideas use simple overlap. These English-language heuristics can miss synonyms, nontechnical skills and layout problems. They do not simulate a specific ATS or predict hiring outcomes.

## Run

Use Python 3.11+ in a virtual environment.

    python -m pip install -r requirements.txt
    python -m unittest
    python app.py

Open http://localhost:5000. Production uses gunicorn app:app and /api/health.
Set optional variables in a private environment, never in Git.

- GEMINI_API_KEY enables opt-in analysis and coaching. GEMINI_MODEL overrides the default model.
- GOOGLE_CLIENT_ID and DATABASE_URL together enable cloud history. Register the exact HTTPS origin with Google. Use PostgreSQL with TLS and permission to create rg_reports and rg_sessions. Sessions use secure cookies and expire after seven days.

## Privacy

Uploads are processed on the server. Original files are not saved to history. AI calls send the submitted context to Google. Saved feedback may include personal details. Reports are saved explicitly in browser storage or the signed-in account, up to 20 per history. Browser reports do not automatically migrate to an account. Delete records via History. Signing out does not delete browser reports. The AI request cap is per process. Configure service-level quotas before scaling.
