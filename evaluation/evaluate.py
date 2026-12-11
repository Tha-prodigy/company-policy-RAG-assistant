
import csv
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

API_URL = "http://127.0.0.1:8000/ask"
RESULTS_FILE = "evaluation/results.csv"

# The expected behaviour for each question.
test_questions = [
    {
        "id": 1,
        "question": "How many days of annual leave do I get after my probation ends?",
        "expected": "ANSWER"
    },
    {
        "id": 2,
        "question": "How many unused leave days can I carry over into next year, and when do I have to use them?",
        "expected": "ANSWER"
    },
    {
        "id": 3,
        "question": "When do I need a medical certificate for sick leave?",
        "expected": "ANSWER"
    },
    {
        "id": 4,
        "question": "Which days am I expected to be in the office?",
        "expected": "ANSWER"
    },
    {
        "id": 5,
        "question": "How far in advance do I need to request an international trip?",
        "expected": "ANSWER"
    },
    {
        "id": 6,
        "question": "What is the deadline for submitting an expense claim?",
        "expected": "ANSWER"
    },
    {
        "id": 7,
        "question": "I lost my work laptop. What should I do?",
        "expected": "ANSWER"
    },
    {
        "id": 8,
        "question": "What is my yearly budget for training and courses?",
        "expected": "ANSWER"
    },
    {
        "id": 9,
        "question": "How much paternity leave do I get?",
        "expected": "ANSWER"
    },
    {
        "id": 10,
        "question": "A supplier sent me a gift worth NGN 25,000. Can I keep it?",
        "expected": "ANSWER"
    },
    {
        "id": 11,
        "question": "I stayed in a hotel costing NGN 70,000 per night on a domestic work trip. Is that within the limit, and who needs to approve my claim?",
        "expected": "ANSWER"
    },
    {
        "id": 12,
        "question": "The company paid NGN 300,000 for my certification. If I resign 8 months after finishing it, what do I owe, and what happens to my unused annual leave?",
        "expected": "ANSWER"
    },
    {
        "id": 13,
        "question": "What percentage of my salary does the company contribute to my pension?",
        "expected": "REFUSAL"
    },
    {
        "id": 14,
        "question": "Can I bring my dog to the office?",
        "expected": "REFUSAL"
    },
    {
        "id": 15,
        "question": "What is the vesting schedule for employee stock options?",
        "expected": "REFUSAL"
    }
]

# Phrases that indicate the assistant is refusing to guess.
REFUSAL_PHRASES = [
    "couldn't find this information",
    "not found in the provided",
    "not available in the provided",
    "not included in the provided",
    "cannot answer based on the provided",
    "don't have enough information"
]


def is_refusal(answer):
    answer = answer.lower()
    return any(phrase in answer for phrase in REFUSAL_PHRASES)


def evaluate_question(test):
    payload = json.dumps({
        "question": test["question"]
    }).encode("utf-8")

    request = Request(
        API_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urlopen(request, timeout=120) as response:
            data = json.loads(response.read().decode("utf-8"))

        answer = data.get("answer", "")

        if not answer:
            return {
                "actual_response": "",
                "result": "FAILURE",
                "notes": "API returned an empty answer."
            }

        refused = is_refusal(answer)

        if test["expected"] == "REFUSAL":
            if refused:
                return {
                    "actual_response": answer,
                    "result": "PASS",
                    "notes": "Correctly refused an unsupported question."
                }

            return {
                "actual_response": answer,
                "result": "FAILURE",
                "notes": "Expected a refusal, but the assistant provided an answer."
            }

        # An answer was expected.
        if refused:
            return {
                "actual_response": answer,
                "result": "FAILURE",
                "notes": "Incorrectly refused a question covered by the policies."
            }

        return {
            "actual_response": answer,
            "result": "REVIEW",
            "notes": "Check factual accuracy and source citation against the policy documents."
        }

    except HTTPError as error:
        return {
            "actual_response": "",
            "result": "FAILURE",
            "notes": f"HTTP error: {error.code}"
        }

    except (URLError, TimeoutError) as error:
        return {
            "actual_response": "",
            "result": "FAILURE",
            "notes": f"Could not reach the API: {error}"
        }

    except (json.JSONDecodeError, KeyError) as error:
        return {
            "actual_response": "",
            "result": "FAILURE",
            "notes": f"Invalid API response: {error}"
        }


def main():
    results = []

    for test in test_questions:
        print(f"Running question {test['id']}/15...")

        outcome = evaluate_question(test)

        results.append({
            "id": test["id"],
            "question": test["question"],
            "expected_behavior": test["expected"],
            "actual_response": outcome["actual_response"],
            "result": outcome["result"],
            "notes": outcome["notes"]
        })

    with open(RESULTS_FILE, "w", newline="", encoding="utf-8") as file:
        fieldnames = [
            "id",
            "question",
            "expected_behavior",
            "actual_response",
            "result",
            "notes"
        ]

        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    passed = sum(r["result"] == "PASS" for r in results)
    failed = sum(r["result"] == "FAILURE" for r in results)
    review = sum(r["result"] == "REVIEW" for r in results)

    print("\nEvaluation completed.")
    print(f"Total questions: {len(results)}")
    print(f"Passed automatically: {passed}")
    print(f"Failures: {failed}")
    print(f"Require manual review: {review}")
    print(f"\nResults saved to: {RESULTS_FILE}")


if __name__ == "__main__":
    main()
