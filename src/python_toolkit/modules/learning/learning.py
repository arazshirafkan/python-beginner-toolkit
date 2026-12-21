"""Structured offline Python lessons, exercises, assessment, and progress rules."""
from dataclasses import dataclass
from python_toolkit.core.errors import ValidationError

@dataclass(frozen=True, slots=True)
class LessonSection:
    heading: str
    content: str

@dataclass(frozen=True, slots=True)
class Exercise:
    id: str
    prompt: str
    answer_type: str
    expected_answer: str
    choices: tuple[tuple[str, str], ...] = ()

@dataclass(frozen=True, slots=True)
class Lesson:
    id: str
    title: str
    level: str
    summary: str
    prerequisites: tuple[str, ...]
    sections: tuple[LessonSection, ...]
    exercises: tuple[Exercise, ...]

@dataclass(frozen=True, slots=True)
class AssessmentItem:
    exercise_id: str
    is_correct: bool
    feedback: str

@dataclass(frozen=True, slots=True)
class AssessmentResult:
    lesson_id: str
    items: tuple[AssessmentItem, ...]
    correct_count: int
    total_count: int
    score_percent: float
    passed: bool

@dataclass(frozen=True, slots=True)
class LessonProgress:
    lesson_id: str
    attempts: int = 0
    best_score_percent: float = 0.0
    completed: bool = False

@dataclass(frozen=True, slots=True)
class LearningProgress:
    lessons: tuple[LessonProgress, ...] = ()

def _s(heading: str, content: str) -> LessonSection:
    return LessonSection(heading, content)

LESSONS: tuple[Lesson, ...] = (
    Lesson("basics", "Python foundations", "beginner",
        "Statements, expressions, comments, and reading code.", (), (
        _s("Statements and expressions",
            "A statement performs an action. An expression produces a value, such as 2 + 3."),
        _s("Comments", "A # starts a comment. Python ignores the rest of that line."),
        _s("Reading code",
            "Python executes a script from top to bottom unless control flow changes the order."),
    ), (
        Exercise("basics-1", "Which expression produces 5?", "choice", "b", (("a", "2 * 3"),
            ("b", "2 + 3"), ("c", "2 ** 3"))),
        Exercise("basics-2", "Which character begins a single-line comment?", "exact", "#"),
    )),
    Lesson("variables", "Variables and basic types", "beginner",
        "Assignment and common built-in types.", ("basics",), (
        _s("Assignment", "Use = to bind a name to an object, for example age = 22."),
        _s("Common types",
            "int represents integers, float decimal numbers, str text, and bool True or False."),
        _s("Type inspection", "type(value) returns the object's type. Names are case-sensitive."),
    ), (
        Exercise("variables-1", "What is the type of 'hello'?", "choice", "b", (("a", "int"),
            ("b", "str"), ("c", "bool"))),
        Exercise("variables-2", "What is the type name of 42?", "exact", "int"),
        Exercise("variables-3", "What is the type of 3.5?", "exact", "float"),
    )),
    Lesson("operators", "Operators and expressions", "beginner",
        "Arithmetic, comparison, and logical operators.", ("variables",), (
        _s("Arithmetic",
            "+ adds, - subtracts, * multiplies, / divides, "
            "// floors division, % gives a remainder, and ** raises a power.",
        ),
        _s("Comparisons", "==, !=, <, <=, >, and >= produce Boolean results."),
        _s("Logic", "and, or, and not combine or invert Boolean expressions."),
    ), (
        Exercise("operators-1", "What is 17 // 5?", "numeric", "3"),
        Exercise("operators-2", "Which operator checks equality?", "choice", "a", (("a", "=="),
            ("b", "="), ("c", "!="))),
        Exercise("operators-3", "What is 2 ** 3?", "numeric", "8"),
    )),
    Lesson("strings", "Working with strings", "beginner",
        "Create, inspect, format, and transform text.", ("variables",), (
        _s("Strings", "Text is represented by str and can use single or double quotes."),
        _s("Methods", "lower(), upper(), and strip() return transformed strings."),
        _s("f-strings", "f'Hello {name}' inserts the value of name into a string."),
    ), (
        Exercise("strings-1", "Which method converts text to lowercase?", "exact", "lower"),
        Exercise("strings-2", "What does len('cat') return?", "numeric", "3"),
    )),
    Lesson("collections", "Lists, tuples, and dictionaries", "beginner",
        "Choose a collection and access its elements.", ("variables", "strings"), (
        _s("Lists", "Lists are ordered and mutable. Indexing starts at zero."),
        _s("Tuples", "Tuples are ordered and immutable."),
        _s("Dictionaries", "Dictionaries map unique keys to values."),
    ), (
        Exercise("collections-1", "Which collection is mutable and ordered?", "choice", "a",
            (("a", "list"), ("b", "tuple"), ("c", "str"))),
        Exercise("collections-2", "What is the first index in a Python list?", "numeric", "0"),
        Exercise("collections-3", "Which braces create a dictionary literal?", "exact", "{}"),
    )),
    Lesson("conditions", "Conditions and branching", "beginner",
        "Branch with if, elif, and else.", ("operators",), (
        _s("if", "An if statement runs its indented block when its condition is truthy."),
        _s("elif and else", "elif checks another condition; else handles the remaining case."),
        _s("Indentation", "Indentation defines blocks in Python and must be consistent."),
    ), (
        Exercise("conditions-1", "Which keyword starts a conditional branch?", "exact", "if"),
        Exercise("conditions-2", "What Boolean value represents false?", "exact", "False"),
    )),
    Lesson("loops", "Loops and iteration", "beginner",
        "Repeat work with for and while, and control loops.", ("conditions", "collections"), (
        _s("for", "for iterates over items in an iterable, such as a list or range."),
        _s("while", "while repeats as long as its condition remains true."),
        _s("Loop control", "break exits a loop; continue skips to its next iteration."),
    ), (
        Exercise("loops-1", "Which loop commonly iterates over a list?", "exact", "for"),
        Exercise("loops-2", "Which keyword exits a loop immediately?", "exact", "break"),
        Exercise("loops-3", "How many values are produced by range(4)?", "numeric", "4"),
    )),
    Lesson("functions", "Functions and parameters", "beginner",
        "Define reusable functions and return results.", ("conditions", "loops"), (
        _s("Definition",
            "def introduces a function definition followed by a name and parameter list."),
        _s("Return values",
            "return sends a result back. print displays text but does not replace return."),
        _s("Parameters",
            "Parameters receive values supplied as arguments when the function is called."),
    ), (
        Exercise("functions-1", "Which keyword defines a function?", "exact", "def"),
        Exercise("functions-2", "Which keyword sends a value back?", "exact", "return"),
        Exercise("functions-3", "Does print() automatically return displayed text?", "choice",
            "b", (("a", "Yes"), ("b", "No"))),
    )),
    Lesson("modules", "Modules, imports, and errors", "intermediate",
        "Organize code into modules and handle exceptions.", ("functions",), (
        _s("Modules", "A module is a Python file. import makes its names available."),
        _s("Imports",
            "Prefer explicit imports and avoid executing a script merely to inspect its contents."),
        _s("Exceptions",
            "try and except handle expected runtime errors; catch specific exception types."),
    ), (
        Exercise("modules-1", "Which keyword loads a module?", "exact", "import"),
        Exercise("modules-2", "Which block handles an exception?", "exact", "except"),
        Exercise("modules-3", "What is the usual extension of a Python source file?", "exact",
            ".py"),
    )),
)

def list_lessons() -> tuple[Lesson, ...]:
    return LESSONS

def get_lesson(lesson_id: str) -> Lesson:
    for lesson in LESSONS:
        if lesson.id == lesson_id:
            return lesson
    raise ValidationError(f"Unknown lesson '{lesson_id}'.")

def available_lessons(progress: LearningProgress | None = None) -> tuple[Lesson, ...]:
    completed = {
        item.lesson_id
        for item in (progress or LearningProgress()).lessons
        if item.completed
    }
    return tuple(
        lesson for lesson in LESSONS
        if all(req in completed for req in lesson.prerequisites)
    )

def _answer(value: object, answer_type: str, exercise_id: str) -> str:
    if isinstance(value, bool):
        normalized = str(value)
    elif isinstance(value, (str, int, float)):
        normalized = str(value).strip()
    else:
        raise ValidationError(f"Answer for '{exercise_id}' must be text or a number.")
    if answer_type == "numeric":
        try:
            number = float(normalized)
        except ValueError as error:
            raise ValidationError(f"Answer for '{exercise_id}' must be numeric.") from error
        if number != number or number in (float("inf"), float("-inf")):
            raise ValidationError(f"Answer for '{exercise_id}' must be finite.")
        return str(number)
    return normalized.casefold()

def assess_answers(lesson_id: str, answers: object) -> AssessmentResult:
    """Compare answer data only; never evaluate or execute submitted source code."""
    lesson = get_lesson(lesson_id)
    if not isinstance(answers, dict):
        raise ValidationError("Answers must be a JSON object mapping exercise IDs to answers.")
    known = {exercise.id for exercise in lesson.exercises}
    unknown = set(answers) - known
    if unknown:
        raise ValidationError(f"Unknown exercise ID(s): {', '.join(sorted(unknown))}.")
    items = []
    for exercise in lesson.exercises:
        if exercise.id not in answers:
            items.append(AssessmentItem(exercise.id, False, "No answer supplied."))
            continue
        actual = _answer(answers[exercise.id], exercise.answer_type, exercise.id)
        expected = _answer(exercise.expected_answer, exercise.answer_type, exercise.id)
        correct = actual == expected
        items.append(AssessmentItem(exercise.id, correct,
            "Correct." if correct else "Review this topic and try again."))
    count = sum(item.is_correct for item in items)
    total = len(items)
    score = count / total * 100 if total else 0.0
    return AssessmentResult(lesson.id, tuple(items), count, total, score, count == total)

def record_attempt(progress: LearningProgress, result: AssessmentResult) -> LearningProgress:
    existing = {item.lesson_id: item for item in progress.lessons}
    previous = existing.get(result.lesson_id, LessonProgress(result.lesson_id))
    existing[result.lesson_id] = LessonProgress(
        result.lesson_id, previous.attempts + 1,
        max(previous.best_score_percent, result.score_percent),
        previous.completed or result.passed,
    )
    ordered = tuple(
        existing[lesson.id] for lesson in LESSONS if lesson.id in existing
    )
    return LearningProgress(ordered)
