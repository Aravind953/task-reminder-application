import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import messagebox

try:
    from plyer import notification
except ImportError:
    notification = None


TASKS_FILE = "tasks.json"
DATE_FORMAT = "%Y-%m-%d %H:%M"
CHECK_INTERVAL_MS = 30_000


class TaskReminderApp:
    """A simple task reminder app built with Tkinter."""

    def __init__(self, root):
        self.root = root
        self.root.title("Task Reminder")
        self.root.geometry("620x420")

        self.tasks = self.load_tasks()

        self.create_widgets()
        self.refresh_task_list()
        self.check_reminders()

    def create_widgets(self):
        """Create all labels, inputs, buttons, and the task list."""
        title_label = tk.Label(
            self.root,
            text="Task Reminder",
            font=("Arial", 18, "bold"),
        )
        title_label.pack(pady=10)

        form_frame = tk.Frame(self.root)
        form_frame.pack(pady=5)

        tk.Label(form_frame, text="Task:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.task_entry = tk.Entry(form_frame, width=45)
        self.task_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form_frame, text="Reminder time:").grid(
            row=1,
            column=0,
            padx=5,
            pady=5,
            sticky="e",
        )
        self.time_entry = tk.Entry(form_frame, width=45)
        self.time_entry.grid(row=1, column=1, padx=5, pady=5)
        self.time_entry.insert(0, datetime.now().strftime(DATE_FORMAT))

        help_label = tk.Label(
            self.root,
            text="Use this format: YYYY-MM-DD HH:MM",
            fg="gray",
        )
        help_label.pack()

        button_frame = tk.Frame(self.root)
        button_frame.pack(pady=10)

        add_button = tk.Button(button_frame, text="Add Task", width=14, command=self.add_task)
        add_button.grid(row=0, column=0, padx=5)

        delete_button = tk.Button(
            button_frame,
            text="Delete Selected",
            width=14,
            command=self.delete_task,
        )
        delete_button.grid(row=0, column=1, padx=5)

        refresh_button = tk.Button(
            button_frame,
            text="View Tasks",
            width=14,
            command=self.refresh_task_list,
        )
        refresh_button.grid(row=0, column=2, padx=5)

        list_frame = tk.Frame(self.root)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        self.task_listbox = tk.Listbox(list_frame, height=10)
        self.task_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(list_frame, command=self.task_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.task_listbox.config(yscrollcommand=scrollbar.set)

    def load_tasks(self):
        """Load tasks from tasks.json. Return an empty list if the file is missing."""
        if not os.path.exists(TASKS_FILE):
            return []

        try:
            with open(TASKS_FILE, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            messagebox.showwarning(
                "Could not load tasks",
                "The tasks file could not be read, so the app will start with no tasks.",
            )
            return []

    def save_tasks(self):
        """Save the current task list to tasks.json."""
        with open(TASKS_FILE, "w", encoding="utf-8") as file:
            json.dump(self.tasks, file, indent=4)

    def add_task(self):
        """Add a new task after checking that the text and time are valid."""
        task_text = self.task_entry.get().strip()
        reminder_time = self.time_entry.get().strip()

        if not task_text:
            messagebox.showerror("Missing task", "Please enter a task.")
            return

        if not self.is_valid_time(reminder_time):
            messagebox.showerror(
                "Invalid time",
                "Please enter the reminder time in this format: YYYY-MM-DD HH:MM",
            )
            return

        task = {
            "text": task_text,
            "reminder_time": reminder_time,
            "notified": False,
        }

        self.tasks.append(task)
        self.save_tasks()
        self.refresh_task_list()

        self.task_entry.delete(0, tk.END)
        messagebox.showinfo("Task added", "Your task was added successfully.")

    def delete_task(self):
        """Delete the task that is currently selected in the list."""
        if not self.tasks:
            messagebox.showinfo("No tasks", "There are no tasks to delete.")
            return

        selected_index = self.task_listbox.curselection()

        if not selected_index:
            messagebox.showerror("No task selected", "Please select a task to delete.")
            return

        task_index = selected_index[0]
        task_text = self.tasks[task_index]["text"]

        confirm_delete = messagebox.askyesno(
            "Delete task",
            f"Delete this task?\n\n{task_text}",
        )

        if confirm_delete:
            del self.tasks[task_index]
            self.save_tasks()
            self.refresh_task_list()

    def refresh_task_list(self):
        """Display all saved tasks in the listbox."""
        self.task_listbox.delete(0, tk.END)

        if not self.tasks:
            self.task_listbox.insert(tk.END, "No tasks yet.")
            return

        for task in self.tasks:
            status = "notified" if task.get("notified") else "pending"
            display_text = f"{task['reminder_time']} | {task['text']} ({status})"
            self.task_listbox.insert(tk.END, display_text)

    def check_reminders(self):
        """Check whether any reminders are due, then schedule the next check."""
        now = datetime.now()
        tasks_changed = False

        for task in self.tasks:
            if task.get("notified"):
                continue

            try:
                reminder_time = datetime.strptime(task["reminder_time"], DATE_FORMAT)
            except ValueError:
                continue

            if reminder_time <= now:
                self.show_notification(task["text"])
                task["notified"] = True
                tasks_changed = True

        if tasks_changed:
            self.save_tasks()
            self.refresh_task_list()

        self.root.after(CHECK_INTERVAL_MS, self.check_reminders)

    def show_notification(self, task_text):
        """Show a desktop notification with plyer."""
        if notification is None:
            messagebox.showwarning(
                "Notification unavailable",
                "Install plyer to receive desktop notifications: pip install plyer",
            )
            return

        notification.notify(
            title="Task Reminder",
            message=task_text,
            app_name="Task Reminder",
            timeout=10,
        )

    def is_valid_time(self, reminder_time):
        """Return True only when the reminder time matches DATE_FORMAT."""
        try:
            datetime.strptime(reminder_time, DATE_FORMAT)
            return True
        except ValueError:
            return False


if __name__ == "__main__":
    root = tk.Tk()
    app = TaskReminderApp(root)
    root.mainloop()
