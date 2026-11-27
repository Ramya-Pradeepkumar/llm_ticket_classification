Your project takes a customer support message through FastAPI, sends it to an OpenAI model for classification, and returns the department, a confidence score, and a short reason.
1. Folder structure
llm_ticket_classification/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── api/
│   │   └── routes.py
│   ├── core/
│   │   ├── config.py
│   │   └── llm.py
│   ├── prompts/
│   │   └── classification_prompt.py
│   ├── schemas/
│   │   └── classification_schema.py
│   └── services/
│       └── classification_service.py
├── tests/
│   └── test_classification.py
├── .env
├── .dockerignore
├── .gitignore
├── requirements.txt
├── README.md
└── classification_prompt.md
2. What each file inside app/ does
File	What I put inside it
app/__init__.py	Marks app as a Python package so the project can import modules such as app.core.config.
app/main.py	Creates the FastAPI app and registers the router. When you run uvicorn app.main:app, Uvicorn loads the app object from this file.
app/api/routes.py	Defines POST /classify. It receives the validated message, calls the classification service, and converts configuration or provider failures into HTTP responses.
app/schemas/classification_schema.py	Defines the request and response using Pydantic. The request accepts a message of 1 to 4,000 characters after trimming whitespace. The response requires one of the four categories, a probability from 0 to 1, and a reason.
app/prompts/classification_prompt.py	Contains the department definitions and routing rules. For example, an account block tied to a payment goes to Billing. The prompt passes the customer’s message separately from the routing instructions.
app/core/config.py	Sets the model to gpt-5.4-nano and loads OPENAI_API_KEY from the server environment or the project’s .env file.
app/core/llm.py	Creates the OpenAI client through LangChain’s ChatOpenAI. It configures Structured Outputs so the model’s reply follows the response schema.
app/services/classification_service.py	Combines the prompt and the model, sends the message asynchronously, and returns the parsed result to the route.


The schema defines the shape of the answer, the prompt tells the model how to choose the department, and the service runs the classification.
3. How your request travels through the project
1. You submit the ticket in Swagger. Swagger sends POST /classify with this JSON.
   {
     "message": "I paid my bill yesterday, but my account is still blocked."
   }
2. FastAPI validates the request. The ClassificationRequest schema checks that message is present and contains valid text. Missing or blank messages return 422.
3. The route calls the service. The service combines the ticket with the routing instructions for Billing, Technical Support, Account Issues, and General Inquiry.
4. LangChain sends the request to OpenAI. The model uses the routing instructions to choose the department. In this example, the ticket links the account block to a payment, so the expected department is Billing.
5. FastAPI returns the result. A successful request returns HTTP 200 with a body like this.
   {
     "category": "Billing",
     "probability": 0.95,
     "reason": "Payment completed, but the account is still blocked."
   }
   probability is the model’s confidence estimate. The exact score and wording can vary.
4. What the files outside app/ do
File	Purpose
tests/test_classification.py	Tests the Billing example with a simulated model response, invalid input, missing configuration, and provider failure.
requirements.txt	Lists the Python dependencies, including FastAPI, Uvicorn, Pydantic, and the LangChain OpenAI integration.
.env	Stores your local OPENAI_API_KEY.
.gitignore and .dockerignore	Exclude local files such as .env from Git and the Docker build context.
README.md	Introduces the project and explains where to configure the key.
classification_prompt.md	Documents setup, department rules, the request flow, sample input and output, and the test command.


5. How to run and verify it
After saving your key in .env, run this from the project folder in PowerShell.
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
Open Swagger UI, expand POST /classify, and submit the sample ticket.

The four local tests passed. The last live request reached OpenAI, which returned credit_balance_exhausted. In this project, a missing key returns 503, while an OpenAI provider error like the credit balance error returns 502.

    
11:56 PM





















Work locallyLocal