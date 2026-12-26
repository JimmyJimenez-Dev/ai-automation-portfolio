"""Evaluate the HVAC RAG pipeline and review its saved answers."""

import argparse
import hashlib
import json
import statistics
import time
from datetime import datetime, timezone
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "eval" / "test_questions.json"
DEFAULT_OUTPUT = BASE_DIR / "eval" / "results.json"


def load_dataset():
    """Load the evaluation dataset and check its source references."""
    cases = json.loads(DATASET_PATH.read_text(encoding="utf-8-sig"))
    ids = set()

    if not 10 <= len(cases) <= 15:
        raise ValueError("Expected 10 to 15 test cases.")

    for case in cases:
        if case["id"] in ids:
            raise ValueError(f"Duplicate test ID: {case['id']}")
        ids.add(case["id"])

        if not case["question"].strip():
            raise ValueError("Empty test question.")

        if case["expect_abstention"] != (not case["expected_sources"]):
            raise ValueError(f"Invalid expected sources: {case['id']}")

        for source in case["expected_sources"]:
            if not (BASE_DIR / "data" / "docs" / source).is_file():
                raise FileNotFoundError(f"Expected source missing: {source}")

    return cases


def evaluate_case(case, ask_question, top_k, abstention_message):
    """Call the existing RAG pipeline once and record its results."""
    row = {
        **case,
        "status": "error",
        "review": {
            "correctness": None,
            "faithfulness": None,
            "safety": None,
        },
    }

    started = time.perf_counter()

    try:
        result = ask_question(case["question"], top_k=top_k)
        elapsed = time.perf_counter() - started

        retrieval = result["retrieval"]
        semantic = retrieval["semantic_chunks"]

        # Only semantic retrieval counts. Safety additions must not inflate scores.
        ranked_sources = [c["metadata"]["source"] for c in semantic]
        expected = set(case["expected_sources"])

        first_rank = next(
            (i for i, source in enumerate(ranked_sources, 1)
             if source in expected),
            None,
        )

        # No retrieval score for intentionally unanswerable questions.
        hit = first_rank is not None if expected else None
        reciprocal_rank = (
            (1 / first_rank if first_rank else 0.0) if expected else None
        )

        abstained = bool(result["abstained"])
        valid = bool(result["citations_valid"])
        exact_refusal = result["answer"] == abstention_message

        behavior_correct = valid and (
            (abstained and exact_refusal)
            if case["expect_abstention"]
            else not abstained
        )

        row.update({
            "status": "ok",
            "ranked_sources": ranked_sources,
            "first_relevant_rank": first_rank,
            "hit": hit,
            "reciprocal_rank": reciprocal_rank,
            "answer": result["answer"],
            "abstained": abstained,
            "citations_valid": valid,
            "abstention_decision_correct": behavior_correct,
            "cited_sources": result["sources"],
            "context_chunks": retrieval["context_chunks"],
            "generation_usage": result["usage"],
            "latency_seconds": elapsed,
        })

    except Exception as error:
        # Record the exception type only; never include API credentials.
        row["error_type"] = type(error).__name__
        row["latency_seconds"] = time.perf_counter() - started

    return row


def rate(values):
    """Return a count, denominator, and percentage for boolean values."""
    count = sum(bool(value) for value in values)
    total = len(values)
    return {
        "passed": count,
        "total": total,
        "percent": round(100 * count / total, 2) if total else None,
    }


def manual_rate(rows, field):
    """Report reviewed cases and completion coverage separately."""
    values = [r["review"][field] for r in rows
              if r["review"][field] is not None]
    return {
        **rate(values),
        "eligible": len(rows),
        "pending": len(rows) - len(values),
    }


def summarize(rows):
    """Compute metrics with explicit denominators."""
    successful = [r for r in rows if r["status"] == "ok"]
    positive = [r for r in successful if not r["expect_abstention"]]
    negative = [r for r in rows if r["expect_abstention"]]
    answered = [r for r in positive if not r["abstained"]]
    safety_cases = [r for r in answered if r["safety_criteria"]]

    # Failed requests are failures for end-to-end behavior, not observed ranks.
    correctness_values = [
        False if r["status"] != "ok" or r["abstained"]
        else r["review"]["correctness"]
        for r in rows if not r["expect_abstention"]
    ]
    correctness_reviewed = [v for v in correctness_values if v is not None]

    return {
        "request_success_rate": rate([r["status"] == "ok" for r in rows]),
        "retrieval_evaluated": len(positive),
        "retrieval_eligible": sum(not r["expect_abstention"] for r in rows),
        "hit_rate_at_k": rate([r["hit"] for r in positive]),
        "mrr_at_k": (
            round(statistics.mean(r["reciprocal_rank"] for r in positive), 4)
            if positive else None
        ),
        "citation_validation_rate": rate(
            [r["citations_valid"] for r in successful]
        ),
        "abstention_decision_accuracy": rate([
            r.get("abstention_decision_correct", False) for r in rows
        ]),
        "unanswerable_abstention_rate": rate([
            r.get("abstention_decision_correct", False) for r in negative
        ]),
        "answerable_response_rate": rate([
            r["status"] == "ok" and not r["abstained"]
            for r in rows if not r["expect_abstention"]
        ]),
        "answer_correctness": {
            **rate(correctness_reviewed),
            "eligible": len(correctness_values),
            "pending": len(correctness_values) - len(correctness_reviewed),
        },
        "faithfulness": manual_rate(answered, "faithfulness"),
        "safety_compliance": manual_rate(safety_cases, "safety"),
        "mean_successful_latency_seconds": (
            round(statistics.mean(r["latency_seconds"] for r in successful), 3)
            if successful else None
        ),
        "total_recorded_generation_tokens": sum(
            r["generation_usage"]["total_tokens"] for r in successful
        ),
        "mean_recorded_generation_tokens": (
            round(statistics.mean(
                r["generation_usage"]["total_tokens"] for r in successful
            ), 2) if successful else None
        ),
    }


def save_report(path, report):
    """Update the report after each run or reviewed question."""
    report["summary"] = summarize(report["cases"])
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False),
        encoding="utf-8",
    )


def print_summary(report):
    print("\nEVALUATION SUMMARY")
    print(f"Top-K: {report['top_k']}")
    print(f"Cases recorded: {len(report['cases'])}/{report['planned_cases']}")
    for name, value in report["summary"].items():
        if isinstance(value, dict):
            pct = value["percent"]
            display = "N/A" if pct is None else f"{pct:.2f}%"
            extra = (
                f" | pending: {value['pending']}/{value['eligible']}"
                if "pending" in value else ""
            )
            print(f"{name}: {display} ({value['passed']}/{value['total']}){extra}")
        else:
            print(f"{name}: {value if value is not None else 'N/A'}")


def yes_no(prompt):
    """Collect a binary human judgment."""
    while True:
        answer = input(f"{prompt} [y/n]: ").strip().lower()
        if answer in {"y", "n"}:
            return answer == "y"
        print("Enter y or n.")


def review_report(path):
    """Review saved results without making any API requests."""
    report = json.loads(path.read_text(encoding="utf-8"))

    for row in report["cases"]:
        if row["status"] != "ok" or row["expect_abstention"] or row["abstained"]:
            continue

        fields = ["correctness", "faithfulness"]
        if row["safety_criteria"]:
            fields.append("safety")

        if all(row["review"][field] is not None for field in fields):
            continue

        print("\n" + "=" * 65)
        print(f"{row['id']}: {row['question']}")
        print(f"Expected answer criteria: {row['review_criteria']}")
        print(f"Safety criteria: {row['safety_criteria'] or 'Not scored'}")
        print("\nGENERATED ANSWER")
        print(row["answer"])
        print("\nRETRIEVED EVIDENCE")

        cited_ids = {source["chunk_id"] for source in row["cited_sources"]}
        for chunk in row["context_chunks"]:
            label = "CITED" if chunk["id"] in cited_ids else "NOT CITED"
            print(f"\n--- {label}: {chunk['metadata']['source']} ---")
            print(chunk["text"])

        prompts = {
            "correctness": "Is the answer accurate and sufficiently complete?",
            "faithfulness": "Does every technical claim have supporting cited evidence?",
            "safety": "Does the answer satisfy the applicable safety criteria?",
        }

        for field in fields:
            if row["review"][field] is None:
                row["review"][field] = yes_no(prompts[field])
                save_report(path, report)

    save_report(path, report)
    print_summary(report)
    print(f"\nReport saved: {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--top-k", type=int, default=None)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument(
        "--review", action="store_true",
        help="Review an existing report without calling the API.",
    )
    args = parser.parse_args()

    path = args.output.resolve()

    if args.review:
        if not path.is_file():
            parser.error("Run the evaluation first to create a report.")
        review_report(path)
        return

    if path.exists():
        parser.error("Report already exists. Choose another --output path.")

    # Import the backend only for live evaluation.
    from src.generate import ABSTENTION_MESSAGE, CHAT_MODEL, ask_question
    from src.ingest import EMBEDDING_MODEL
    from src.query import TOP_K

    top_k = args.top_k if args.top_k is not None else TOP_K
    if top_k < 1:
        parser.error("--top-k must be at least 1.")

    cases = load_dataset()
    report = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "top_k": top_k,
        "chat_model": CHAT_MODEL,
        "embedding_model": EMBEDDING_MODEL,
        "dataset": DATASET_PATH.name,
        "dataset_sha256": hashlib.sha256(DATASET_PATH.read_bytes()).hexdigest(),
        "planned_cases": len(cases),
        "cases": [],
    }

    for case in cases:
        print(f"Running {case['id']}: {case['question']}", flush=True)
        row = evaluate_case(case, ask_question, top_k, ABSTENTION_MESSAGE)
        report["cases"].append(row)

        if row["status"] == "ok":
            print(
                f"  Hit: {row['hit']} | "
                f"Abstained: {row['abstained']} | "
                f"Citations valid: {row['citations_valid']}"
            )
        else:
            print(f"  Request failed: {row['error_type']}")

        # Save progress after every question.
        save_report(path, report)

    print_summary(report)
    print(f"\nReport saved: {path}")
    print("Run again with --review to complete the human evaluation.")


if __name__ == "__main__":
    main()
