"""Графический интерфейс приложения на Tkinter."""

from __future__ import annotations

import tkinter as tk
from datetime import date
from tkinter import filedialog, messagebox, ttk

from .database import DatabaseError, NotFoundError
from .models import ValidationError
from .services import UniversityService

COLORS = {
    "primary": "#102a43",
    "primary_light": "#1c4a72",
    "accent": "#13a89e",
    "accent_hover": "#0f8f87",
    "background": "#eef3f8",
    "surface": "#ffffff",
    "muted": "#71849a",
    "border": "#d7e2ec",
    "text": "#203349",
    "danger": "#c0392b",
    "success": "#1e8449",
}


class Application(tk.Tk):
    """Главное окно системы учёта успеваемости."""

    def __init__(self, service: UniversityService) -> None:
        super().__init__()
        self.service = service
        self.title("Система учёта успеваемости студентов")
        self.geometry("1280x800")
        self.minsize(1080, 680)
        self.configure(background=COLORS["background"])
        self._configure_styles()
        self._student_choices: dict[str, int] = {}
        self._discipline_choices: dict[str, int] = {}
        self._build_header()
        self._build_notebook()
        self._build_status_bar()
        self.refresh_all()

    # ------------------------------------------------------------------
    # Оформление
    # ------------------------------------------------------------------
    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("TFrame", background=COLORS["background"])
        style.configure(
            "Card.TFrame",
            background=COLORS["surface"],
            relief="flat",
        )
        style.configure(
            "TLabel",
            background=COLORS["background"],
            foreground=COLORS["text"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "Card.TLabel",
            background=COLORS["surface"],
            foreground=COLORS["text"],
            font=("Segoe UI", 10),
        )
        style.configure(
            "Title.TLabel",
            background=COLORS["primary"],
            foreground="#ffffff",
            font=("Segoe UI Semibold", 19),
        )
        style.configure(
            "Subtitle.TLabel",
            background=COLORS["primary"],
            foreground="#aac7dd",
            font=("Segoe UI", 10),
        )
        style.configure(
            "Section.TLabel",
            background=COLORS["background"],
            foreground=COLORS["primary"],
            font=("Segoe UI Semibold", 12),
        )
        style.configure(
            "TButton",
            font=("Segoe UI", 10),
            padding=(14, 8),
            borderwidth=0,
            foreground=COLORS["primary"],
        )
        style.map("TButton", background=[("active", "#dfe9f2")])
        style.configure(
            "Primary.TButton",
            background=COLORS["primary_light"],
            foreground="#ffffff",
            font=("Segoe UI Semibold", 10),
            padding=(14, 8),
            borderwidth=0,
        )
        style.map("Primary.TButton", background=[("active", "#2a5d8c")])
        style.configure(
            "Accent.TButton",
            background=COLORS["accent"],
            foreground="#ffffff",
            font=("Segoe UI Semibold", 10),
            padding=(14, 8),
            borderwidth=0,
        )
        style.map("Accent.TButton", background=[("active", COLORS["accent_hover"])])
        style.configure(
            "Danger.TButton",
            background="#fdecea",
            foreground=COLORS["danger"],
            font=("Segoe UI", 10),
            padding=(14, 8),
            borderwidth=0,
        )
        style.map("Danger.TButton", background=[("active", "#f8d7d2")])
        style.configure(
            "Treeview",
            background=COLORS["surface"],
            fieldbackground=COLORS["surface"],
            foreground=COLORS["text"],
            rowheight=30,
            font=("Segoe UI", 10),
            borderwidth=0,
        )
        style.configure(
            "Treeview.Heading",
            background="#e6eef6",
            foreground=COLORS["primary"],
            font=("Segoe UI Semibold", 10),
            padding=(8, 8),
            borderwidth=0,
        )
        style.map(
            "Treeview",
            background=[("selected", "#bfe6e1")],
            foreground=[("selected", COLORS["primary"])],
        )
        style.configure("TNotebook", background=COLORS["background"], borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            font=("Segoe UI Semibold", 10),
            padding=(22, 12),
            background="#dbe6f0",
            foreground="#54697f",
            borderwidth=0,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", COLORS["surface"])],
            foreground=[("selected", COLORS["primary"])],
        )
        style.configure("TEntry", padding=7, fieldbackground=COLORS["surface"])
        style.configure("TCombobox", padding=6, fieldbackground=COLORS["surface"])

    def _build_header(self) -> None:
        header = tk.Frame(self, background=COLORS["primary"], height=112)
        header.pack(fill="x")
        header.pack_propagate(False)

        text_block = tk.Frame(header, background=COLORS["primary"])
        text_block.pack(side="left", padx=(28, 12), pady=18)
        ttk.Label(
            text_block,
            text="Система учёта успеваемости студентов",
            style="Title.TLabel",
        ).pack(anchor="w")
        tk.Frame(text_block, background=COLORS["accent"], height=3, width=190).pack(
            anchor="w", pady=(8, 6)
        )
        ttk.Label(
            text_block,
            text="УЧЕБНАЯ ПРАКТИКА УП.01  •  PYTHON  •  MYSQL  •  TKINTER",
            style="Subtitle.TLabel",
        ).pack(anchor="w")

        stats = tk.Frame(header, background=COLORS["primary"])
        stats.pack(side="right", padx=(8, 24))
        self.stat_labels: dict[str, tk.Label] = {}
        for key, caption in (
            ("students", "СТУДЕНТЫ"),
            ("disciplines", "ДИСЦИПЛИНЫ"),
            ("grades", "ОЦЕНКИ"),
            ("average", "СРЕДНИЙ БАЛЛ"),
        ):
            card = tk.Frame(stats, background=COLORS["surface"], padx=12, pady=7)
            card.pack(side="left", padx=4)
            tk.Frame(card, background=COLORS["accent"], height=3).pack(
                fill="x", pady=(0, 5)
            )
            value = tk.Label(
                card,
                text="—",
                background=COLORS["surface"],
                foreground=COLORS["primary"],
                font=("Segoe UI Semibold", 16),
            )
            value.pack(anchor="w")
            tk.Label(
                card,
                text=caption,
                background=COLORS["surface"],
                foreground=COLORS["muted"],
                font=("Segoe UI", 8),
            ).pack(anchor="w")
            self.stat_labels[key] = value

    def _build_status_bar(self) -> None:
        bar = tk.Frame(self, background=COLORS["primary"], height=32)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)
        dot = tk.Canvas(
            bar,
            width=12,
            height=12,
            background=COLORS["primary"],
            highlightthickness=0,
        )
        dot.create_oval(2, 2, 10, 10, fill=COLORS["accent"], outline="")
        dot.pack(side="left", padx=(18, 4))
        self.status_label = tk.Label(
            bar,
            text="Готово",
            background=COLORS["primary"],
            foreground="#dce8f4",
            font=("Segoe UI", 9),
            anchor="w",
            padx=4,
        )
        self.status_label.pack(fill="both", expand=True)

    # ------------------------------------------------------------------
    # Вкладки
    # ------------------------------------------------------------------
    def _build_notebook(self) -> None:
        container = ttk.Frame(self, padding=(18, 12, 18, 10))
        container.pack(fill="both", expand=True)
        tk.Frame(container, background=COLORS["accent"], height=3).pack(
            fill="x", pady=(0, 8)
        )
        self.notebook = ttk.Notebook(container)
        self.notebook.pack(fill="both", expand=True)
        self.students_tab = ttk.Frame(self.notebook, padding=14)
        self.disciplines_tab = ttk.Frame(self.notebook, padding=14)
        self.grades_tab = ttk.Frame(self.notebook, padding=14)
        self.reports_tab = ttk.Frame(self.notebook, padding=14)
        self.notebook.add(self.students_tab, text="Студенты")
        self.notebook.add(self.disciplines_tab, text="Дисциплины")
        self.notebook.add(self.grades_tab, text="Оценки")
        self.notebook.add(self.reports_tab, text="Отчёты")
        self._build_students_tab()
        self._build_disciplines_tab()
        self._build_grades_tab()
        self._build_reports_tab()

    # ------------------------------------------------------------------
    # Студенты
    # ------------------------------------------------------------------
    def _build_students_tab(self) -> None:
        ttk.Label(self.students_tab, text="Студенты", style="Section.TLabel").pack(
            anchor="w", pady=(0, 8)
        )
        toolbar = ttk.Frame(self.students_tab)
        toolbar.pack(fill="x", pady=(0, 10))
        ttk.Label(toolbar, text="Поиск:").pack(side="left")
        self.student_search = tk.StringVar()
        search_entry = ttk.Entry(toolbar, textvariable=self.student_search, width=26)
        search_entry.pack(side="left", padx=(6, 14))
        search_entry.bind("<Return>", lambda _event: self.refresh_students())
        ttk.Label(toolbar, text="Группа:").pack(side="left")
        self.student_group_filter = tk.StringVar(value="Все группы")
        self.student_group_box = ttk.Combobox(
            toolbar,
            textvariable=self.student_group_filter,
            state="readonly",
            width=18,
        )
        self.student_group_box.pack(side="left", padx=(6, 10))
        self.student_group_box.bind(
            "<<ComboboxSelected>>", lambda _event: self.refresh_students()
        )
        ttk.Button(
            toolbar, text="Найти", command=self.refresh_students
        ).pack(side="left")
        ttk.Button(
            toolbar,
            text="Сбросить",
            command=self._reset_student_filters,
        ).pack(side="left", padx=(6, 0))
        ttk.Button(
            toolbar,
            text="+ Добавить студента",
            style="Accent.TButton",
            command=self.add_student,
        ).pack(side="right")

        table_frame = ttk.Frame(self.students_tab, style="Card.TFrame")
        table_frame.pack(fill="both", expand=True)
        columns = ("id", "full_name", "group", "record_book", "email", "average")
        self.students_tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", height=16
        )
        self.students_tree.tag_configure("oddrow", background="#f5f8fb")
        headings = {
            "id": ("ID", 55, "center"),
            "full_name": ("ФИО студента", 330, "w"),
            "group": ("Группа", 110, "center"),
            "record_book": ("Зачётная книжка", 140, "center"),
            "email": ("Электронная почта", 245, "w"),
            "average": ("Средний балл", 120, "center"),
        }
        for column, (title, width, anchor) in headings.items():
            self.students_tree.heading(column, text=title)
            self.students_tree.column(column, width=width, anchor=anchor, stretch=False)
        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.students_tree.yview
        )
        self.students_tree.configure(yscrollcommand=scrollbar.set)
        self.students_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.students_tree.bind("<Double-1>", lambda _event: self.edit_student())

        actions = ttk.Frame(self.students_tab)
        actions.pack(fill="x", pady=(10, 0))
        ttk.Button(actions, text="Изменить", command=self.edit_student).pack(
            side="left"
        )
        ttk.Button(
            actions,
            text="Удалить",
            style="Danger.TButton",
            command=self.delete_student,
        ).pack(side="left", padx=8)
        self.students_summary = ttk.Label(actions, text="")
        self.students_summary.pack(side="right")

    def _reset_student_filters(self) -> None:
        self.student_search.set("")
        self.student_group_filter.set("Все группы")
        self.refresh_students()

    def refresh_students(self) -> None:
        group = self.student_group_filter.get()
        if group == "Все группы":
            group = ""
        rows = self.service.students(
            search=self.student_search.get(),
            group_name=group,
        )
        self.students_tree.delete(*self.students_tree.get_children())
        for index, row in enumerate(rows):
            average = (
                f"{float(row['average']):.2f}"
                if row["average"] is not None
                else "—"
            )
            self.students_tree.insert(
                "",
                "end",
                iid=str(row["id"]),
                values=(
                    row["id"],
                    row["full_name"],
                    row["group_name"],
                    row["record_book"],
                    row["email"],
                    average,
                ),
                tags=("oddrow",) if index % 2 else (),
            )
        groups = ["Все группы"] + [item["name"] for item in self.service.groups()]
        self.student_group_box.configure(values=groups)
        if self.student_group_filter.get() not in groups:
            self.student_group_filter.set("Все группы")
        self.students_summary.configure(
            text=f"Найдено студентов: {len(rows)}"
        )
        self._refresh_student_choices()

    def add_student(self) -> None:
        StudentDialog(self, self.service, on_saved=self.refresh_all)

    def edit_student(self) -> None:
        student_id = self._selected_student_id()
        if student_id is None:
            return
        student = self.service.student(student_id)
        StudentDialog(
            self,
            self.service,
            student=student,
            on_saved=self.refresh_all,
        )

    def delete_student(self) -> None:
        student_id = self._selected_student_id()
        if student_id is None:
            return
        student = self.service.student(student_id)
        if not messagebox.askyesno(
            "Удаление студента",
            f"Удалить студента «{student['full_name']}»?\n"
            "Все его оценки также будут удалены.",
            parent=self,
        ):
            return
        try:
            self.service.remove_student(student_id)
        except (DatabaseError, NotFoundError) as error:
            messagebox.showerror("Ошибка", str(error), parent=self)
            return
        self.refresh_all()
        self._set_status("Студент удалён.")

    def _selected_student_id(self) -> int | None:
        selected = self.students_tree.selection()
        if not selected:
            messagebox.showinfo(
                "Выбор записи",
                "Сначала выберите студента в таблице.",
                parent=self,
            )
            return None
        return int(selected[0])

    # ------------------------------------------------------------------
    # Дисциплины
    # ------------------------------------------------------------------
    def _build_disciplines_tab(self) -> None:
        ttk.Label(
            self.disciplines_tab, text="Дисциплины", style="Section.TLabel"
        ).pack(anchor="w", pady=(0, 8))
        toolbar = ttk.Frame(self.disciplines_tab)
        toolbar.pack(fill="x", pady=(0, 10))
        ttk.Label(toolbar, text="Поиск:").pack(side="left")
        self.discipline_search = tk.StringVar()
        entry = ttk.Entry(toolbar, textvariable=self.discipline_search, width=34)
        entry.pack(side="left", padx=(6, 10))
        entry.bind("<Return>", lambda _event: self.refresh_disciplines())
        ttk.Button(
            toolbar, text="Найти", command=self.refresh_disciplines
        ).pack(side="left")
        ttk.Button(
            toolbar,
            text="Сбросить",
            command=lambda: (
                self.discipline_search.set(""),
                self.refresh_disciplines(),
            ),
        ).pack(side="left", padx=(6, 0))
        ttk.Button(
            toolbar,
            text="+ Добавить дисциплину",
            style="Accent.TButton",
            command=self.add_discipline,
        ).pack(side="right")

        table_frame = ttk.Frame(self.disciplines_tab, style="Card.TFrame")
        table_frame.pack(fill="both", expand=True)
        columns = ("id", "name", "teacher", "credits", "average", "count")
        self.disciplines_tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", height=16
        )
        self.disciplines_tree.tag_configure("oddrow", background="#f5f8fb")
        headings = {
            "id": ("ID", 55, "center"),
            "name": ("Дисциплина", 360, "w"),
            "teacher": ("Преподаватель", 280, "w"),
            "credits": ("Зачётные единицы", 140, "center"),
            "average": ("Средний балл", 120, "center"),
            "count": ("Оценок", 90, "center"),
        }
        for column, (title, width, anchor) in headings.items():
            self.disciplines_tree.heading(column, text=title)
            self.disciplines_tree.column(column, width=width, anchor=anchor, stretch=False)
        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.disciplines_tree.yview
        )
        self.disciplines_tree.configure(yscrollcommand=scrollbar.set)
        self.disciplines_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.disciplines_tree.bind(
            "<Double-1>", lambda _event: self.edit_discipline()
        )

        actions = ttk.Frame(self.disciplines_tab)
        actions.pack(fill="x", pady=(10, 0))
        ttk.Button(actions, text="Изменить", command=self.edit_discipline).pack(
            side="left"
        )
        ttk.Button(
            actions,
            text="Удалить",
            style="Danger.TButton",
            command=self.delete_discipline,
        ).pack(side="left", padx=8)
        self.disciplines_summary = ttk.Label(actions, text="")
        self.disciplines_summary.pack(side="right")

    def refresh_disciplines(self) -> None:
        rows = self.service.disciplines(search=self.discipline_search.get())
        self.disciplines_tree.delete(*self.disciplines_tree.get_children())
        for index, row in enumerate(rows):
            average = (
                f"{float(row['average']):.2f}"
                if row["average"] is not None
                else "—"
            )
            self.disciplines_tree.insert(
                "",
                "end",
                iid=str(row["id"]),
                values=(
                    row["id"],
                    row["name"],
                    row["teacher"],
                    row["credits"],
                    average,
                    row["grades_count"],
                ),
                tags=("oddrow",) if index % 2 else (),
            )
        self.disciplines_summary.configure(
            text=f"Найдено дисциплин: {len(rows)}"
        )
        self._refresh_discipline_choices()

    def add_discipline(self) -> None:
        DisciplineDialog(self, self.service, on_saved=self.refresh_all)

    def edit_discipline(self) -> None:
        discipline_id = self._selected_discipline_id()
        if discipline_id is None:
            return
        discipline = self.service.db.get_discipline(discipline_id)
        DisciplineDialog(
            self,
            self.service,
            discipline=discipline,
            on_saved=self.refresh_all,
        )

    def delete_discipline(self) -> None:
        discipline_id = self._selected_discipline_id()
        if discipline_id is None:
            return
        discipline = self.service.db.get_discipline(discipline_id)
        if not messagebox.askyesno(
            "Удаление дисциплины",
            f"Удалить дисциплину «{discipline['name']}»?\n"
            "Все оценки по ней также будут удалены.",
            parent=self,
        ):
            return
        try:
            self.service.remove_discipline(discipline_id)
        except (DatabaseError, NotFoundError) as error:
            messagebox.showerror("Ошибка", str(error), parent=self)
            return
        self.refresh_all()
        self._set_status("Дисциплина удалена.")

    def _selected_discipline_id(self) -> int | None:
        selected = self.disciplines_tree.selection()
        if not selected:
            messagebox.showinfo(
                "Выбор записи",
                "Сначала выберите дисциплину в таблице.",
                parent=self,
            )
            return None
        return int(selected[0])

    # ------------------------------------------------------------------
    # Оценки
    # ------------------------------------------------------------------
    def _build_grades_tab(self) -> None:
        ttk.Label(self.grades_tab, text="Оценки", style="Section.TLabel").pack(
            anchor="w", pady=(0, 8)
        )
        filters = ttk.Frame(self.grades_tab)
        filters.pack(fill="x", pady=(0, 6))
        ttk.Label(filters, text="Студент:").pack(side="left")
        self.grade_student_filter = tk.StringVar(value="Все студенты")
        self.grade_student_box = ttk.Combobox(
            filters,
            textvariable=self.grade_student_filter,
            state="readonly",
            width=32,
        )
        self.grade_student_box.pack(side="left", padx=(6, 12))
        self.grade_student_box.bind(
            "<<ComboboxSelected>>", lambda _event: self.refresh_grades()
        )
        ttk.Label(filters, text="Дисциплина:").pack(side="left")
        self.grade_discipline_filter = tk.StringVar(value="Все дисциплины")
        self.grade_discipline_box = ttk.Combobox(
            filters,
            textvariable=self.grade_discipline_filter,
            state="readonly",
            width=30,
        )
        self.grade_discipline_box.pack(side="left", padx=(6, 12))
        self.grade_discipline_box.bind(
            "<<ComboboxSelected>>", lambda _event: self.refresh_grades()
        )
        ttk.Label(filters, text="Поиск:").pack(side="left")
        self.grade_search = tk.StringVar()
        entry = ttk.Entry(filters, textvariable=self.grade_search, width=20)
        entry.pack(side="left", padx=(6, 6))
        entry.bind("<Return>", lambda _event: self.refresh_grades())
        ttk.Button(filters, text="Найти", command=self.refresh_grades).pack(
            side="left"
        )
        ttk.Button(
            filters,
            text="+ Добавить оценку",
            style="Accent.TButton",
            command=self.add_grade,
        ).pack(side="right")

        self.grades_average_label = ttk.Label(
            self.grades_tab,
            text="",
            style="Section.TLabel",
        )
        self.grades_average_label.pack(anchor="w", pady=(0, 8))

        table_frame = ttk.Frame(self.grades_tab, style="Card.TFrame")
        table_frame.pack(fill="both", expand=True)
        columns = ("id", "date", "student", "discipline", "value", "comment")
        self.grades_tree = ttk.Treeview(
            table_frame, columns=columns, show="headings", height=14
        )
        self.grades_tree.tag_configure("oddrow", background="#f5f8fb")
        headings = {
            "id": ("ID", 50, "center"),
            "date": ("Дата", 100, "center"),
            "student": ("Студент", 260, "w"),
            "discipline": ("Дисциплина", 250, "w"),
            "value": ("Оценка", 80, "center"),
            "comment": ("Комментарий", 340, "w"),
        }
        for column, (title, width, anchor) in headings.items():
            self.grades_tree.heading(column, text=title)
            self.grades_tree.column(column, width=width, anchor=anchor, stretch=False)
        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.grades_tree.yview
        )
        self.grades_tree.configure(yscrollcommand=scrollbar.set)
        self.grades_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.grades_tree.bind("<Double-1>", lambda _event: self.edit_grade())

        actions = ttk.Frame(self.grades_tab)
        actions.pack(fill="x", pady=(10, 0))
        ttk.Button(actions, text="Изменить", command=self.edit_grade).pack(
            side="left"
        )
        ttk.Button(
            actions,
            text="Удалить",
            style="Danger.TButton",
            command=self.delete_grade,
        ).pack(side="left", padx=8)
        ttk.Button(
            actions,
            text="Экспорт в CSV",
            command=self.export_grades,
        ).pack(side="left")
        self.grades_summary = ttk.Label(actions, text="")
        self.grades_summary.pack(side="right")

    def refresh_grades(self) -> None:
        student_id = self._student_choices.get(self.grade_student_filter.get())
        discipline_id = self._discipline_choices.get(
            self.grade_discipline_filter.get()
        )
        rows = self.service.grades(
            student_id=student_id,
            discipline_id=discipline_id,
            search=self.grade_search.get(),
        )
        self.grades_tree.delete(*self.grades_tree.get_children())
        for index, row in enumerate(rows):
            self.grades_tree.insert(
                "",
                "end",
                iid=str(row["id"]),
                values=(
                    row["id"],
                    row["date"],
                    row["student_name"],
                    row["discipline_name"],
                    row["value"],
                    row["comment"],
                ),
                tags=("oddrow",) if index % 2 else (),
            )
        self.grades_summary.configure(text=f"Найдено оценок: {len(rows)}")
        if student_id:
            average = self.service.student_average(student_id)
            self.grades_average_label.configure(
                text=(
                    "Средний балл выбранного студента: "
                    + (f"{average:.2f}" if average is not None else "нет оценок")
                )
            )
        elif discipline_id:
            average = self.service.db.discipline_average(discipline_id)
            self.grades_average_label.configure(
                text=(
                    "Средний балл по выбранной дисциплине: "
                    + (f"{average:.2f}" if average is not None else "нет оценок")
                )
            )
        else:
            summary = self.service.summary()
            self.grades_average_label.configure(
                text=f"Средний балл по всем оценкам: {summary['average']:.2f}"
            )

    def add_grade(self) -> None:
        GradeDialog(self, self.service, on_saved=self.refresh_all)

    def edit_grade(self) -> None:
        grade_id = self._selected_grade_id()
        if grade_id is None:
            return
        grade = self.service.db.get_grade(grade_id)
        GradeDialog(
            self,
            self.service,
            grade=grade,
            on_saved=self.refresh_all,
        )

    def delete_grade(self) -> None:
        grade_id = self._selected_grade_id()
        if grade_id is None:
            return
        if not messagebox.askyesno(
            "Удаление оценки",
            "Удалить выбранную оценку?",
            parent=self,
        ):
            return
        try:
            self.service.remove_grade(grade_id)
        except (DatabaseError, NotFoundError) as error:
            messagebox.showerror("Ошибка", str(error), parent=self)
            return
        self.refresh_all()
        self._set_status("Оценка удалена.")

    def _selected_grade_id(self) -> int | None:
        selected = self.grades_tree.selection()
        if not selected:
            messagebox.showinfo(
                "Выбор записи",
                "Сначала выберите оценку в таблице.",
                parent=self,
            )
            return None
        return int(selected[0])

    def export_grades(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self,
            title="Экспорт оценок",
            defaultextension=".csv",
            filetypes=[("CSV-файл", "*.csv")],
            initialfile="grades.csv",
        )
        if not path:
            return
        try:
            target = self.service.export_grades_csv(path)
        except OSError as error:
            messagebox.showerror("Ошибка экспорта", str(error), parent=self)
            return
        self._set_status(f"Данные экспортированы: {target}")

    # ------------------------------------------------------------------
    # Отчёты
    # ------------------------------------------------------------------
    def _build_reports_tab(self) -> None:
        ttk.Label(self.reports_tab, text="Аналитические отчёты", style="Section.TLabel").pack(
            anchor="w", pady=(0, 8)
        )
        body = ttk.Frame(self.reports_tab)
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body, width=250)
        left.pack(side="left", fill="y", padx=(0, 14))
        left.pack_propagate(False)

        ttk.Label(left, text="Студент:").pack(anchor="w")
        self.report_student = tk.StringVar(value="Все студенты")
        self.report_student_box = ttk.Combobox(
            left,
            textvariable=self.report_student,
            state="readonly",
            width=32,
        )
        self.report_student_box.pack(fill="x", pady=(4, 12))
        ttk.Button(
            left,
            text="Ведомость студента",
            style="Accent.TButton",
            command=self.show_transcript,
        ).pack(fill="x", pady=3)
        ttk.Button(left, text="Рейтинг студентов", command=self.show_ranking).pack(
            fill="x", pady=3
        )
        ttk.Button(left, text="Должники", command=self.show_debtors).pack(
            fill="x", pady=3
        )
        ttk.Button(
            left, text="Средний балл по дисциплинам", command=self.show_disciplines
        ).pack(fill="x", pady=3)
        ttk.Button(left, text="Экспорт оценок в CSV", command=self.export_grades).pack(
            fill="x", pady=(18, 3)
        )
        ttk.Label(
            left,
            text="Отчёты формируются по данным,\nсохранённым в базе MySQL.",
            foreground=COLORS["muted"],
            justify="left",
        ).pack(anchor="w", pady=(18, 0))

        right = ttk.Frame(body, style="Card.TFrame")
        right.pack(side="left", fill="both", expand=True)
        self.report_text = tk.Text(
            right,
            wrap="none",
            font=("Consolas", 10),
            background="#fbfdff",
            foreground=COLORS["text"],
            relief="flat",
            padx=18,
            pady=16,
        )
        y_scroll = ttk.Scrollbar(right, orient="vertical", command=self.report_text.yview)
        x_scroll = ttk.Scrollbar(right, orient="horizontal", command=self.report_text.xview)
        self.report_text.configure(
            yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set
        )
        self.report_text.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        right.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)
        self.show_overview()

    def show_overview(self) -> None:
        summary = self.service.summary()
        distribution = self.service.distribution()
        lines = [
            "СВОДКА ПО СИСТЕМЕ",
            "=" * 70,
            f"Студентов:              {summary['students']}",
            f"Дисциплин:              {summary['disciplines']}",
            f"Выставленных оценок:    {summary['grades']}",
            f"Средний балл:           {summary['average']:.2f}",
            "",
            "Распределение оценок:",
        ]
        if distribution:
            for value in (5, 4, 3, 2):
                amount = distribution.get(value, 0)
                lines.append(f"  {value} — {amount:>3} оценок")
        else:
            lines.append("  Оценки ещё не выставлены.")
        lines.extend(
            [
                "",
                "Выберите отчёт в левой панели.",
                "Для ведомости сначала выберите студента.",
            ]
        )
        self._set_report_text("\n".join(lines))

    def show_transcript(self) -> None:
        student_id = self._student_choices.get(self.report_student.get())
        if student_id is None:
            messagebox.showinfo(
                "Ведомость студента",
                "Выберите студента в списке.",
                parent=self,
            )
            return
        self._set_report_text(self.service.transcript_text(student_id))

    def show_ranking(self) -> None:
        self._set_report_text(self.service.ranking_text())

    def show_debtors(self) -> None:
        self._set_report_text(self.service.debtors_text())

    def show_disciplines(self) -> None:
        self._set_report_text(self.service.disciplines_text())

    def _set_report_text(self, text: str) -> None:
        self.report_text.configure(state="normal")
        self.report_text.delete("1.0", "end")
        self.report_text.insert("1.0", text)
        self.report_text.configure(state="disabled")

    # ------------------------------------------------------------------
    # Общие обновления
    # ------------------------------------------------------------------
    def _refresh_student_choices(self) -> None:
        self._student_choices = {
            f"{row['full_name']} ({row['group_name']})": int(row["id"])
            for row in self.service.students()
        }
        labels = ["Все студенты"] + list(self._student_choices)
        self.grade_student_box.configure(values=labels)
        self.report_student_box.configure(values=list(self._student_choices))
        if self.grade_student_filter.get() not in labels:
            self.grade_student_filter.set("Все студенты")
        if self.report_student.get() not in self._student_choices:
            self.report_student.set(
                next(iter(self._student_choices), "Все студенты")
            )

    def _refresh_discipline_choices(self) -> None:
        self._discipline_choices = {
            f"{row['name']} — {row['teacher']}": int(row["id"])
            for row in self.service.disciplines()
        }
        labels = ["Все дисциплины"] + list(self._discipline_choices)
        self.grade_discipline_box.configure(values=labels)
        if self.grade_discipline_filter.get() not in labels:
            self.grade_discipline_filter.set("Все дисциплины")

    def refresh_all(self) -> None:
        self.refresh_students()
        self.refresh_disciplines()
        self._refresh_student_choices()
        self._refresh_discipline_choices()
        self.refresh_grades()
        self._refresh_header()
        if str(self.report_text.cget("state")) == "disabled":
            self.show_overview()
        self._set_status("Данные обновлены.")

    def _refresh_header(self) -> None:
        summary = self.service.summary()
        self.stat_labels["students"].configure(text=str(summary["students"]))
        self.stat_labels["disciplines"].configure(text=str(summary["disciplines"]))
        self.stat_labels["grades"].configure(text=str(summary["grades"]))
        self.stat_labels["average"].configure(text=f"{summary['average']:.2f}")

    def _set_status(self, message: str) -> None:
        self.status_label.configure(text=message)


class BaseDialog(tk.Toplevel):
    """Базовое модальное окно с формой."""

    def __init__(self, parent: Application, title: str) -> None:
        super().__init__(parent)
        self.parent = parent
        self.title(title)
        self.configure(background=COLORS["background"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.destroy)
        tk.Frame(self, background=COLORS["accent"], height=4).pack(fill="x")

    def _finish(self) -> None:
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = self.parent.winfo_rootx() + (self.parent.winfo_width() - width) // 2
        y = self.parent.winfo_rooty() + (self.parent.winfo_height() - height) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

    def _show_error(self, error: Exception) -> None:
        messagebox.showerror("Проверка данных", str(error), parent=self)


class StudentDialog(BaseDialog):
    def __init__(
        self,
        parent: Application,
        service: UniversityService,
        student: dict | None = None,
        on_saved=None,
    ) -> None:
        super().__init__(
            parent,
            "Редактирование студента" if student else "Новый студент",
        )
        self.service = service
        self.student = student
        self.on_saved = on_saved
        self.full_name = tk.StringVar(value=student["full_name"] if student else "")
        self.group_name = tk.StringVar(value=student["group_name"] if student else "")
        self.record_book = tk.StringVar(value=student["record_book"] if student else "")
        self.email = tk.StringVar(value=student["email"] if student else "")

        frame = ttk.Frame(self, padding=22)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="ФИО студента:*").grid(
            row=0, column=0, sticky="w", pady=(0, 4)
        )
        ttk.Entry(frame, textvariable=self.full_name, width=46).grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(0, 12)
        )
        ttk.Label(frame, text="Учебная группа:*").grid(
            row=2, column=0, sticky="w", pady=(0, 4)
        )
        ttk.Label(frame, text="Зачётная книжка:*").grid(
            row=2, column=1, sticky="w", pady=(0, 4), padx=(14, 0)
        )
        group_box = ttk.Combobox(
            frame,
            textvariable=self.group_name,
            values=[item["name"] for item in service.groups()],
            width=26,
        )
        group_box.grid(row=3, column=0, sticky="ew", pady=(0, 12))
        ttk.Entry(frame, textvariable=self.record_book, width=26).grid(
            row=3, column=1, sticky="ew", pady=(0, 12), padx=(14, 0)
        )
        ttk.Label(frame, text="Электронная почта:").grid(
            row=4, column=0, sticky="w", pady=(0, 4)
        )
        ttk.Entry(frame, textvariable=self.email, width=46).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(0, 18)
        )
        ttk.Label(
            frame,
            text="* обязательные поля",
            foreground=COLORS["muted"],
        ).grid(row=6, column=0, sticky="w")
        buttons = ttk.Frame(frame)
        buttons.grid(row=6, column=1, sticky="e")
        ttk.Button(buttons, text="Отмена", command=self.destroy).pack(side="left")
        ttk.Button(
            buttons,
            text="Сохранить",
            style="Accent.TButton",
            command=self.save,
        ).pack(side="left", padx=(8, 0))
        self._finish()

    def save(self) -> None:
        try:
            if self.student:
                self.service.edit_student(
                    int(self.student["id"]),
                    self.full_name.get(),
                    self.group_name.get(),
                    self.record_book.get(),
                    self.email.get(),
                )
            else:
                self.service.register_student(
                    self.full_name.get(),
                    self.group_name.get(),
                    self.record_book.get(),
                    self.email.get(),
                )
        except (ValidationError, DatabaseError, NotFoundError) as error:
            self._show_error(error)
            return
        if self.on_saved:
            self.on_saved()
        self.parent._set_status("Данные студента сохранены.")
        self.destroy()


class DisciplineDialog(BaseDialog):
    def __init__(
        self,
        parent: Application,
        service: UniversityService,
        discipline: dict | None = None,
        on_saved=None,
    ) -> None:
        super().__init__(
            parent,
            "Редактирование дисциплины" if discipline else "Новая дисциплина",
        )
        self.service = service
        self.discipline = discipline
        self.on_saved = on_saved
        self.name = tk.StringVar(value=discipline["name"] if discipline else "")
        self.teacher = tk.StringVar(value=discipline["teacher"] if discipline else "")
        self.credits = tk.StringVar(
            value=str(discipline["credits"]) if discipline else "3"
        )

        frame = ttk.Frame(self, padding=22)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Название дисциплины:*").grid(
            row=0, column=0, sticky="w", pady=(0, 4)
        )
        ttk.Entry(frame, textvariable=self.name, width=46).grid(
            row=1, column=0, columnspan=2, sticky="ew", pady=(0, 12)
        )
        ttk.Label(frame, text="Преподаватель:*").grid(
            row=2, column=0, sticky="w", pady=(0, 4)
        )
        ttk.Label(frame, text="Зачётные единицы:*").grid(
            row=2, column=1, sticky="w", pady=(0, 4), padx=(14, 0)
        )
        ttk.Entry(frame, textvariable=self.teacher, width=30).grid(
            row=3, column=0, sticky="ew", pady=(0, 12)
        )
        ttk.Spinbox(
            frame,
            from_=1,
            to=10,
            textvariable=self.credits,
            width=10,
        ).grid(row=3, column=1, sticky="w", pady=(0, 12), padx=(14, 0))
        ttk.Label(
            frame,
            text="* обязательные поля",
            foreground=COLORS["muted"],
        ).grid(row=4, column=0, sticky="w")
        buttons = ttk.Frame(frame)
        buttons.grid(row=4, column=1, sticky="e")
        ttk.Button(buttons, text="Отмена", command=self.destroy).pack(side="left")
        ttk.Button(
            buttons,
            text="Сохранить",
            style="Accent.TButton",
            command=self.save,
        ).pack(side="left", padx=(8, 0))
        self._finish()

    def save(self) -> None:
        try:
            credits = int(self.credits.get())
            if self.discipline:
                self.service.edit_discipline(
                    int(self.discipline["id"]),
                    self.name.get(),
                    self.teacher.get(),
                    credits,
                )
            else:
                self.service.add_discipline(
                    self.name.get(),
                    self.teacher.get(),
                    credits,
                )
        except (ValidationError, DatabaseError, NotFoundError, ValueError) as error:
            self._show_error(error)
            return
        if self.on_saved:
            self.on_saved()
        self.parent._set_status("Данные дисциплины сохранены.")
        self.destroy()


class GradeDialog(BaseDialog):
    def __init__(
        self,
        parent: Application,
        service: UniversityService,
        grade: dict | None = None,
        on_saved=None,
    ) -> None:
        super().__init__(
            parent,
            "Редактирование оценки" if grade else "Новая оценка",
        )
        self.service = service
        self.grade = grade
        self.on_saved = on_saved
        self.students = {
            f"{row['full_name']} ({row['group_name']})": int(row["id"])
            for row in service.students()
        }
        self.disciplines = {
            f"{row['name']} — {row['teacher']}": int(row["id"])
            for row in service.disciplines()
        }
        self.student = tk.StringVar()
        self.discipline = tk.StringVar()
        self.value = tk.StringVar(value="5")
        self.grade_date = tk.StringVar(value=str(grade["date"]) if grade else str(date.today()))
        self.comment = tk.StringVar(value=grade["comment"] if grade else "")

        if grade:
            for label, identifier in self.students.items():
                if identifier == int(grade["student_id"]):
                    self.student.set(label)
                    break
            for label, identifier in self.disciplines.items():
                if identifier == int(grade["discipline_id"]):
                    self.discipline.set(label)
                    break
        else:
            self.student.set(next(iter(self.students), ""))
            self.discipline.set(next(iter(self.disciplines), ""))
        if grade:
            self.value.set(str(grade["value"]))

        frame = ttk.Frame(self, padding=22)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Студент:*").grid(
            row=0, column=0, sticky="w", pady=(0, 4)
        )
        ttk.Label(frame, text="Дисциплина:*").grid(
            row=0, column=1, sticky="w", pady=(0, 4), padx=(14, 0)
        )
        ttk.Combobox(
            frame,
            textvariable=self.student,
            values=list(self.students),
            state="readonly",
            width=30,
        ).grid(row=1, column=0, sticky="ew", pady=(0, 12))
        ttk.Combobox(
            frame,
            textvariable=self.discipline,
            values=list(self.disciplines),
            state="readonly",
            width=30,
        ).grid(row=1, column=1, sticky="ew", pady=(0, 12), padx=(14, 0))
        ttk.Label(frame, text="Оценка:*").grid(
            row=2, column=0, sticky="w", pady=(0, 4)
        )
        ttk.Label(frame, text="Дата (ГГГГ-ММ-ДД):*").grid(
            row=2, column=1, sticky="w", pady=(0, 4), padx=(14, 0)
        )
        ttk.Combobox(
            frame,
            textvariable=self.value,
            values=["5", "4", "3", "2"],
            state="readonly",
            width=10,
        ).grid(row=3, column=0, sticky="w", pady=(0, 12))
        ttk.Entry(frame, textvariable=self.grade_date, width=20).grid(
            row=3, column=1, sticky="w", pady=(0, 12), padx=(14, 0)
        )
        ttk.Label(frame, text="Комментарий:").grid(
            row=4, column=0, columnspan=2, sticky="w", pady=(0, 4)
        )
        ttk.Entry(frame, textvariable=self.comment, width=66).grid(
            row=5, column=0, columnspan=2, sticky="ew", pady=(0, 18)
        )
        ttk.Label(
            frame,
            text="* обязательные поля",
            foreground=COLORS["muted"],
        ).grid(row=6, column=0, sticky="w")
        buttons = ttk.Frame(frame)
        buttons.grid(row=6, column=1, sticky="e")
        ttk.Button(buttons, text="Отмена", command=self.destroy).pack(side="left")
        ttk.Button(
            buttons,
            text="Сохранить",
            style="Accent.TButton",
            command=self.save,
        ).pack(side="left", padx=(8, 0))
        self._finish()

    def save(self) -> None:
        student_id = self.students.get(self.student.get())
        discipline_id = self.disciplines.get(self.discipline.get())
        if student_id is None or discipline_id is None:
            self._show_error(ValidationError("Выберите студента и дисциплину."))
            return
        try:
            value = int(self.value.get())
            if self.grade:
                self.service.edit_grade(
                    int(self.grade["id"]),
                    student_id,
                    discipline_id,
                    value,
                    self.grade_date.get(),
                    self.comment.get(),
                )
            else:
                self.service.record_grade(
                    student_id,
                    discipline_id,
                    value,
                    self.grade_date.get(),
                    self.comment.get(),
                )
        except (ValidationError, DatabaseError, NotFoundError, ValueError) as error:
            self._show_error(error)
            return
        if self.on_saved:
            self.on_saved()
        self.parent._set_status("Оценка сохранена.")
        self.destroy()


def run(database_name: str | None = None) -> None:
    """Запускает приложение."""
    from .database import DatabaseManager

    try:
        database = DatabaseManager(database_name)
    except DatabaseError as error:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Ошибка подключения к MySQL", str(error))
        root.destroy()
        return
    service = UniversityService(database)
    application = Application(service)
    try:
        application.mainloop()
    finally:
        database.close()
