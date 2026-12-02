# Deriv Regulatory Radar

![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54) ![Flask](https://img.shields.io/badge/flask-%23000.svg?style=for-the-badge&logo=flask&logoColor=white) ![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge&logo=google&logoColor=white) ![HTML5](https://img.shields.io/badge/html5-%23E34F26.svg?style=for-the-badge&logo=html5&logoColor=white) ![TailwindCSS](https://img.shields.io/badge/tailwindcss-%2338B2AC.svg?style=for-the-badge&logo=tailwind-css&logoColor=white) ![JavaScript](https://img.shields.io/badge/javascript-%23323330.svg?style=for-the-badge&logo=javascript&logoColor=%23F7DF1E)

AI-powered compliance checker for financial advertisements: upload a regulation PDF to extract rules, upload an ad image to check it against those rules, and get an auto-generated compliant rewrite.

Built for the **Deriv Hackathon 2026** by **Team TFN**. Pitch line: *"From 3 weeks of legal review to 30 seconds of AI automation."*

<img width="1010" height="908" alt="Dashboard" src="https://github.com/user-attachments/assets/90248b7e-351d-4c9a-b6c1-80a513c7bf6e" />
<img width="1219" height="910" alt="Screenshot" src="https://github.com/user-attachments/assets/615775ae-ec56-4b05-bb8f-f3f4bbf292e1" />
<img width="607" height="857" alt="Screenshot" src="https://github.com/user-attachments/assets/d8c2ca68-c256-42f6-859f-d7b8b7f130a4" />
<img width="836" height="717" alt="Screenshot" src="https://github.com/user-attachments/assets/0aa67cef-0c3a-4eb0-b2db-fab3616f835b" />
<img width="1185" height="895" alt="Screenshot" src="https://github.com/user-attachments/assets/3c018b25-ff0f-4933-9a2e-e76326bf856f" />

## What it does

1. **Learn rules from a PDF.** An admin uploads a regulation document (the demo uses a DFSA Conduct of Business test module). The PDF is read with `pdfplumber`, split into clauses, and an LLM (Google Gemini) turns up to the first 20 clauses into structured rules: trigger keywords, prohibited strings and required disclosures. Rules are saved to `rules_db/active_rules.json`.
2. **Check an ad.** An ad image (png, jpg, jpeg, webp) is sent to Mistral Vision (`pixtral-12b-2409`) to extract its text. The text is matched against the saved rules: a prohibited term gives a high-severity violation, a missing required disclosure gives a medium-severity one.
3. **Auto-fix.** Gemini rewrites the ad text so the violations are removed and the required warnings are added (with a simple built-in fallback if the model call fails).
4. **Track assets.** Checked ads are kept as assets with a status, and notifications are raised when re-checking all assets after the rules change.

The matching in step 2 is keyword/string based, not an LLM judgement.

## Test scenarios

The demo uses three ads (images are shown in the original write-up; the test images and PDFs are not stored in this repository):

| Ad | Expected result |
| --- | --- |
| High risk: "Guaranteed Profits", "Zero Risk", "100% Success" | Fail, high severity (COB 6.12.1, 6.12.3, 3.2.4); auto-fix rewrites the claims and adds risk disclaimers |
| Crypto ad without the required warning | Warning, medium severity (COB 15.3.2); auto-fix appends the mandatory crypto warning |
| Generic brand ad, no financial claims | Pass, no violations; crypto warning is not demanded because crypto is not mentioned |

<img width="800" height="600" alt="High risk test ad" src="https://github.com/user-attachments/assets/d0b3a06d-a248-4304-aa3b-d3205126070c" />
<img width="800" height="600" alt="Crypto test ad" src="https://github.com/user-attachments/assets/a2ce470e-16c6-4ee4-b5e0-6e77da859bd4" />
<img width="800" height="600" alt="Generic test ad" src="https://github.com/user-attachments/assets/f804b012-79c0-4af3-98dd-0c10a2a871f5" />

## Tech stack

Python, Flask, Flask-CORS, Gunicorn, pdfplumber, Google Gemini (`google-generativeai`), Mistral Vision API (via `requests`), OpenRouter (optional fallback), HTML/Tailwind CSS/JavaScript front end.

## Project structure

| File | Description |
| --- | --- |
| `api_server.py` | Main Flask app and REST API (rules, ad check, assets, notifications, auto-fix, health) |
| `app.py` | Earlier, smaller version of the server (also used by `Procfile`) |
| `module_slicer.py` | PDF text extraction |
| `module_chunker.py` | Splits regulation text into clauses |
| `module_ai.py` | LLM rule extraction (`LLMExtractor`) and an offline `MockExtractor` |
| `config.py`, `start.py`, `check_env.py`, `test_setup.py` | Config, launcher with env check, env check and setup test scripts |
| `templates/index.html`, `static/` | Web UI |
| `COMMANDS.md`, `DEPLOYMENT.md` | Extra command and deployment notes |
| `Procfile`, `railway.toml` | Deployment config (Gunicorn) |

## Setup and run

Requires Python 3.10+ and API keys for Gemini and Mistral.

```bash
git clone https://github.com/noobhacker02/Deriv_AI_Hackathon.git
cd Deriv_AI_Hackathon
pip install -r requirements.txt
cp .env.example .env     # then fill in your keys
python api_server.py
```

Open `http://127.0.0.1:5000`. Environment variables (see `.env.example`):

| Name | Purpose |
| --- | --- |
| `GEMINI_API_KEY_1`, `GEMINI_API_KEY_2` | Rule extraction and auto-fix (Gemini) |
| `MISTRAL_API_KEY_1`, `MISTRAL_API_KEY_2` | Ad text extraction (Mistral Vision) |
| `OPENROUTER_API_KEY` | Optional fallback |
| `USE_MOCK` | `true` uses the offline mock rule extractor |
| `PORT`, `DEBUG` | Server settings |

`python start.py` loads `.env` and checks the configuration before starting. Health check: `GET /api/health`. For production, `gunicorn api_server:app` is used by `railway.toml`; see `DEPLOYMENT.md`.

## Notes and limitations

- Rules are stored in a local JSON file, not a database.
- The system is demonstrated on a test DFSA COB module (sections 3.2, 6.12, 6.16, 15.3), not the official full rulebook, and is a hackathon prototype, not legal advice.
- `module_ai.py` can use OpenRouter through the `openai` package, which is not listed in `requirements.txt`; install it if you use that fallback.
- `COMMANDS.md` mentions a `setup.py` that is not in the repository.

## Credits

Team TFN, Deriv Hackathon 2026.
