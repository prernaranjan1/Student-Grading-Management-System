import tkinter as tk
from tkinter import messagebox


class Dashboard:

    def __init__(self, root):

        self.root = root

        self.root.title("Student Grading Management System")
        self.root.geometry("600x450")
        self.root.configure(bg="white")

        # Header
        tk.Label(
            root,
            text="Main Dashboard",
            font=("Arial", 20, "bold"),
            bg="#0b5377",
            fg="white",
            pady=10
        ).pack(fill="x")

        # Course
        tk.Button(
            root,
            text="1. Course Details",
            font=("Arial", 14, "bold"),
            bg="#17a2b8",
            fg="white",
            command=self.open_course_details
        ).place(x=180, y=80, width=250, height=45)

        # Student
        tk.Button(
            root,
            text="2. Student Registration",
            font=("Arial", 14, "bold"),
            bg="#28a745",
            fg="white",
            command=self.open_student_registration
        ).place(x=180, y=140, width=250, height=45)

        # Result
        tk.Button(
            root,
            text="3. Result Entry",
            font=("Arial", 14, "bold"),
            bg="#ffc107",
            fg="black",
            command=self.open_result_entry
        ).place(x=180, y=200, width=250, height=45)

        # View result
        tk.Button(
            root,
            text="4. View Result & Attendance",
            font=("Arial", 14, "bold"),
            bg="#6f42c1",
            fg="white",
            command=self.open_view_result
        ).place(x=180, y=260, width=250, height=45)

        # Logout
        tk.Button(
            root,
            text="Logout",
            font=("Arial", 11, "bold"),
            bg="#dc3545",
            fg="white",
            command=self.logout
        ).place(x=500, y=390, width=80, height=30)

    # ---------------- MODULES ----------------

    def open_course_details(self):

        try:
            import course_details

            window = tk.Toplevel(self.root)

            course_details.CourseDetails(window)

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Unable to open Course Details.\n\n{e}"
            )

    def open_student_registration(self):

        try:
            import student_registration

            window = tk.Toplevel(self.root)

            student_registration.StudentRegistration(window)

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Unable to open Student Registration.\n\n{e}"
            )

    def open_result_entry(self):

        try:
            import result_entry

            window = tk.Toplevel(self.root)

            result_entry.ResultEntry(window)

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Unable to open Result Entry.\n\n{e}"
            )

    def open_view_result(self):

        try:
            import view_result

            window = tk.Toplevel(self.root)

            view_result.ViewResultAttendance(window)

        except Exception as e:

            messagebox.showerror(
                "Error",
                f"Unable to open Result & Attendance.\n\n{e}"
            )

    # ---------------- LOGOUT ----------------

    def logout(self):

        confirm = messagebox.askyesno(
            "Logout",
            "Do you really want to logout?",
            parent=self.root
        )

        if confirm:
            self.root.destroy()


if __name__ == "__main__":

    root = tk.Tk()

    app = Dashboard(root)

    root.mainloop()