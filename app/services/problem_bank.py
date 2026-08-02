from app.schemas.generator import GeneratedProblem

STATIC_PROBLEM_BANK = {
    "syntax": GeneratedProblem(
        problem_type="mcq",
        topic_tag="syntax",
        difficulty_hint="remedial_bypass",
        utility_score=0.0,
        question="Which of the following is the correct syntax for a main function in C?",
        options=[
            {"text": "int main() {}", "is_correct": True},
            {"text": "void main() {}", "is_correct": False},
            {"text": "def main() {}", "is_correct": False},
            {"text": "function main() {}", "is_correct": False}
        ]
    ),
    "pointers": GeneratedProblem(
        problem_type="code",
        topic_tag="pointers",
        difficulty_hint="remedial_bypass",
        utility_score=0.0,
        question="Write a function `void swap(int *a, int *b)` that swaps the values of two integers using pointers. Print the swapped values space separated.",
        optimal_solution="#include <stdio.h>\nvoid swap(int *a, int *b) { int temp = *a; *a = *b; *b = temp; }\nint main() { int x, y; scanf(\"%d %d\", &x, &y); swap(&x, &y); printf(\"%d %d\", x, y); return 0; }",
        test_cases=[{"stdin": "5 10", "expected_stdout": "10 5"}]
    ),
    "arrays": GeneratedProblem(
        problem_type="code",
        topic_tag="arrays",
        difficulty_hint="remedial_bypass",
        utility_score=0.0,
        question="Given an array of 3 integers, print their sum. The input will be 3 integers separated by spaces.",
        optimal_solution="#include <stdio.h>\nint main() { int a, b, c; scanf(\"%d %d %d\", &a, &b, &c); printf(\"%d\", a + b + c); return 0; }",
        test_cases=[{"stdin": "1 2 3", "expected_stdout": "6"}]
    ),
    "strings": GeneratedProblem(
        problem_type="code",
        topic_tag="strings",
        difficulty_hint="remedial_bypass",
        utility_score=0.0,
        question="Write a program to print a string.",
        optimal_solution="#include <stdio.h>\nint main() { printf(\"hello\"); return 0; }",
        test_cases=[{"stdin": "", "expected_stdout": "hello"}]
    )
}

def get_remedial_problem(topic_tag: str) -> GeneratedProblem:
    # Default to arrays if topic not found
    return STATIC_PROBLEM_BANK.get(topic_tag, STATIC_PROBLEM_BANK["arrays"])
