# AI Log Prompt Output (`ai_logs/prompts.md`)

- **Tool:** Antigravity (Google DeepMind coding agent, Gemini Helium High)
- **Stage:** End-to-end capstone build (Steps 0 through 6)
- **Used for:** Requirements extraction, deterministic starter script reconstruction, cleaning audit, SQL query authoring/execution, fact sheet creation, assistant v1/v2 specification, offline `MANUAL` testing and `R1`-`R8` audit, executive memo, decisions log, and `results.json` validation.
- **My key prompts:**
  1. "Imagin you are a IT professional. here are are 2 files. In there files requirements provided, you need to follow these requirements. and do the capstone project."
  2. "Big Basket E-Commerce Analysis Project Overview ... [lecture summary cut to stay under 100 words; specifies 9 stores, 5 cities, 2 periods, cleaning, 7 SQL queries, fact sheet, 4 gates, 9 guardrails, testing, 500-word memo, rubric]."
- **What you gave:** `BigBasket capstone working guide.pdf`, `Capstone.pptx`, and the lecture overview text.
- **Corrections:**
  - Flagged missing official `generate_data.py` instead of pretending the reconstructed script came from the instructor.
  - Corrected "Bangalore" / "Bordipate" transcription errors to Telangana/AP `Guntur Brodipet` based on the PPTX/PDF source files.
  - Fixed PowerShell command separator syntax (`;` instead of `&&`) during archive inspection.
  - Enforced strict working-guide formatting (400-word memo body, exact `results.json` keys, zero URLs/binaries in `capstone/`).
