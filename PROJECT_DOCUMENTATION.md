# Project Documentation: AI CV & Cover Letter Generator

## Phase 1: Research Phase (Pre-Study)
- Built a lightweight Swedish CV and cover letter generator using Flask, Google GenAI SDK (`gemini-3.5-flash-lite`), `marked.js`, and `DOMPurify`.
- Planned staged milestones from local prototype to dual-document generation and production hosting on AWS EC2 (`t3.micro`) with Gunicorn and Nginx.
- Clarified scope early and combined `marked.js` with `DOMPurify` for safe Markdown rendering.

## Phase 2: Implementation
- Structured the project in WSL (`~/cv-generator`) with `app.py`, `templates/index.html`, and `requirements.txt`.
- Added multi-output selection (CV + cover letter, CV only, or cover letter only), tailored form inputs, retry logic (`generate_with_retry`) for transient `503` errors, copy buttons, and print styling.
- Enforced strict Markdown output rules so the model starts directly with headings without conversational filler.

## Phase 3: Completion & Optimization
- Deployed on AWS EC2 (`t3.micro`) behind Nginx (port 80) and Gunicorn (127.0.0.1:8000, 2 workers, 120s timeout) managed by `systemd`.
- Resolved a `502 Bad Gateway` / `App 4 failed load` caused by an `app/` directory shadowing `app.py` during Python imports.

## Phase 4: Summary of Problems & Solutions
- `502 Bad Gateway` / `app` import conflict: Removed the conflicting `app/` directory on EC2 and restarted `cv-generator`.
- Transient `503` API errors: Added retry logic with backoff (`generate_with_retry`).
- Extra AI filler text: Added strict prompt formatting rules and client-side sanitization (`marked.js` + `DOMPurify`).

## Conclusion
- Successfully deployed a live application (`http://51.21.171.32`) and learned to debug across Nginx, `systemd`/`journalctl`, and Python module imports.
- Future improvements include a custom domain with HTTPS, direct `.docx`/`.pdf` export, and `.env`-based secret management.

## GitHub Workflow
- Sync local WSL changes to GitHub (`git add`, `git commit`, `git push`) and pull updates on EC2 (`git pull`).
