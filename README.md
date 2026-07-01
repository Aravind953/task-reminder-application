# Python Task Reminder Application

A simple beginner-friendly desktop task reminder app built with Tkinter.

## Features

- Add tasks with reminder times
- View all saved tasks
- Delete selected tasks
- Save tasks in `tasks.json`
- Show desktop reminders using `plyer`
- Check for due reminders automatically every 30 seconds

## Requirements

- Python 3.8 or newer
- Tkinter, which is included with most Python installations
- `plyer` for desktop notifications

## Setup

1. Open a terminal in this project folder.
2. Install the required package:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python app.py
```

## How to Use

1. Enter a task in the `Task` field.
2. Enter a reminder time using this format:

```text
YYYY-MM-DD HH:MM
```

Example:

```text
2026-07-01 18:30
```

3. Click `Add Task`.
4. Select a task and click `Delete Selected` to remove it.
5. Keep the app open so it can check reminders and send notifications.

## Notes

- Tasks are saved in `tasks.json` in the same folder as `app.py`.
- Once a reminder notification has been shown, the task is marked as notified.
- If `plyer` is not installed, the app will still open, but desktop notifications will not work.
