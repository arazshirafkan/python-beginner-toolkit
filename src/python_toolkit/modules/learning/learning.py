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
    Lesson(
        "classes",
        "Classes and object-oriented design",
        "intermediate",
        "Model related state and behavior with classes and objects.",
        ("modules",),
        (
            _s(
                "Classes and instances",
                "A class defines a new type. Calling it creates an instance with its own state.",
            ),
            _s(
                "Initialization and self",
                "__init__ initializes an instance. self refers to the instance "
                "receiving a method call.",
            ),
            _s(
                "Composition before inheritance",
                "Composition builds objects from other objects. Prefer it when a has-a "
                "relationship "
                "is clearer than an is-a relationship.",
            ),
        ),
        (
            Exercise(
                "classes-1",
                "Which method commonly initializes a new instance?",
                "exact",
                "__init__",
            ),
            Exercise(
                "classes-2",
                "What does self refer to inside an instance method?",
                "choice",
                "a",
                (("a", "The current instance"), ("b", "The parent class"), ("c", "The module")),
            ),
            Exercise(
                "classes-3",
                "Which design approach combines objects instead of extending a base class?",
                "exact",
                "composition",
            ),
        ),
    ),
    Lesson(
        "comprehensions",
        "Comprehensions and expressive iteration",
        "intermediate",
        "Build collections with readable, bounded comprehension expressions.",
        ("loops", "functions"),
        (
            _s(
                "List comprehensions",
                "[expression for item in iterable] creates a list from an iterable.",
            ),
            _s(
                "Filtering",
                "Add if after the iterable to include only items matching a condition.",
            ),
            _s(
                "Generator expressions",
                "Parenthesized generator expressions produce values lazily instead of "
                "building a full list.",
            ),
        ),
        (
            Exercise(
                "comprehensions-1",
                "Which brackets create a list comprehension?",
                "choice",
                "b",
                (("a", "{}"), ("b", "[]"), ("c", "()")),
            ),
            Exercise(
                "comprehensions-2",
                "What is the main memory advantage of a generator expression?",
                "exact",
                "lazy",
            ),
            Exercise(
                "comprehensions-3",
                "What does [n * 2 for n in range(3)] produce?",
                "exact",
                "[0, 2, 4]",
            ),
        ),
    ),
    Lesson(
        "file-io",
        "Files, paths, and safe resource handling",
        "intermediate",
        "Read and write text files using explicit encodings and pathlib.",
        ("modules",),
        (
            _s(
                "Path objects",
                "pathlib.Path represents filesystem paths and offers cross-platform operations.",
            ),
            _s(
                "Text encodings",
                "Specify encoding='utf-8' when reading or writing text to avoid "
                "platform-default surprises.",
            ),
            _s(
                "Context managers",
                "with open(...) as handle closes the file even when an exception occurs.",
            ),
        ),
        (
            Exercise(
                "file-io-1",
                "Which standard-library module provides Path?",
                "exact",
                "pathlib",
            ),
            Exercise(
                "file-io-2",
                "Which encoding is a good explicit default for portable text?",
                "exact",
                "utf-8",
            ),
            Exercise(
                "file-io-3",
                "Which keyword begins a context-managed block?",
                "exact",
                "with",
            ),
        ),
    ),
    Lesson(
        "testing",
        "Testing with pytest and test design",
        "intermediate",
        "Write small deterministic tests and isolate external effects.",
        ("classes",),
        (
            _s(
                "Arrange, act, assert",
                "Prepare inputs, call the behavior, then assert the observable result.",
            ),
            _s(
                "Parametrization",
                "Parameterized tests run the same behavior against several input cases.",
            ),
            _s(
                "Isolation",
                "Use temporary directories and controlled fakes for filesystem, time, and "
                "network boundaries.",
            ),
        ),
        (
            Exercise(
                "testing-1",
                "Which pytest helper checks that code raises an exception?",
                "exact",
                "raises",
            ),
            Exercise(
                "testing-2",
                "Which pytest fixture provides a temporary directory?",
                "exact",
                "tmp_path",
            ),
            Exercise(
                "testing-3",
                "What should a deterministic unit test avoid depending on?",
                "choice",
                "c",
                (
                    ("a", "Explicit inputs"),
                    ("b", "Assertions"),
                    ("c", "Uncontrolled network state"),
                ),
            ),
        ),
    ),
    Lesson(
        "typing",
        "Type hints and static analysis",
        "intermediate",
        "Use annotations to make interfaces easier to understand and check.",
        ("functions", "classes"),
        (
            _s(
                "Annotations",
                "Parameter and return annotations describe expected shapes; Python does not "
                "enforce them automatically.",
            ),
            _s(
                "Optional values",
                "Use T | None when a value may be absent, and handle the None case explicitly.",
            ),
            _s(
                "Static checking",
                "A type checker can find inconsistent calls without executing the program.",
            ),
        ),
        (
            Exercise(
                "typing-1",
                "Which annotation means an integer or None in modern Python?",
                "exact",
                "int | None",
            ),
            Exercise(
                "typing-2",
                "Do Python type hints enforce types at runtime by themselves?",
                "choice",
                "b",
                (("a", "Yes"), ("b", "No")),
            ),
            Exercise(
                "typing-3",
                "What kind of tool checks annotations without running the program?",
                "exact",
                "type checker",
            ),
        ),
    ),
    Lesson(
        "context-managers",
        "Context managers and reliable cleanup",
        "advanced",
        "Manage resources with predictable setup and teardown.",
        ("file-io", "classes"),
        (
            _s(
                "The context manager protocol",
                "__enter__ prepares a resource and __exit__ handles cleanup when the with "
                "block ends.",
            ),
            _s(
                "The contextlib module",
                "contextlib.contextmanager can express a context manager around a generator "
                "and try/finally.",
            ),
            _s(
                "Exception behavior",
                "Cleanup must run on both normal and exceptional exits. Suppressing an "
                "exception should be deliberate.",
            ),
        ),
        (
            Exercise(
                "context-managers-1",
                "Which method runs when a with block exits?",
                "exact",
                "__exit__",
            ),
            Exercise(
                "context-managers-2",
                "Which standard-library module provides contextmanager?",
                "exact",
                "contextlib",
            ),
            Exercise(
                "context-managers-3",
                "Should cleanup run when the with block raises?",
                "choice",
                "a",
                (("a", "Yes"), ("b", "No")),
            ),
        ),
    ),
    Lesson(
        "asyncio",
        "Asynchronous programming with asyncio",
        "advanced",
        "Understand cooperative concurrency for I/O-bound workloads.",
        ("comprehensions", "context-managers"),
        (
            _s(
                "Coroutines",
                "async def defines a coroutine function. Calling it creates a coroutine "
                "object; await drives it.",
            ),
            _s(
                "The event loop",
                "asyncio schedules coroutines cooperatively. A task yields control when it awaits.",
            ),
            _s(
                "Concurrency limits",
                "Async code is useful for concurrent I/O, not automatic CPU parallelism. "
                "Bound task counts and handle cancellation.",
            ),
        ),
        (
            Exercise(
                "asyncio-1",
                "Which keyword waits for an awaitable result?",
                "exact",
                "await",
            ),
            Exercise(
                "asyncio-2",
                "Does asyncio automatically make CPU-bound Python code parallel?",
                "choice",
                "b",
                (("a", "Yes"), ("b", "No")),
            ),
            Exercise(
                "asyncio-3",
                "Which standard-library module provides the event-loop API?",
                "exact",
                "asyncio",
            ),
        ),
    ),
    Lesson(
        "packaging",
        "Project packaging and virtual environments",
        "advanced",
        "Create isolated environments and understand installable Python projects.",
        ("testing", "typing"),
        (
            _s(
                "Virtual environments",
                "python -m venv .venv creates an isolated environment for a project.",
            ),
            _s(
                "Project metadata",
                "pyproject.toml describes build configuration, project metadata, dependencies, "
                "and tool settings.",
            ),
            _s(
                "Reproducible installs",
                "Declare dependencies and use a deliberate lock or constraints strategy for "
                "repeatable environments.",
            ),
        ),
        (
            Exercise(
                "packaging-1",
                "Which command creates a standard-library virtual environment?",
                "exact",
                "python -m venv",
            ),
            Exercise(
                "packaging-2",
                "Which file is the modern standard home for Python project metadata?",
                "exact",
                "pyproject.toml",
            ),
            Exercise(
                "packaging-3",
                "Should unrelated projects share one global dependency environment?",
                "choice",
                "b",
                (("a", "Yes"), ("b", "No")),
            ),
        ),
    ),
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
