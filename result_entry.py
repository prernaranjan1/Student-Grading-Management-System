from tkinter import *
from tkinter import ttk, messagebox

from db import run_query, DBError
import validators as val


class ResultEntry:
    def __init__(self, root):
        self.root = root
        self.root.title("Result Entry")
        self.root.geometry("700x520+320+120")
        self.root.config(bg="white")

        # ===================== TITLE =====================

        title = Label(
            self.root,
            text="Enter Student Result",
            font=("goudy old style", 18, "bold"),
            bg="#033054",
            fg="white"
        )
        title.pack(side=TOP, fill=X)

        # ===================== VARIABLES =====================

        self.var_roll = StringVar()
        self.var_subject = StringVar()
        self.var_marks = StringVar()

        self.selected_id = None

        # ===================== INPUT FIELDS =====================

        Label(
            self.root,
            text="Roll No:",
            font=("times new roman", 14),
            bg="white"
        ).place(x=50, y=80)

        Entry(
            self.root,
            textvariable=self.var_roll,
            font=("times new roman", 14),
            bg="lightgray"
        ).place(x=180, y=80, width=200)

        Label(
            self.root,
            text="Subject:",
            font=("times new roman", 14),
            bg="white"
        ).place(x=50, y=130)

        Entry(
            self.root,
            textvariable=self.var_subject,
            font=("times new roman", 14),
            bg="lightgray"
        ).place(x=180, y=130, width=200)

        Label(
            self.root,
            text="Marks (0-100):",
            font=("times new roman", 14),
            bg="white"
        ).place(x=50, y=180)

        Entry(
            self.root,
            textvariable=self.var_marks,
            font=("times new roman", 14),
            bg="lightgray"
        ).place(x=180, y=180, width=200)

        # ===================== BUTTONS =====================

        Button(
            self.root,
            text="Save Result",
            font=("goudy old style", 14, "bold"),
            bg="#0b5377",
            fg="white",
            command=self.save_result
        ).place(x=180, y=230, width=150, height=40)

        Button(
            self.root,
            text="Delete Selected",
            font=("goudy old style", 12, "bold"),
            bg="#dc3545",
            fg="white",
            command=self.delete_result
        ).place(x=400, y=230, width=150, height=40)

        # ===================== RESULT TABLE =====================

        frame = Frame(self.root, bg="white")
        frame.place(x=20, y=300, width=650, height=190)

        scroll_x = Scrollbar(frame, orient=HORIZONTAL)
        scroll_y = Scrollbar(frame, orient=VERTICAL)

        self.result_table = ttk.Treeview(
            frame,
            columns=("roll", "subject", "marks"),
            xscrollcommand=scroll_x.set,
            yscrollcommand=scroll_y.set
        )

        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)

        scroll_x.config(command=self.result_table.xview)
        scroll_y.config(command=self.result_table.yview)

        self.result_table.heading("roll", text="Roll No")
        self.result_table.heading("subject", text="Subject")
        self.result_table.heading("marks", text="Marks")

        self.result_table["show"] = "headings"

        self.result_table.column("roll", width=100)
        self.result_table.column("subject", width=200)
        self.result_table.column("marks", width=100)

        self.result_table.pack(fill=BOTH, expand=1)

        self.result_table.bind(
            "<ButtonRelease-1>",
            self.get_selected_data
        )

        # ===================== BACK BUTTON =====================

        Button(
            self.root,
            text="Back to Dashboard",
            font=("Arial", 12, "bold"),
            bg="#007bff",
            fg="white",
            command=self.back_to_dashboard
        ).place(x=10, y=10)

        # Load existing results
        self.load_results()

    # ===================== SAVE RESULT =====================

    def save_result(self):

        roll = self.var_roll.get().strip()
        subject = self.var_subject.get().strip()
        marks_str = self.var_marks.get().strip()

        # Validate roll number
        ok, msg = val.is_valid_roll(roll)

        if not ok:
            messagebox.showerror(
                "Error",
                msg,
                parent=self.root
            )
            return

        # Validate subject
        ok, msg = val.not_empty(
            subject,
            "Subject"
        )

        if not ok:
            messagebox.showerror(
                "Error",
                msg,
                parent=self.root
            )
            return

        # Validate marks
        ok, msg, marks = val.is_valid_marks(
            marks_str
        )

        if not ok:
            messagebox.showerror(
                "Invalid Input",
                msg,
                parent=self.root
            )
            return

        # ===================== CHECK STUDENT =====================

        try:
            student = run_query(
                """
                SELECT roll_no
                FROM students
                WHERE roll_no = ?
                """,
                (roll,),
                fetch=True
            )

        except DBError as e:
            messagebox.showerror(
                "Database Error",
                str(e),
                parent=self.root
            )
            return

        if not student:
            messagebox.showerror(
                "Error",
                "Student with this Roll Number does not exist.",
                parent=self.root
            )
            return

        # ===================== SAVE RESULT =====================

        try:
            run_query(
                """
                INSERT INTO results
                (roll_no, subject, marks)
                VALUES (?, ?, ?)

                ON CONFLICT(roll_no, subject)
                DO UPDATE SET
                    marks = excluded.marks
                """,
                (roll, subject, marks)
            )

        except DBError as e:
            messagebox.showerror(
                "Database Error",
                str(e),
                parent=self.root
            )
            return

        messagebox.showinfo(
            "Success",
            "Result Saved Successfully!",
            parent=self.root
        )

        self.load_results()

        self.var_subject.set("")
        self.var_marks.set("")

        self.selected_id = None

    # ===================== LOAD RESULTS =====================

    def load_results(self):

        try:
            rows = run_query(
                """
                SELECT id, roll_no, subject, marks
                FROM results
                ORDER BY roll_no, subject
                """,
                fetch=True
            )

        except DBError as e:
            messagebox.showerror(
                "Database Error",
                str(e),
                parent=self.root
            )
            return

        # Clear table
        self.result_table.delete(
            *self.result_table.get_children()
        )

        # Insert database records
        for row in rows:

            self.result_table.insert(
                "",
                END,
                iid=str(row["id"]),
                values=(
                    row["roll_no"],
                    row["subject"],
                    row["marks"]
                )
            )

    # ===================== SELECT RESULT =====================

    def get_selected_data(self, event):

        selected = self.result_table.focus()

        if not selected:
            return

        values = self.result_table.item(
            selected
        )["values"]

        if not values:
            return

        self.selected_id = selected

        self.var_roll.set(values[0])
        self.var_subject.set(values[1])
        self.var_marks.set(values[2])

    # ===================== DELETE RESULT =====================

    def delete_result(self):

        if not self.selected_id:

            messagebox.showerror(
                "Error",
                "Select a result row first.",
                parent=self.root
            )

            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Do you really want to delete this result?",
            parent=self.root
        )

        if not confirm:
            return

        try:

            run_query(
                """
                DELETE FROM results
                WHERE id = ?
                """,
                (self.selected_id,)
            )

        except DBError as e:

            messagebox.showerror(
                "Database Error",
                str(e),
                parent=self.root
            )

            return

        messagebox.showinfo(
            "Deleted",
            "Result deleted successfully.",
            parent=self.root
        )

        self.selected_id = None

        self.var_roll.set("")
        self.var_subject.set("")
        self.var_marks.set("")

        self.load_results()

    # ===================== BACK TO DASHBOARD =====================

    def back_to_dashboard(self):
        self.root.destroy()


# ===================== RUN DIRECTLY =====================

if __name__ == "__main__":

    root = Tk()

    obj = ResultEntry(root)

    root.mainloop()