# Python Learning Lab

The Learning Lab is an offline, terminal-first curriculum for beginner-to-intermediate Python.

## Curriculum

1. basics: statements, expressions, comments, and reading code
2. variables: assignment and common built-in types
3. operators: arithmetic, comparison, and Boolean operators
4. strings: string values, methods, and f-strings
5. collections: lists, tuples, and dictionaries
6. conditions: if, elif, else, and indentation
7. loops: for, while, break, and continue
8. functions: definitions, parameters, and return values
9. modules: imports, modules, and exceptions

The module exposes prerequisite-aware available_lessons(progress). Phase 7 stores progress only in immutable in-memory data structures; local persistence belongs to Phase 8.

## CLI

```bash
python -m python_toolkit learn list
python -m python_toolkit learn lesson basics
python -m python_toolkit learn quiz basics --answers '{"basics-1":"b","basics-2":"#"}'
```

A quiz reports a score, per-exercise correctness, and whether the lesson is complete. All exercises must be correct for an attempt to mark the lesson complete.

Answer objects must contain known exercise IDs. Missing answers count as incorrect; unknown IDs and unsupported answer types are rejected. Numeric answers are parsed as finite numbers. Text answers are trimmed and compared case-insensitively.

## Safety boundary

Quiz submissions are data, not Python programs. The Learning Lab does not use eval, exec, subprocesses, dynamic imports, or an interpreter to run submitted answers. It supports multiple-choice, exact-text, and numeric comparisons only. It does not claim to grade arbitrary code or provide a code-execution sandbox.

## Progress model

LearningProgress and LessonProgress are immutable data models. record_attempt returns a new snapshot with attempt count, best score, and completion status. No progress is written to disk in this phase.
