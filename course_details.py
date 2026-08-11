from tkinter import *
from tkinter import ttk, messagebox

from db import run_query, DBError
import validators as val


class CourseDetails:
    def __init__(self, root):
        self.root = root
        self.root.title("Course Details")
        self.root.geometry("800x500+350+150")
        self.root.config(bg="white")

        self.var_course_id = StringVar()
        self.var_course_name = StringVar()
        self.var_course_type = StringVar()

        Label(self.root, text="Course Details", font=("Helvetica", 20, "bold"), bg="#0b5377", fg="white").pack(fill=X)

        Label(self.root, text="Course ID:", font=("Arial", 14), bg="white").place(x=50, y=80)
        Entry(self.root, textvariable=self.var_course_id, font=("Arial", 14), bg="lightyellow").place(x=180, y=80, width=200)

        Label(self.root, text="Course Name:", font=("Arial", 14), bg="white").place(x=50, y=130)
        Entry(self.root, textvariable=self.var_course_name, font=("Arial", 14), bg="lightyellow").place(x=180, y=130, width=200)

        Label(self.root, text="Course Type:", font=("Arial", 14), bg="white").place(x=50, y=180)
        self.type_combo = ttk.Combobox(self.root, textvariable=self.var_course_type, font=("Arial", 14), state="readonly")
        self.type_combo['values'] = ("Core", "Elective", "Lab")
        self.type_combo.place(x=180, y=180, width=200)
        self.type_combo.current(0)

        Button(self.root, text="Add Course", font=("Arial", 12), bg="#28a745", fg="white", command=self.add_course).place(x=420, y=80, width=140)
        Button(self.root, text="Search Course", font=("Arial", 12), bg="#17a2b8", fg="white", command=self.search_course).place(x=580, y=80, width=160)
        Button(self.root, text="Delete Course", font=("Arial", 12), bg="#dc3545", fg="white", command=self.delete_course).place(x=420, y=130, width=140)
        Button(self.root, text="Show All Courses", font=("Arial", 12), bg="#6f42c1", fg="white", command=self.display_courses).place(x=580, y=130, width=160)
        Button(self.root, text="Clear", font=("Arial", 12), bg="#6c757d", fg="white", command=self.clear_fields).place(x=420, y=180, width=140)

        frame = Frame(self.root, bg="white")
        frame.place(x=50, y=250, width=700, height=200)

        self.scrollbar = Scrollbar(frame, orient=VERTICAL)
        self.course_list = Text(frame, font=("Arial", 12), bg="lightgrey", yscrollcommand=self.scrollbar.set)
        self.scrollbar.config(command=self.course_list.yview)
        self.scrollbar.pack(side=RIGHT, fill=Y)
        self.course_list.pack(fill=BOTH, expand=1)

        Button(self.root, text="Back to Dashboard", font=("Arial", 12, "bold"), bg="#007bff", fg="white",
               command=self.back_to_dashboard).place(x=10, y=10)

        self.display_courses()

    def back_to_dashboard(self):
        self.root.destroy()

    def clear_fields(self):
        self.var_course_id.set("")
        self.var_course_name.set("")
        self.type_combo.current(0)

    def add_course(self):
        cid = self.var_course_id.get().strip()
        cname = self.var_course_name.get().strip()
        ctype = self.var_course_type.get().strip()

        ok, msg = val.not_empty(cid, "Course ID")
        if not ok:
            messagebox.showerror("Error", msg, parent=self.root)
            return
        ok, msg = val.not_empty(cname, "Course Name")
        if not ok:
            messagebox.showerror("Error", msg, parent=self.root)
            return
        ok, msg = val.not_empty(ctype, "Course Type")
        if not ok:
            messagebox.showerror("Error", msg, parent=self.root)
            return

        try:
            run_query(
                "INSERT INTO courses (course_id, course_name, course_type) VALUES (%s, %s, %s)",
                (cid, cname, ctype),
            )
        except DBError as e:
            # Duplicate primary key lands here with a friendly message from db.py
            messagebox.showerror("Error", str(e), parent=self.root)
            return

        messagebox.showinfo("Success", "Course added successfully.", parent=self.root)
        self.clear_fields()
        self.display_courses()

    def search_course(self):
        cid = self.var_course_id.get().strip()
        self.course_list.delete("1.0", END)

        if cid == "":
            messagebox.showerror("Error", "Please enter a Course ID to search.", parent=self.root)
            return

        try:
            rows = run_query(
                "SELECT course_id, course_name, course_type FROM courses WHERE course_id = %s",
                (cid,), fetch=True,
            )
        except DBError as e:
            messagebox.showerror("Error", str(e), parent=self.root)
            return

        if rows:
            for row in rows:
                self.course_list.insert(
                    END, f"ID: {row['course_id']} | Name: {row['course_name']} | Type: {row['course_type']}\n"
                )
        else:
            self.course_list.insert(END, "No course found with the given ID.")

    def delete_course(self):
        cid = self.var_course_id.get().strip()
        if cid == "":
            messagebox.showerror("Error", "Please enter a Course ID to delete.", parent=self.root)
            return

        try:
            _, rowcount = run_query("DELETE FROM courses WHERE course_id = %s", (cid,))
        except DBError as e:
            messagebox.showerror("Error", str(e), parent=self.root)
            return

        if rowcount:
            messagebox.showinfo("Deleted", "Course deleted successfully.", parent=self.root)
        else:
            messagebox.showinfo("Info", "No course found with the given ID.", parent=self.root)

        self.clear_fields()
        self.display_courses()

    def display_courses(self):
        self.course_list.delete("1.0", END)
        try:
            rows = run_query(
                "SELECT course_id, course_name, course_type FROM courses ORDER BY course_id",
                fetch=True,
            )
        except DBError as e:
            messagebox.showerror("Error", str(e), parent=self.root)
            return

        for row in rows:
            self.course_list.insert(
                END, f"ID: {row['course_id']} | Name: {row['course_name']} | Type: {row['course_type']}\n"
            )


if __name__ == "__main__":
    root = Tk()
    obj = CourseDetails(root)
    root.mainloop()