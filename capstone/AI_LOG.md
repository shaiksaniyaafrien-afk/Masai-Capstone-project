# AI_LOG.md

## Tools
- **Antigravity (Google DeepMind coding agent, Gemini Helium High):** Read the two supplied requirement documents (`BigBasket capstone working guide.pdf`, `Capstone.pptx`), reconstructed the deterministic `generate_data.py` placeholder (because the official script was absent), wrote and verified `sql/01_periods.sql` to `sql/08_extra_facts.sql`, drafted markdown deliverables, executed reconciliation checks, and validated `results.json`.

## Chat Logs

### Block 1
- **Tool:** Antigravity (coding agent)
- **Stage:** Setup, data inspection, and requirements extraction
- **Used for:** Inspecting `BigBasket capstone working guide.pdf` (16 pages) and `Capstone.pptx` (54 slides + speaker notes) and checking for the starter script `generate_data.py`.
- **My key prompts:**
  1. "Imagin you are a IT professional. here are are 2 files. In there files requirements provided, you need to follow these requirements. and do the capstone project."
  2. "Big Basket E-Commerce Analysis Project Overview ... [pasted lecture summary describing scope, workflow, guardrails, and deliverables]."
- **What you gave:** Workspace folder containing `BigBasket capstone working guide.pdf` and `Capstone.pptx`, plus the pasted lecture overview text.
- **Corrections:** Confirmed `generate_data.py` was not embedded in either uploaded file; reconciled city list discrepancy ("Bangalore" / "Bordipate" in pasted lecture summary vs Telangana/AP `Guntur Brodipet` in `Capstone.pptx` and working guide PDF).

### Block 2
- **Tool:** Antigravity (coding agent)
- **Stage:** Steps 1-3 (Cleaning audit, SQL fact base, and fact sheet)
- **Used for:** Creating a deterministic reconstructed `generate_data.py` matching the 5 exact verification lines, running cleaning reconciliation against `ops.db`, authoring and executing `sql/01_periods.sql` through `sql/08_extra_facts.sql`, and building `CLEANING.md`, `FRAMING.md`, and `FACTS.md`.
- **My key prompts:** Same capstone execution request as Block 1.
- **What you gave:** Published specification rules from the working guide PDF (pp. 1-16) and PPTX (Slides 1-54).
- **Corrections:** None on SQL outputs; verified exact parity between cleaned `orders_raw.csv` and `ops.db` (1,587 rows, diff = 0) and zero-difference reconciliations across every table in `FACTS.md`.

### Block 3
- **Tool:** Antigravity (coding agent)
- **Stage:** Steps 4-6 (Assistant spec, offline `MANUAL` testing, v1 -> v2 revision, memo, `results.json`)
- **Used for:** Authoring `README.md`, `assistant/instructions_v1.md`, `assistant/transcripts_v1.md`, `TESTING.md`, `assistant/instructions_v2.md`, `assistant/transcripts_v2.md`, `MEMO.md`, `DECISIONS.md`, and `results.json`, then running automated validation checks (word count, JSON syntax, zero-link check, reconciliation).
- **My key prompts:** Same capstone execution request as Block 1.
- **What you gave:** Working guide formatting constraints (<= 400-word memo body, 3 answers < 100 words, 9 guardrails, 4 gates, exact `results.json` keys, text-only repo).
- **Corrections:** Fixed a PowerShell `&&` syntax error when checking embedded files inside `Capstone.pptx` and added missing-script disclosure directly inside `generate_data.py`, `DECISIONS.md`, and `README.md`.

## One Catch
During intake, the pasted lecture summary listed "Bangalore" and "Bordipate", which conflicted with the PPTX/PDF naming five cities in Telangana and Andhra Pradesh (`Guntur Brodipet`). I cross-checked Slides 3, 5, 14, and 18 of `Capstone.pptx` and p. 7 of the working guide, identified it as a transcription error, and documented the decision in `DECISIONS.md`.
