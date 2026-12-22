# Training Log

Personal full stack app: upload my Garmin Connect run exports, store them in PostgreSQL, and show a dashboard with weekly mileage and pace trend.

## Stack
Backend: Python, FastAPI, SQLAlchemy, pytest
Database: PostgreSQL
Frontend: React with TypeScript (Vite), Recharts for charts
Docker Compose starts everything with one command
CI: GitHub Actions runs the tests on every push

## How we work
This project is for learning and for interviews. I must be able to explain every part of it.
I am new to TypeScript, FastAPI, PostgreSQL, Docker, and GitHub Actions. Explain each change in very simple plain language.
Never run git add, commit, push, branch, checkout, or merge. I do all Git work myself. When we reach a good commit point, tell me and suggest a commit message.
You write the code and tests. I review them, so explain the decisions behind them.
I plan each milestone in a separate chat and paste the plan here. Follow it, and ask me before doing anything outside it.

## Roadmap (version 1)
1. Skeleton: backend and frontend folders, .gitignore, README, FastAPI /health endpoint, one passing pytest
2. Docker Compose: backend and Postgres start with one command
3. Runs table and a CSV upload endpoint for the Garmin Connect activities export, with parser tests and duplicate runs skipped
4. Stats endpoints: weekly mileage, pace trend
5. Frontend: upload page and two charts
6. GitHub Actions CI and a passing badge in the README
7. Deploy to a free host

Later: best efforts from FIT files, LLM weekly summary

## Decisions
- The test fixture keeps my real run titles and places. That's intentional.
- The upload doesn't handle malformed CSVs yet, since only I upload real Garmin exports. Revisit before deploying (milestone 7), together with deciding who's allowed to upload.
- Weekly stats are calculated in Python, not SQL, so they work the same on Postgres and on the SQLite test database.
- No frontend tests in version 1. The frontend check is that npm run build passes, since it type-checks the TypeScript.
- The frontend is not in Docker Compose yet. In development it runs with npm run dev. Hosting is decided in milestone 7.
