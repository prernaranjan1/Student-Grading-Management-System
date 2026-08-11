from tkinter import *
from tkinter import ttk, messagebox
import importlib
try:
    spec = importlib.util.find_spec("tkcalendar")
    if spec is not None:
        tkcalendar = importlib.import_module("tkcalendar")
        DateEntry = tkcalendar.DateEntry
    else:
        raise ImportError
except Exception:
    # Fallback DateEntry when tkcalendar isn't installed: simple Entry wrapper
    class DateEntry(ttk.Entry):
        def __init__(self, master=None, **kwargs):
            self._var = StringVar()
            # allow passing common visual kwargs but ignore tkcalendar-specific ones
            ignored = {"date_pattern", "background", "foreground", "maxdate"}
            filtered = {k: v for k, v in kwargs.items() if k not in ignored}
            super().__init__(master, textvariable=self._var, **filtered)
        def get(self):
            return self._var.get()

from db import run_query, DBError
import validators as val


class ViewResultAttendance:
    """
    Combined 'View Result & Attendance' screen.

    Fix vs. the original project: attendance percentage used to be read from
    a completely separate, disconnected value in attendance.csv (which
    actually stored per-day Present/Absent rows, not a percentage at all -
    so the "bonus marks" shown in results were meaningless). Here the
    percentage is always computed live from the real attendance records:
        percentage = (days present / total days marked) * 100
    """

    def __init__(self, root):
        self.root = root
        self.root.title("View Result and Attendance")
        self.root.geometry("900x650+250+60")
        self.root.config(bg="white")

        title = Label(self.root, text="View Result and Attendance", font=("goudy old style", 20, "bold"), bg="#343a40", fg="white")
        title.pack(side=TOP, fill=X)

        self.var_roll = StringVar()
        self.var_attendance = StringVar(value="Present")

        search_frame = Frame(self.root, bg="white")
        search_frame.place(x=50, y=70, width=800, height=60)

        Label(search_frame, text="Roll Number:", font=("times new roman", 14), bg="white").place(x=10, y=15)
        Entry(search_frame, textvariable=self.var_roll, font=("times new roman", 14), bg="lightyellow").place(x=150, y=15, width=150)
        Button(search_frame, text="Search Result", font=("goudy old style", 12), bg="#0b5377", fg="white", command=self.search_result).place(x=320, y=10, width=140, height=35)
        Button(search_frame, text="View Attendance", font=("goudy old style", 12), bg="#6c757d", fg="white", command=self.view_attendance).place(x=470, y=10, width=150, height=35)

        self.result_area = Text(self.root, font=("times new roman", 13), bg="lightgray")
        self.result_area.place(x=50, y=150, width=800, height=280)

        attendance_frame = LabelFrame(self.root, text="Mark Attendance", font=("goudy old style", 14, "bold"), bg="white", fg="#333")
        attendance_frame.place(x=50, y=450, width=800, height=140)

        Label(attendance_frame, text="Date:", font=("times new roman", 14), bg="white").place(x=10, y=25)
        self.date_entry = DateEntry(attendance_frame, font=("times new roman", 14), background="darkblue",
                                     foreground="white", date_pattern="yyyy-mm-dd", maxdate=None)
        self.date_entry.place(x=80, y=25, width=150)

        Label(attendance_frame, text="Status:", font=("times new roman", 14), bg="white").place(x=260, y=25)
        self.attendance_cb = ttk.Combobox(attendance_frame, textvariable=self.var_attendance, font=("times new roman", 14), state="readonly")
        self.attendance_cb['values'] = ("Present", "Absent")
        self.attendance_cb.place(x=340, y=25, width=150)
        self.attendance_cb.current(0)

        Button(attendance_frame, text="Mark/Update", font=("goudy old style", 12), bg="#198754", fg="white", command=self.mark_attendance).place(x=520, y=22, width=150, height=35)

        Button(self.root, text="Back to Dashboard", font=("Arial", 12, "bold"), bg="#007bff", fg="white",
               command=self.back_to_dashboard).place(x=10, y=10)

    # ===================== Navigation =====================

    def back_to_dashboard(self):
        self.root.destroy()
        import dashboard
        dashboard_root = Tk()
        dashboard.Dashboard(dashboard_root)
        dashboard_root.mainloop()

    # ===================== Grading helpers =====================

    def calculate_grade(self, total):
        if total >= 90:
            return "A+"
        elif total >= 80:
            return "A"
        elif total >= 70:
            return "B"
        elif total >= 60:
            return "C"
        elif total >= 50:
            return "D"
        else:
            return "F"

    def get_extra_marks(self, attendance_percent):
        if attendance_percent >= 90:
            return 5
        elif attendance_percent >= 80:
            return 4
        elif attendance_percent >= 75:
            return 3
        return 0

    def get_attendance_percentage(self, roll):
        """
        Computes real attendance % from the attendance table:
        present_days / total_marked_days * 100.
        Returns (percentage, total_days_marked).
        """
        try:
            row = run_query(
                """SELECT
                       SUM(CASE WHEN status = 'Present' THEN 1 ELSE 0 END) AS present_days,
                       COUNT(*) AS total_days
                   FROM attendance WHERE roll_no = %s""",
                (roll,), fetchone=True,
            )
        except DBError as e:
            messagebox.showerror("Error", str(e), parent=self.root)
            return 0.0, 0

        if not row or not row["total_days"]:
            return 0.0, 0

        present_days = row["present_days"] or 0
        total_days = row["total_days"]
        percentage = (present_days / total_days) * 100
        return percentage, total_days

    # ===================== Results =====================

    def search_result(self):
        roll = self.var_roll.get().strip()
        self.result_area.delete("1.0", END)

        ok, msg = val.is_valid_roll(roll)
        if not ok:
            messagebox.showerror("Error", msg, parent=self.root)
            return

        try:
            student = run_query("SELECT name FROM students WHERE roll_no = %s", (roll,), fetchone=True)
            rows = run_query(
                "SELECT subject, marks FROM results WHERE roll_no = %s ORDER BY subject",
                (roll,), fetch=True,
            )
        except DBError as e:
            messagebox.showerror("Error", str(e), parent=self.root)
            return

        if not student:
            self.result_area.insert(END, "No student found with this Roll Number.")
            return

        self.result_area.insert(END, f"Results for Roll Number: {roll}  ({student['name']})\n\n")
        self.result_area.insert(END, f"{'Subject':<30} {'Marks':>10}\n")
        self.result_area.insert(END, "-" * 45 + "\n")

        if not rows:
            self.result_area.insert(END, "\nNo results entered yet for this student.")
            return

        total_marks = 0.0
        for row in rows:
            self.result_area.insert(END, f"{row['subject']:<30} {row['marks']:>10.2f}\n")
            total_marks += row["marks"]

        subject_count = len(rows)
        attendance_percent, days_marked = self.get_attendance_percentage(roll)
        extra_marks = self.get_extra_marks(attendance_percent)
        final_total = total_marks + extra_marks
        average_marks = final_total / subject_count if subject_count else 0
        grade = self.calculate_grade(average_marks)

        self.result_area.insert(END, "-" * 45 + "\n")
        self.result_area.insert(END, f"\nTotal Marks (Before Attendance Bonus): {total_marks:.2f}")
        if days_marked:
            self.result_area.insert(END, f"\nAttendance: {attendance_percent:.2f}%  ({days_marked} day(s) recorded)")
        else:
            self.result_area.insert(END, "\nAttendance: no attendance recorded yet (0 bonus marks)")
        self.result_area.insert(END, f"\nAttendance Bonus Marks: {extra_marks}")
        self.result_area.insert(END, f"\nFinal Total Marks: {final_total:.2f}")
        self.result_area.insert(END, f"\nAverage: {average_marks:.2f}")
        self.result_area.insert(END, f"\nGrade: {grade}")

    # ===================== Attendance =====================

    def mark_attendance(self):
        roll = self.var_roll.get().strip()
        date = self.date_entry.get()
        status = self.var_attendance.get()

        ok, msg = val.is_valid_roll(roll)
        if not ok:
            messagebox.showerror("Error", msg, parent=self.root)
            return

        try:
            run_query(
                """INSERT INTO attendance (roll_no, att_date, status) VALUES (%s, %s, %s)
                   ON CONFLICT(roll_no, att_date) DO UPDATE SET status = excluded.status""",
                (roll, date, status),
            )
        except DBError as e:
            # e.g. roll number not found in students -> friendly FK message from db.py
            messagebox.showerror("Error", str(e), parent=self.root)
            return

        messagebox.showinfo("Saved", f"Attendance for {date} marked as {status}.", parent=self.root)

    def view_attendance(self):
        roll = self.var_roll.get().strip()
        self.result_area.delete("1.0", END)

        ok, msg = val.is_valid_roll(roll)
        if not ok:
            messagebox.showerror("Error", msg, parent=self.root)
            return

        try:
            rows = run_query(
                "SELECT att_date, status FROM attendance WHERE roll_no = %s ORDER BY att_date",
                (roll,), fetch=True,
            )
        except DBError as e:
            messagebox.showerror("Error", str(e), parent=self.root)
            return

        if not rows:
            self.result_area.insert(END, "No attendance record found for this Roll Number.")
            return

        self.result_area.insert(END, f"Attendance History for Roll Number: {roll}\n\n")
        for row in rows:
            self.result_area.insert(END, f"Date: {row['att_date']} | Status: {row['status']}\n")

        percentage, total_days = self.get_attendance_percentage(roll)
        self.result_area.insert(END, f"\nOverall Attendance: {percentage:.2f}%  ({total_days} day(s) recorded)")


if __name__ == "__main__":
    root = Tk()
    obj = ViewResultAttendance(root)
    root.mainloop()