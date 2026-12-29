"""Optional Tkinter desktop interface over the shared toolkit domain modules."""

from __future__ import annotations

import json

from python_toolkit.cli.localization import translate
from python_toolkit.core.errors import ToolkitError
from python_toolkit.core.registry import create_default_registry
from python_toolkit.modules.learning.learning import list_lessons, assess_answers
from python_toolkit.modules.learning.storage import ProgressStore, default_database_path


def main() -> int:
    """Launch the optional desktop interface."""
    try:
        import tkinter as tk
        from tkinter import messagebox, ttk
    except ImportError as error:
        raise RuntimeError(
            "Tkinter is unavailable. Install your operating system's Tk support "
            "or use the Python Toolkit CLI."
        ) from error

    root = tk.Tk()
    root.title("Python Beginner Toolkit")
    root.minsize(760, 560)
    root.geometry("980x700")
    style = ttk.Style(root)
    if "clam" in style.theme_names():
        style.theme_use("clam")
    default_background = style.lookup("TFrame", "background")
    default_foreground = style.lookup("TLabel", "foreground")
    high_contrast = tk.BooleanVar(value=False)

    language = tk.StringVar(value="en")
    notebook = ttk.Notebook(root)
    notebook.pack(fill="both", expand=True, padx=12, pady=12)

    dashboard = ttk.Frame(notebook, padding=20)
    tools_page = ttk.Frame(notebook, padding=16)
    learning_page = ttk.Frame(notebook, padding=16)
    notebook.add(dashboard, text="Dashboard")
    notebook.add(tools_page, text="Tools")
    notebook.add(learning_page, text="Learning Lab")

    title_label = ttk.Label(dashboard, text="", font=("TkDefaultFont", 18, "bold"))
    title_label.pack(anchor="w", pady=(0, 10))
    description_label = ttk.Label(
        dashboard,
        text="A local-first workspace for learning Python and using practical tools.",
        wraplength=680,
    )
    description_label.pack(anchor="w", pady=(0, 16))

    tool_count = len(create_default_registry().list_tools())
    lesson_count = len(list_lessons())
    metrics = ttk.Label(
        dashboard,
        text=f"Available tools: {tool_count}    Learning lessons: {lesson_count}",
    )
    metrics.pack(anchor="w", pady=8)
    ttk.Label(
        dashboard,
        text="Your learning data stays in the local SQLite database unless you export it.",
        wraplength=680,
    ).pack(anchor="w", pady=8)

    language_row = ttk.Frame(dashboard)
    language_row.pack(anchor="w", pady=16)
    language_label = ttk.Label(language_row, text="Language")
    language_label.pack(side="left", padx=(0, 8))
    language_picker = ttk.Combobox(
        language_row, textvariable=language, values=("en", "fa"),
        state="readonly", width=8,
    )
    language_picker.pack(side="left")

    ttk.Label(tools_page, text="Search tools").pack(anchor="w")
    tool_search = tk.Entry(tools_page)
    tool_search.pack(fill="x", pady=(0, 10))
    tool_body = ttk.Frame(tools_page)
    tool_body.pack(fill="both", expand=True)
    tool_body.columnconfigure(0, weight=1)
    tool_body.columnconfigure(1, weight=3)
    tool_body.rowconfigure(0, weight=1)
    tool_list = tk.Listbox(tool_body, exportselection=False)
    tool_list.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
    tool_details = tk.Text(tool_body, wrap="word", height=12)
    tool_details.grid(row=0, column=1, sticky="nsew")
    tool_details.configure(state="disabled")
    tool_catalogue = create_default_registry().list_tools()

    def focus_tool_search(_event: object) -> None:
        notebook.select(tools_page)  # type: ignore[no-untyped-call]
        tool_search.focus_set()

    root.bind(
        "<Control-Key-1>",
        lambda _event: notebook.select(dashboard),  # type: ignore[no-untyped-call]
    )
    root.bind(
        "<Control-Key-2>",
        lambda _event: notebook.select(tools_page),  # type: ignore[no-untyped-call]
    )
    root.bind(
        "<Control-Key-3>",
        lambda _event: notebook.select(learning_page),  # type: ignore[no-untyped-call]
    )
    root.bind("<Control-Key-f>", focus_tool_search)
    visible_tools = list(tool_catalogue)

    def render_tools(_event: object | None = None) -> None:
        query = tool_search.get().strip().casefold()
        nonlocal visible_tools
        visible_tools = [
            item for item in tool_catalogue
            if query in item.key.casefold()
            or query in item.name.casefold()
            or query in item.description.casefold()
        ]
        tool_list.delete(0, tk.END)
        for item in visible_tools:
            tool_list.insert(tk.END, f"{item.name} ({item.key})")
        if visible_tools:
            tool_list.selection_set(0)
            show_tool()

    def show_tool(_event: object | None = None) -> None:
        selection = tool_list.curselection()  # type: ignore[no-untyped-call]
        if not selection or selection[0] >= len(visible_tools):
            return
        selected = visible_tools[selection[0]]
        tool_details.configure(state="normal")
        tool_details.delete("1.0", tk.END)
        tool_details.insert(
            tk.END,
            f"{selected.name}\n\n{selected.description}\n\n"
            f"Command: python -m python_toolkit {selected.key}\n"
            f"Category: {selected.category}\nVersion: {selected.version}",
        )
        apply_text_direction(tool_details, language.get())
        tool_details.configure(state="disabled")

    tool_search.bind("<KeyRelease>", render_tools)
    tool_list.bind("<<ListboxSelect>>", show_tool)
    render_tools()

    learning_body = ttk.Frame(learning_page)
    learning_body.pack(fill="both", expand=True)
    learning_body.columnconfigure(0, weight=1)
    learning_body.columnconfigure(1, weight=3)
    learning_body.rowconfigure(0, weight=1)
    lesson_list = tk.Listbox(learning_body, exportselection=False)
    lesson_list.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
    lesson_panel = ttk.Frame(learning_body)
    lesson_panel.grid(row=0, column=1, sticky="nsew")
    lesson_panel.columnconfigure(0, weight=1)
    lesson_panel.rowconfigure(0, weight=1)
    lesson_content = tk.Text(lesson_panel, wrap="word", height=14)
    lesson_content.grid(row=0, column=0, sticky="nsew")
    lesson_content.configure(state="disabled")
    ttk.Label(
        lesson_panel,
        text="Quiz answers (JSON object, for example: {\"basics-1\": \"b\"})",
        wraplength=600,
    ).grid(row=1, column=0, sticky="w", pady=(10, 4))
    answers_input = tk.Entry(lesson_panel)
    answers_input.grid(row=2, column=0, sticky="ew")
    assessment_result = ttk.Label(lesson_panel, text="", wraplength=600)
    assessment_result.grid(row=3, column=0, sticky="w", pady=8)
    def apply_text_direction(widget: tk.Text, selected_language: str) -> None:
        widget.tag_configure("rtl", justify="right")
        widget.tag_configure("ltr", justify="left")
        widget.tag_remove("rtl", "1.0", tk.END)
        widget.tag_remove("ltr", "1.0", tk.END)
        widget.tag_add("rtl" if selected_language == "fa" else "ltr", "1.0", tk.END)

    contrast_widgets = (
        tool_search, tool_list, tool_details,
        lesson_list, lesson_content, answers_input,
    )
    original_widget_colors = {
        widget: {
            option: widget.cget(option)
            for option in (
                "background", "foreground", "insertbackground",
                "selectbackground", "selectforeground",
            )
            if option in widget.keys()
        }
        for widget in contrast_widgets
    }

    def apply_contrast() -> None:
        if high_contrast.get():
            root.configure(background="#000000")
            style.configure(".", background="#000000", foreground="#ffffff")
            style.configure("TNotebook", background="#000000")
            style.configure(
                "TNotebook.Tab", background="#000000", foreground="#ffffff"
            )
            style.map("TNotebook.Tab", background=[("selected", "#333333")])
            for widget in contrast_widgets:
                widget.configure(background="#000000", foreground="#ffffff")
                if isinstance(widget, (tk.Entry, tk.Text)):
                    widget.configure(insertbackground="#ffffff")
                if isinstance(widget, (tk.Listbox, tk.Text)):
                    widget.configure(
                        selectbackground="#444444", selectforeground="#ffffff"
                    )
        else:
            for widget, colors in original_widget_colors.items():
                widget.configure(**colors)
            root.configure(background=default_background)
            style.configure(
                ".", background=default_background, foreground=default_foreground
            )
            style.configure("TNotebook", background=default_background)
            style.configure(
                "TNotebook.Tab", background=default_background,
                foreground=default_foreground,
            )
            style.map(
                "TNotebook.Tab", background=[("selected", default_background)]
            )

    ttk.Checkbutton(
        dashboard, text="High contrast", variable=high_contrast,
        command=apply_contrast,
    ).pack(anchor="w", pady=6)
    ttk.Label(
        dashboard,
        text="Keyboard: Ctrl+1 Dashboard, Ctrl+2 Tools, Ctrl+3 Learning Lab, Ctrl+F Search",
        wraplength=680,
    ).pack(anchor="w", pady=6)

    selected_lesson_id: str | None = None
    lessons = list_lessons()
    for lesson in lessons:
        lesson_list.insert(tk.END, f"{lesson.title} [{lesson.level}]")

    def show_lesson(_event: object | None = None) -> None:
        nonlocal selected_lesson_id
        selection = lesson_list.curselection()  # type: ignore[no-untyped-call]
        if not selection:
            return
        lesson = lessons[selection[0]]
        selected_lesson_id = lesson.id
        parts = [f"{lesson.title} ({lesson.level})", "", lesson.summary, ""]
        for section in lesson.sections:
            parts.extend((section.heading, section.content, ""))
        parts.append("Exercises:")
        for exercise in lesson.exercises:
            parts.append(f"- {exercise.id}: {exercise.prompt}")
            parts.extend(f"  {key}) {value}" for key, value in exercise.choices)
        lesson_content.configure(state="normal")
        lesson_content.delete("1.0", tk.END)
        lesson_content.insert(tk.END, "\n".join(parts))
        apply_text_direction(lesson_content, language.get())
        lesson_content.configure(state="disabled")
        assessment_result.configure(text="")

    def assess_selected_lesson() -> None:
        if selected_lesson_id is None:
            messagebox.showinfo("Learning Lab", "Select a lesson first.")
            return
        try:
            answers = json.loads(answers_input.get())
            result = assess_answers(selected_lesson_id, answers)
            saved = ProgressStore(default_database_path()).record_assessment(result)
            progress = next(item for item in saved.lessons if item.lesson_id == selected_lesson_id)
            assessment_result.configure(
                text=f"Score: {result.score_percent:.1f}% | "
                f"Best: {progress.best_score_percent:.1f}% | "
                f"Attempts: {progress.attempts}"
            )
        except (json.JSONDecodeError, ToolkitError, OSError, ValueError) as error:
            messagebox.showerror("Assessment", str(error))

    lesson_list.bind("<<ListboxSelect>>", show_lesson)
    ttk.Button(
        lesson_panel, text="Assess answers safely", command=assess_selected_lesson
    ).grid(row=4, column=0, sticky="w", pady=6)

    def update_language(_event: object | None = None) -> None:
        selected = language.get()
        root.title(translate("welcome", selected))
        title_label.configure(text=translate("welcome", selected))
        language_label.configure(text="زبان" if selected == "fa" else "Language")
        if selected == "fa":
            root.tk.call("tk", "scaling", 1.15)
            tool_search.configure(justify="right")
            answers_input.configure(justify="right")
            apply_text_direction(tool_details, selected)
            apply_text_direction(lesson_content, selected)
            title_label.configure(anchor="e")
            description_label.configure(anchor="e", justify="right")
            metrics.configure(anchor="e")
        else:
            root.tk.call("tk", "scaling", 1.0)
            tool_search.configure(justify="left")
            answers_input.configure(justify="left")
            apply_text_direction(tool_details, selected)
            apply_text_direction(lesson_content, selected)
            title_label.configure(anchor="w")
            description_label.configure(anchor="w", justify="left")
            metrics.configure(anchor="w")

    language_picker.bind("<<ComboboxSelected>>", update_language)
    update_language()
    root.mainloop()
    return 0
