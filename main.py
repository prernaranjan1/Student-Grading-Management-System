import tkinter as tk
from tkinter import messagebox

from db import init_db


class LoginPage:

    def __init__(self, root):
        self.root = root

        self.root.title("Student Grading System")
        self.root.geometry("400x300")
        self.root.configure(bg="white")

        tk.Label(
            root,
            text="Student Grading System Login",
            font=("Arial", 16, "bold"),
            bg="#0b5377",
            fg="white",
            pady=10
        ).pack(fill="x")

        tk.Label(
            root,
            text="Username",
            font=("Arial", 12),
            bg="white"
        ).place(x=50, y=80)

        self.username_entry = tk.Entry(
            root,
            font=("Arial", 12)
        )
        self.username_entry.place(x=150, y=80, width=200)

        tk.Label(
            root,
            text="Password",
            font=("Arial", 12),
            bg="white"
        ).place(x=50, y=130)

        self.password_entry = tk.Entry(
            root,
            font=("Arial", 12),
            show="*"
        )
        self.password_entry.place(x=150, y=130, width=200)

        tk.Button(
            root,
            text="Login",
            font=("Arial", 12, "bold"),
            bg="#0b5377",
            fg="white",
            command=self.login
        ).place(x=150, y=180, width=100)

        # Create database and tables
        init_db()

    def login(self):

        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if not username or not password:
            messagebox.showerror(
                "Error",
                "Username and password are required."
            )
            return

        if username == "admin" and password == "admin123":

            messagebox.showinfo(
                "Success",
                "Login Successful"
            )

            self.root.destroy()

            import dashboard

            dashboard_root = tk.Tk()
            dashboard.Dashboard(dashboard_root)
            dashboard_root.mainloop()

        else:
            messagebox.showerror(
                "Error",
                "Invalid Username or Password"
            )


if __name__ == "__main__":
    root = tk.Tk()

    app = LoginPage(root)

    root.mainloop()