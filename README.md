
# AI Customer Email Assistant

An AI-powered customer support assistant that analyzes
customer emails and generates professional reply drafts
using Google Gemini, LangChain, Pydantic and FastAPI.

## Problem Statement

Customer support teams receive large volumes of emails
related to billing, technical issues, refunds, feature
requests and general inquiries.

Manually analyzing these emails, identifying urgency
and preparing appropriate responses requires time
and can lead to inconsistent customer support.

## Solution

This application automates customer email analysis
and reply generation through two independent
LLM-powered workflows.

It classifies emails, identifies sentiment and urgency,
extracts important information and generates replies
according to company guidelines.

Structured output validation, corrective retries and
human review policies improve application reliability.

## Features

- Customer email classification
- Sentiment analysis
- Urgency detection
- Email summarization
- Important information extraction
- AI-powered reply generation
- Company guideline enforcement
- Pydantic structured output validation
- Corrective retry mechanism
- Human review identification
- Interactive command-line interface
- FastAPI REST endpoints
- Automated testing with pytest
- AI response quality evaluation

## Technology Stack

| Technology | Purpose |
|------------|---------|
| Python | Application development |
| Google Gemini | Large Language Model |
| LangChain | AI workflow orchestration |
| Pydantic | Structured output validation |
| Pydantic Settings | Configuration management |
| FastAPI | REST API development |
| Uvicorn | ASGI server |
| pytest | Automated testing |
| HTTPX | API testing |
| Git | Version control |

## Application Architecture

```mermaid
flowchart TD

    A[Customer Email] --> B[CLI or FastAPI]

    B --> C[Service Layer]

    C --> D[Email Analysis Chain]

    D --> E[Gemini Analysis]

    E --> F{Valid Structured Output?}

    F -->|Yes| G[Validated EmailAnalysis]

    F -->|No| H[Retry Once With Feedback]

    H --> I{Valid After Retry?}

    I -->|Yes| G

    I -->|No| X[Processing Error]

    G --> J[Reply Generation Chain]

    A --> J

    K[Company Guidelines] --> J

    J --> L[Gemini Reply Generation]

    L --> M{Valid Structured Output?}

    M -->|Yes| N[Validated ReplyDraft]

    M -->|No| O[Retry Once With Feedback]

    O --> P{Valid After Retry?}

    P -->|Yes| N

    P -->|No| X

    N --> Q[Human Review Policy]

    Q --> R[Combined EmailResponse]
```

## Installation

Clone the repository:

```bash
git clone <repository-url>

cd Ai-Customer-Email-Assistant
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the virtual environment:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

## Environment Configuration

Create the environment file:

```bash
cp .env.example .env
```

Configure the following variables:

```dotenv
GOOGLE_API_KEY=your_google_api_key_here
MODEL_NAME=your_supported_gemini_model
TEMPERATURE=0.2
```

Use a Gemini model available to your Google API account.

Never commit the actual .env file to version control.

## Run the CLI Application

```bash
python3 -m app.cli.cli
```

The CLI allows users to select a predefined customer
email or enter a custom email for AI processing.

## Run the FastAPI Application

```bash
python3 -m uvicorn app.api.api:app --reload
```

Swagger UI:

http://127.0.0.1:8000/docs

Health endpoint:

http://127.0.0.1:8000/health

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Application health check |
| POST | /api/v1/emails/process | Process customer email |

## Example API Request

POST /api/v1/emails/process

```json
{
    "sender_name": "Anita",
    "subject": "Duplicate payment",
    "body": "I was charged twice for my order."
}
```

## Illustrative API Response

```json
{
    "analysis": {
        "category": "billing",
        "sentiment": "negative",
        "urgency": "medium",
        "summary": "Customer reports duplicate payment.",
        "key_details": [
            "Customer was charged twice"
        ]
    },
    "reply": {
        "subject": "Regarding your payment",
        "body": "Dear Anita, thank you for contacting us. We understand your concern regarding the duplicate payment. Please provide your transaction reference for review.",
        "needs_human_review": true
    }
}
```

Actual AI-generated responses may vary.

## Email Categories

- billing
- technical
- refund
- feature_request
- general

## Human Review Policy

Human review is mandatory for:

- High urgency emails
- Refund requests
- Billing-related emails

The AI may also request human review when the
available information is insufficient or uncertain.

## Error Handling

The application validates AI-generated structured
responses using Pydantic.

If validation fails, the application retries the
affected AI workflow once with validation feedback.

If the second attempt fails, a controlled application
exception is raised.

| Status Code | Meaning |
|-------------|---------|
| 200 | Successful processing |
| 422 | Invalid request |
| 502 | Invalid upstream AI response |
| 500 | Application or unexpected error |

## Automated Testing

Run all automated tests:

```bash
python3 -m pytest tests/ -v
```

Automated tests use mocks where appropriate to avoid
unnecessary calls to the external Gemini API.

## AI Evaluation

Execute the evaluation pipeline:

```bash
python3 -m evaluation.run_evaluation
```

The evaluation pipeline measures AI response quality
using predefined customer email scenarios.

## Project Structure

```text
Ai-Customer-Email-Assistant/
├── app/
│   ├── config.py
│   ├── schemas.py
│   ├── sample_emails.py
│   ├── guidelines.py
│   ├── llm.py
│   ├── prompts.py
│   ├── chains.py
│   ├── exceptions.py
│   ├── retry.py
│   ├── service.py
│   ├── cli.py
│   └── api.py
├── evaluation/
├── tests/
├── docs/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Current Limitations

- Requires internet connectivity and a valid Gemini API key.
- AI-generated responses may contain inaccuracies.
- Structured validation does not guarantee factual accuracy.
- Does not connect to real customer email accounts.
- Does not automatically send emails.
- Does not persist emails in a database.
- Does not implement API authentication or rate limiting.
- Intended for local development and demonstration.

## Future Enhancements

- Customer support knowledge base using RAG
- Email provider integration
- Human approval workflow
- Database persistence
- Authentication and authorization
- Asynchronous AI processing
- Production monitoring and rate limiting
- Web-based user interface

## Author

Developed as a Generative AI engineering project
demonstrating LLM integration, prompt engineering,
structured outputs, validation, testing and REST APIs.
