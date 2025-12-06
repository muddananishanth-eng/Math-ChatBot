import sys
import os

# Add backend root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from utils.validator import QuestionValidator


def test_validator():
    print("Initializing validator...\n")

    validator = QuestionValidator()

    tests = [
        "hello world",
        "What is the derivative of x^2?",
        "Solve x^2 + 5x + 6 = 0",
        "Integrate sin(x) dx",
        "Weather today?"
    ]

    for idx, q in enumerate(tests, start=1):
        print("=" * 60)
        print(f"TEST {idx}: {q}")
        print("=" * 60)

        try:
            result = validator.validate(q)
            print(f"Is Valid: {result.is_valid}")
            print(f"Reason: {result.reason}\n")
        except Exception as e:
            print(f"❌ ERROR: {e}\n")


if __name__ == "__main__":
    try:
        test_validator()
    except Exception as e:
        print(f"\n❌ FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
