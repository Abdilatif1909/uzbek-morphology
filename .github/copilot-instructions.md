# Copilot instructions: Uzbek morphology-aware dependency parsing

Yangi sessiya boshlanishidan oldin [docs/PROJECT_STATE.md](../docs/PROJECT_STATE.md)
hujjatini o'qing va undagi muzlatilgan qarorlarni saqlang.

## Scientific integrity (mandatory)
- Never invent dataset sizes, experiment results, metrics, p-values, DOIs, paper titles, authors, journal quartiles, or APC values.
- Take all numbers only from script output or log/result files. Do not copy a number from one source into another.
- Report only completed experiments as "results". Mark anything not yet run as "planned".
- Do not copy text from existing papers. Cite external facts with URL or DOI and the date checked.
- Label automatic (parser-produced) annotations as "silver" and manually verified ones as "gold". Evaluate only on the gold test set.
- Never tune the model on the test set (no data leakage).
- Do not use words such as "novel", "first", or "state-of-the-art" without literature support.

## Workflow rules
- Do one stage at a time. When a stage is done, stop and wait for user confirmation.
- At the end of each task, state: what was done, which files were created or changed, and what was not verified.
- Do not modify the existing folder structure unless asked. Add missing files only; do not overwrite existing files unless asked.

## Til qoidasi
- Barcha javoblar, hisobotlar va hujjatlar o'zbek tilida, lotin yozuvida yozilsin; inglizcha texnik atamalardan foydalanish mumkin.
- Kirill, mongol yoki boshqa yozuvlardan foydalanilmasin.
- Har bir hisobotni yuborishdan oldin shu talabga mosligini tekshir.

## Code conventions
- Python 3.11+. Use relative paths from the project root (resolved from `__file__`).
- Write reproducible code: fixed seeds, pinned versions in `requirements.txt`.
- Output files: tables in Markdown, machine-readable output in JSON.
- Target OS: Windows (PowerShell).