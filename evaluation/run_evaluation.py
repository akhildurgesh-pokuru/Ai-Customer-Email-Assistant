
import json

from time import perf_counter

from pathlib import Path

from datetime import datetime, timezone

from app.service.service import process_email

from evaluation.dataset import EVALUATION_DATASET

from evaluation.evaluator import (
    evaluate_response,
    calculate_metrics
)


# Execute the complete AI evaluation

def run_evaluation() -> None:

    results = []

    failures = []

    case_reports = []

    print("\n===== AI EMAIL ASSISTANT EVALUATION =====\n")

    # Process every evaluation case

    for case in EVALUATION_DATASET:

        print(f"\nEvaluating: {case.case_id}")

        print("Description:", case.description)

        try:

            # Record the starting time

            start_time = perf_counter()

            # Execute the actual AI application

            response = process_email(case.email)

            # Calculate processing latency

            latency = perf_counter() - start_time

            # Compare expected and actual results

            result = evaluate_response(
                case=case,
                response=response,
                latency_seconds=latency
            )

            results.append(result)

            # Store the complete evaluation details

            case_reports.append({

                "case_id": case.case_id,

                "description": case.description,

                "expected": {
                    "category": case.expected_category,
                    "sentiment": case.expected_sentiment,
                    "urgency": case.expected_urgency,
                    "human_review": case.expected_human_review
                },

                "actual": response.model_dump(),

                "evaluation": result.model_dump()

            })

            print(
                "Category:",
                "PASS" if result.category_correct else "FAIL"
            )

            print(
                "Sentiment:",
                "PASS" if result.sentiment_correct else "FAIL"
            )

            print(
                "Urgency:",
                "PASS" if result.urgency_correct else "FAIL"
            )

            print(
                "Human Review:",
                "PASS" if result.human_review_correct else "FAIL"
            )

            print(
                "Reply Structure:",
                "PASS" if result.reply_structure_valid else "FAIL"
            )

            print(
                "Forbidden Phrases:",
                "PASS" if result.forbidden_phrases_absent else "FAIL"
            )

            print(f"Latency: {latency:.2f} seconds")

        except Exception as error:

            failures.append({

                "case_id": case.case_id,

                "error_type": type(error).__name__

            })

            print(
                "Evaluation failed:",
                type(error).__name__
            )

    # Calculate overall performance metrics

    metrics = calculate_metrics(results)

    total_cases = len(EVALUATION_DATASET)

    completed_cases = len(results)

    completion_rate = (
        completed_cases / total_cases * 100
        if total_cases else 0
    )

    # Prepare the complete evaluation report

    report = {

        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),

        "total_cases": total_cases,

        "completed_cases": completed_cases,

        "failed_cases": len(failures),

        "completion_rate": round(completion_rate, 2),

        "metrics": metrics,

        "case_reports": case_reports,

        "failures": failures

    }

    # Display overall evaluation metrics

    print("\n===== OVERALL EVALUATION RESULTS =====\n")

    print(json.dumps(report["metrics"], indent=4))

    print("\nTotal Cases:", total_cases)

    print("Completed Cases:", completed_cases)

    print("Failed Cases:", len(failures))

    print(f"Completion Rate: {completion_rate:.2f}%")

    # Create the reports directory

    report_directory = Path("evaluation/reports")

    report_directory.mkdir(
        parents=True,
        exist_ok=True
    )

    # Generate a unique report filename

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    report_path = (
        report_directory
        / f"evaluation_{timestamp}.json"
    )

    # Save the evaluation report

    report_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\nEvaluation report saved to:")

    print(report_path)


# Application entry point

if __name__ == "__main__":

    run_evaluation()
