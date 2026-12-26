# Data Redaction API

A small REST API that finds personal data in English text and masks it before the text is shared, logged or analyzed. I used it to practise writing privacy requirements (KVKK and GDPR) and turning them into rules with clear edge cases.

## Example

Input:

```
You can reach me at jane.doe@acme.com or +1 (415) 555-2671.
```

Output of `/redact` in partial mode:

```
You can reach me at j***************m or +* (***) ***-****.
```

More examples are in [`demo/`](demo).

## What it detects

| Type | How | Endpoint |
|---|---|---|
| E-mail, phone | Pattern rules | `/redact`, `/mask` |
| Person, organization, place | spaCy language model | `/mask` |
| 9-digit passport number, date, street address | Pattern rules | `/mask` |

There are two modes. `partial` keeps the first character so the text stays readable. `full` replaces the value with a label such as `[REDACTED:EMAIL]`.

## Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/redact` | POST | Quick masking of e-mail and phone numbers |
| `/mask` | POST | Wider masking, with optional details for each match |
| `/health` | GET | Health check |
| `/docs/` | GET | Swagger documentation |

## Run it

```bash
git clone https://github.com/syrtm/ai_redaction_project.git
cd ai_redaction_project
pip install -r requirements.txt
python -m spacy download en_core_web_sm
flask --app app run --port 8000
```

Try it from a second terminal:

```bash
curl -X POST http://127.0.0.1:8000/redact \
  -H "Content-Type: application/json" \
  -d '{"text": "Write to john.doe@company.com", "mode": "full"}'
```

Tests: `python -m unittest discover tests`

## Known limits

- It is a learning project and not a compliance guarantee. Pattern rules miss unusual formats and can also match harmless numbers. In the demo, a date is masked as if it were a phone number.
- The language model is English only.
- `/mask` returns the original text next to the masked one, which is handy for a demo but should be removed before real use.
- Requests are limited to 5 per minute for each address.

## Stack

Python, Flask, spaCy, Flasgger (Swagger).

---

Built by [Selay Yırtımcı](https://syrtm.github.io)
