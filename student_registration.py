from tkinter import *
from tkinter import ttk, messagebox

from db import run_query, DBError
import validators as val


class StudentRegistration:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Registration")
        self.root.geometry("750x600+300+80")
        self.root.config(bg="white")

        title = Label(self.root, text="Student Registration Form", font=("goudy old style", 18, "bold"), bg="#033054", fg="white")
        title.pack(side=TOP, fill=X)

        self.var_name = StringVar()
        self.var_roll = StringVar()
        self.var_course = StringVar()
        self.var_gender = StringVar()
        self.var_email = StringVar()
        self.var_contact = StringVar()

        Label(self.root, text="Student Name:", font=("times new roman", 14), bg="white").place(x=30, y=70)
        Entry(self.root, textvariable=self.var_name, font=("times new roman", 14), bg="lightgray").place(x=200, y=70, width=250)

        Label(self.root, text="Roll Number:", font=("times new roman", 14), bg="white").place(x=30, y=120)
        self.roll_entry = Entry(self.root, textvariable=self.var_roll, font=("times new roman", 14), bg="lightgray")
        self.roll_entry.place(x=200, y=120, width=250)

        Label(self.root, text="Course:", font=("times new roman", 14), bg="white").place(x=30, y=170)
        self.course_combobox = ttk.Combobox(self.root, textvariable=self.var_course, font=("times new roman", 14), state="readonly")
        self.course_combobox["values"] = ("Select", "B.Tech", "B.Sc", "BCA", "MCA", "MBA")
        self.course_combobox.current(0)
        self.course_combobox.place(x=200, y=170, width=250)

        Label(self.root, text="Gender:", font=("times new roman", 14), bg="white").place(x=30, y=220)
        self.gender_combobox = ttk.Combobox(self.root, textvariable=self.var_gender, font=("times new roman", 14), state="readonly")
        self.gender_combobox["values"] = ("Select", "Male", "Female", "Other")
        self.gender_combobox.current(0)
        self.gender_combobox.place(x=200, y=220, width=250)

        Label(self.root, text="Email:", font=("times new roman", 14), bg="white").place(x=30, y=270)
        Entry(self.root, textvariable=self.var_email, font=("times new roman", 14), bg="lightgray").place(x=200, y=270, width=250)

        Label(self.root, text="Contact No:", font=("times new roman", 14), bg="white").place(x=30, y=320)
        Entry(self.root, textvariable=self.var_contact, font=("times new roman", 14), bg="lightgray").place(x=200, y=320, width=250)

        Button(self.root, text="Submit", font=("goudy old style", 12, "bold"), bg="#0b5377", fg="white", command=self.save_data).place(x=200, y=380, width=100, height=40)
        Button(self.root, text="View", font=("goudy old style", 12, "bold"), bg="#198754", fg="white", command=self.view_students).place(x=310, y=380, width=100, height=40)
        Button(self.root, text="Update", font=("goudy old style", 12, "bold"), bg="#ffc107", fg="black", command=self.update_student).place(x=420, y=380, width=100, height=40)
        Button(self.root, text="Delete", font=("goudy old style", 12, "bold"), bg="#dc3545", fg="white", command=self.delete_student).place(x=530, y=380, width=100, height=40)
        Button(self.root, text="Back to Dashboard", font=("goudy old style", 12, "bold"), bg="#007bff", fg="white", command=self.back_to_dashboard).place(x=30, y=10)

        frame = Frame(self.root, bg="white")
        frame.place(x=30, y=440, width=690, height=140)

        scroll_x = Scrollbar(frame, orient=HORIZONTAL)
        scroll_y = Scrollbar(frame, orient=VERTICAL)

        self.student_table = ttk.Treeview(frame, columns=("roll", "name", "course", "gender", "email", "contact"),
                                          xscrollcommand=scroll_x.set, yscrollcommand=scroll_y.set)

        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.student_table.xview)
        scroll_y.config(command=self.student_table.yview)

        self.student_table.heading("roll", text="Roll No")
        self.student_table.heading("name", text="Name")
        self.student_table.heading("course", text="Course")
        self.student_table.heading("gender", text="Gender")
        self.student_table.heading("email", text="Email")
        self.student_table.heading("contact", text="Contact No")
        self.student_table["show"] = "headings"

        self.student_table.column("roll", width=80)
        self.student_table.column("name", width=120)
        self.student_table.column("course", width=100)
        self.student_table.column("gender", width=80)
        self.student_table.column("email", width=150)
        self.student_table.column("contact", width=100)

        self.student_table.pack(fill=BOTH, expand=1)
        self.student_table.bind("<ButtonRelease-1>", self.get_selected_data)

        self.editing = False  # tracks whether roll number field refers to an existing record
        self.view_students()

    def back_to_dashboard(self):
        self.root.destroy()

    def clear_fields(self):
        self.var_roll.set("")
        self.var_name.set("")
        self.var_course.set("Select")
        self.var_gender.set("Select")
        self.var_email.set("")
        self.var_contact.set("")
        self.editing = False
        self.roll_entry.config(state="normal")

    def validate_form(self):
        roll = self.var_roll.get().strip()
        name = self.var_name.get().strip()
        course = self.var_course.get().strip()
        gender = self.var_gender.get().strip()
        email = self.var_email.get().strip()
        contact = self.var_contact.get().strip()

        ok, msg = val.is_valid_roll(roll)
        if not ok:
            return ok, msg
        ok, msg = val.not_empty(name, "Student Name")
        if not ok:
            return ok, msg
        ok, msg = val.is_selected(course, "Course")
        if not ok:
            return ok, msg
        ok, msg = val.is_selected(gender, "Gender")
        if not ok:
            return ok, msg
        ok, msg = val.is_valid_email(email)
        if not ok:
            return ok, msg
        ok, msg = val.is_valid_contact(contact)
        if not ok:
            return ok, msg

        return True, ""

    def save_data(self):
        ok, msg = self.validate_form()
        if not ok:
            messagebox.showerror("Error", msg, parent=self.root)
            return

        roll = self.var_roll.get().strip()
        name = self.var_name.get().strip()
        course = self.var_course.get().strip()
        gender = self.var_gender.get().strip()
        email = self.var_email.get().strip()
        contact = self.var_contact.get().strip()

        try:
            run_query(
                """INSERT INTO students (roll_no, name, course, gender, email, contact)
                   VALUES (%s, %s, %s, %s, %s, %s)""",
                (roll, name, course, gender, email, contact),
            )
        except DBError as e:
            messagebox.showerror("Error", str(e), parent=self.root)
            return

        messagebox.showinfo("Success", "Student Registered Successfully!", parent=self.root)
        self.view_students()
        self.clear_fields()

    def view_students(self):
        try:
            rows = run_query(
                "SELECT roll_no, name, course, gender, email, contact FROM students ORDER BY roll_no",
                fetch=True,
            )
        except DBError as e:
            messagebox.showerror("Error", str(e), parent=self.root)
            return

        self.student_table.delete(*self.student_table.get_children())
        for row in rows:
            self.student_table.insert("", END, values=(
                row["roll_no"], row["name"], row["course"], row["gender"], row["email"], row["contact"]
            ))

    def get_selected_data(self, event):
        selected = self.student_table.focus()
        data = self.student_table.item(selected)
        values = data["values"]
        if values:
            self.var_roll.set(values[0])
            self.var_name.set(values[1])
            self.var_course.set(values[2])
            self.var_gender.set(values[3])
            self.var_email.set(values[4])
            self.var_contact.set(values[5])
            # Roll number is the primary key - lock it while editing an existing record
            # so "Update" can't accidentally rename it into a different student.
            self.editing = True
            self.roll_entry.config(state="readonly")

    def delete_student(self):
        roll_to_delete = self.var_roll.get().strip()
        if not roll_to_delete:
            messagebox.showerror("Error", "Please select a student record first!", parent=self.root)
            return

        try:
            _, rowcount = run_query("DELETE FROM students WHERE roll_no = %s", (roll_to_delete,))
        except DBError as e:
            messagebox.showerror("Error", str(e), parent=self.root)
            return

        if rowcount:
            messagebox.showinfo("Deleted", "Student Record Deleted! (their results/attendance were removed too)", parent=self.root)
            self.view_students()
            self.clear_fields()
        else:
            messagebox.showerror("Error", "Roll Number not found!", parent=self.root)

    def update_student(self):
        if not self.editing:
            messagebox.showerror("Error", "Select a student from the table first, then edit and click Update.", parent=self.root)
            return

        ok, msg = self.validate_form()
        if not ok:
            messagebox.showerror("Error", msg, parent=self.root)
            return

        roll = self.var_roll.get().strip()
        name = self.var_name.get().strip()
        course = self.var_course.get().strip()
        gender = self.var_gender.get().strip()
        email = self.var_email.get().strip()
        contact = self.var_contact.get().strip()

        try:
            _, rowcount = run_query(
                """UPDATE students SET name=%s, course=%s, gender=%s, email=%s, contact=%s
                   WHERE roll_no=%s""",
                (name, course, gender, email, contact, roll),
            )
        except DBError as e:
            messagebox.showerror("Error", str(e), parent=self.root)
            return

        if rowcount:
            messagebox.showinfo("Success", "Student Updated Successfully!", parent=self.root)
            self.view_students()
            self.clear_fields()
        else:
            messagebox.showerror("Error", "Roll Number not found!", parent=self.root)


if __name__ == "__main__":
    root = Tk()
    obj = StudentRegistration(root)
    root.mainloop()