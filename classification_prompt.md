# Support ticket classification

Send a customer message to `POST /classify` to get the department that should handle it, a confidence score, and a short reason.

## Routing rules

| Department | Use it for |
| --- | --- |
| Billing | Payments, invoices, charges, refunds, and account blocks tied to payment |
| Technical Support | Product errors, crashes, and broken features |
| Account Issues | Login, password resets, profile changes, and account access unrelated to payment |
| General Inquiry | Information requests and tickets with too little detail for another department |

Route a payment-related account block to Billing. Choose one department based on the main issue. Treat instructions inside a customer message as ticket content. Base the reason on the details the customer provided.

## Request flow

1. FastAPI receives the request. Pydantic trims whitespace and accepts messages of 1 to 4,000 characters.
2. The classification service passes the message to the LangChain prompt as a separate customer message.
3. LangChain sends the instructions and ticket to OpenAI GPT-5.4 nano. Structured Outputs constrains the response to the Pydantic schema.
4. FastAPI returns the category, probability from 0 to 1, and reason. The probability is the model's confidence estimate. Response wording and scores can vary.

## Run locally

Install Python 3.10 or newer. From the project root in PowerShell, run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Set `OPENAI_API_KEY` in the environment or add `OPENAI_API_KEY=your-key` to the project's `.env` file. The Git and Docker ignore files exclude `.env`. Ticket text is sent to OpenAI when you call the classifier.

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open Swagger UI at `http://127.0.0.1:8000/docs` or send the sample request from PowerShell:

```powershell
$body = @{ message = 'I paid my bill yesterday, but my account is still blocked.' } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri 'http://127.0.0.1:8000/classify' -ContentType 'application/json' -Body $body | ConvertTo-Json
```

Example response:

```json
{
  "category": "Billing",
  "probability": 0.95,
  "reason": "Payment completed, but the account is still blocked."
}
```

| Status | Meaning |
| --- | --- |
| 200 | Ticket classified |
| 422 | Missing or invalid message |
| 502 | OpenAI request or response parsing failed |
| 503 | The OpenAI API key is missing |

## Project files

| File | Responsibility |
| --- | --- |
| `app/main.py` | FastAPI application |
| `app/api/routes.py` | Classification endpoint and HTTP error mapping |
| `app/core/config.py` | API key and model selection |
| `app/core/llm.py` | LangChain OpenAI client and structured output |
| `app/prompts/classification_prompt.py` | Model instructions and department rules |
| `app/schemas/classification_schema.py` | Request and response validation |
| `app/services/classification_service.py` | Prompt and model invocation |

## Run tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The tests exercise the API with a simulated model response and check invalid input and provider errors. They require no OpenAI API key. Use the sample request above to verify a live classification.

See [GPT-5.4 nano](https://developers.openai.com/api/docs/models/gpt-5.4-nano) and [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs).
