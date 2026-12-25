
# Application Architecture

## Overview

The AI Customer Email Assistant follows a layered,
modular software architecture.

Each module has a specific responsibility to improve
maintainability, testability and reusability.

## 1. Presentation Layer

Files:

- app/cli.py
- app/api.py

Responsibilities:

- Receive customer email input.
- Validate incoming requests.
- Invoke the service layer.
- Display or return application responses.
- Handle user-facing errors.

## 2. Service Layer

File:

- app/service.py

Responsibilities:

- Coordinate the complete AI workflow.
- Execute email analysis.
- Pass validated analysis into reply generation.
- Combine both outputs into EmailResponse.

## 3. AI Orchestration Layer

File:

- app/chains.py

Responsibilities:

- Construct LangChain workflows.
- Configure structured LLM outputs.
- Execute analysis and reply generation.
- Enforce mandatory human review policies.

## 4. Prompt Engineering Layer

Files:

- app/prompts.py
- app/guidelines.py

Responsibilities:

- Define system instructions.
- Define dynamic prompt variables.
- Provide company guidelines.
- Include corrective validation feedback.
- Treat customer email content as untrusted data.

## 5. Validation and Reliability Layer

Files:

- app/schemas.py
- app/retry.py
- app/exceptions.py

Responsibilities:

- Validate input and output structures.
- Enforce allowed classification values.
- Retry invalid structured responses once.
- Generate corrective validation feedback.
- Raise controlled application exceptions.

## 6. LLM Integration Layer

Files:

- app/llm.py
- app/config.py

Responsibilities:

- Load environment configuration.
- Validate configuration values.
- Initialize Google Gemini.
- Reuse the configured LLM instance.

## 7. Testing and Evaluation

Directories:

- tests/
- evaluation/

Responsibilities:

- Verify software behavior.
- Mock external dependencies.
- Test validation and exception handling.
- Evaluate AI-generated response quality.

## Execution Sequence

1. Receive a customer email.
2. Validate the CustomerEmail object.
3. Execute the email analysis chain.
4. Validate the EmailAnalysis output.
5. Retry once if structured validation fails.
6. Pass the email and analysis into the reply chain.
7. Apply company guidelines.
8. Validate the ReplyDraft output.
9. Retry once if structured validation fails.
10. Enforce mandatory human review.
11. Construct the combined EmailResponse.
12. Return the result through CLI or FastAPI.

## Architectural Decisions

- Separate analysis and reply generation workflows.
- Use Pydantic for structured output validation.
- Centralize retry handling.
- Reuse a shared service layer.
- Keep configuration outside source code.
- Avoid storing customer emails in this project.
- Use synchronous execution for the initial implementation.

## Failure Handling

Each AI workflow permits one corrective retry
following an invalid structured response.

If the retry also fails, processing terminates with
a controlled exception.

Network failures and unexpected errors are handled
separately from structured output validation failures.

## Security Considerations

Customer email content is treated as untrusted data.

API keys are stored in environment variables.

Generated replies require human oversight when
mandatory review conditions are satisfied.

The application generates drafts only and does not
automatically send emails.

Additional security controls are required before
public production deployment.
