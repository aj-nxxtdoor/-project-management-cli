# 📋 Project Management CLI Tool

A Python command-line application for managing a multi-user project tracking system.
Create users, assign projects, add tasks, track completion, and persist everything to JSON — all from your terminal.

---

## Features

- **User management** — create, list, search, inspect, and delete users
- **Project management** — add projects to users, update status, search by name/description
- **Task management** — add tasks to projects, set due dates, complete/reopen, assign contributors
- **Persistent storage** — all data is saved to JSON files in `data/`
- **Rich output** — colour-coded tables, panels, and status indicators (via `rich`)
- **Input validation** — email format checking, date format validation, duplicate detection
- **Cascading deletes** — deleting a user removes their projects; deleting a project removes its tasks

---

## Project Structure

```
project_manager/
├── main.py              # CLI entry point (argparse)
├── commands.py          # Sub-command handler functions
├── store.py             # Data repository layer (in-memory + JSON persistence)
├── requirements.txt
├── models/
│   ├── user.py          # User class
│   ├── project.py       # Project class
│   └── task.py          # Task class
├── utils/
│   ├── storage.py       # JSON file I/O helpers
│   ├── helpers.py       # ID generation, validation, formatting
│   └── display.py       # Rich-based pretty-printing
├── data/                # Auto-created; stores users.json, projects.json, tasks.json
└── tests/
    ├── test_models.py   # Unit tests for model classes
    ├── test_store.py    # Integration tests for the Store layer
    └── test_helpers.py  # Unit tests for utility functions
```

---

## Setup Instructions

### Prerequisites

- Python 3.10 or higher
- `pip` (included with Python)

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/project-management-cli.git
cd project-management-cli
```

### 2. (Recommended) Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate       # macOS / Linux
venv\Scripts\activate          # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Dependencies:
| Package | Purpose |
|---|---|
| `rich` | Colour tables and formatted CLI output |
| `python-dateutil` | Flexible date parsing utilities |
| `pytest` | Test runner |

---

## Running CLI Commands

All commands follow the pattern:

```bash
python main.py <entity> <action> [arguments]
```

where `<entity>` is `user`, `project`, or `task`.

---

### 👤 User Commands

#### Create a user
```bash
python main.py user add --name "Alice Nguyen" --email alice@example.com
```

#### List all users
```bash
python main.py user list
```

#### Search users by name
```bash
python main.py user list --search alice
```

#### Show a user's profile and projects
```bash
python main.py user show u-2088eb
```

#### Delete a user (and all their projects and tasks)
```bash
python main.py user delete u-2088eb
```

---

### 📁 Project Commands

#### Create a project for a user
```bash
python main.py project add --name "Website Redesign" --owner u-2088eb --desc "Redesign the company site"
```

#### List all projects
```bash
python main.py project list
```

#### List projects for a specific user
```bash
python main.py project list --user u-2088eb
```

#### Search projects by name or description
```bash
python main.py project list --search redesign
```

#### Show a project and its tasks
```bash
python main.py project show p-aa5d35
```

#### Update a project's name, description, or status
```bash
python main.py project update p-aa5d35 --status completed
python main.py project update p-aa5d35 --name "New Site Launch" --desc "Updated scope"
```
Valid statuses: `active`, `completed`, `archived`

#### Delete a project (and all its tasks)
```bash
python main.py project delete p-aa5d35
```

---

### ✅ Task Commands

#### Add a task to a project
```bash
python main.py task add --project p-aa5d35 --title "Create wireframes" --desc "All pages in Figma" --due 2026-07-15
```

#### List all tasks in a project
```bash
python main.py task list --project p-aa5d35
```

#### Mark a task as complete
```bash
python main.py task complete t-fc6619
```

#### Reopen a completed task
```bash
python main.py task reopen t-fc6619
```

#### Assign a contributor to a task
```bash
python main.py task assign t-fc6619 --user u-074e6d
```

#### Delete a task
```bash
python main.py task delete t-fc6619
```

---

## Running Tests

```bash
pytest tests/ -v
```

Expected output: **43 tests, all passing.**

To run a specific test file:
```bash
pytest tests/test_models.py -v
pytest tests/test_store.py -v
pytest tests/test_helpers.py -v
```

---

## Data Files

Data is auto-saved to the `data/` directory as JSON:

| File | Contents |
|---|---|
| `data/users.json` | All user records |
| `data/projects.json` | All project records |
| `data/tasks.json` | All task records |

These files are created automatically on first run. You can inspect or back them up like any text file. They are safe to include in your repository as sample data.

---

## Design Overview

### Data relationships

- **One-to-many**: A User owns many Projects (via `user.project_ids`)
- **One-to-many**: A Project contains many Tasks (via `project.task_ids`)
- **Many-to-many**: Multiple Users can contribute to a Task (via `task.contributor_ids`)

### Architecture

```
main.py  →  commands.py  →  store.py  →  models/
                    ↓
              utils/ (display, helpers, storage)
```

- **`main.py`** parses CLI arguments and dispatches to handler functions
- **`commands.py`** validates inputs and calls `store` methods
- **`store.py`** manages in-memory state and coordinates persistence
- **`models/`** are pure data classes with serialization logic
- **`utils/`** provides stateless helpers (I/O, validation, display)

---

## Known Issues / Limitations

- IDs are auto-generated short hex strings; you copy them from command output to use in subsequent commands.
- No interactive/REPL mode — all input is via CLI arguments.
- No authentication or access control (single-user tool by design).
- Concurrent writes from multiple processes are not safe (last write wins).
- `rich` is an optional dependency; the tool falls back to plain-text output if it is not installed.

---

## Requirements

See `requirements.txt`:

```
rich>=13.0.0
python-dateutil>=2.8.2
pytest>=7.4.0
```
