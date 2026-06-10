"""
commands.py — Argparse sub-command handler functions.
Each function receives the parsed args namespace and a Store instance.
"""
from models import User, Project, Task
from utils import (
    generate_id, validate_email, validate_date,
    print_success, print_error, print_info, print_warning, print_header,
    display_users, display_projects, display_tasks,
)


# ── User commands ────────────────────────────────────────────────────────────

def cmd_user_add(args, store):
    """
    Handle: user add --name NAME --email EMAIL
    Creates a new user and saves to storage.
    """
    if not validate_email(args.email):
        print_error(f"Invalid email address: '{args.email}'")
        return
    # Check for duplicate email
    existing = [u for u in store.get_all_users() if u.email == args.email]
    if existing:
        print_error(f"A user with email '{args.email}' already exists.")
        return
    user_id = generate_id("u")
    user = User(user_id, args.name.strip(), args.email.strip())
    store.add_user(user)
    print_success(f"User created — ID: {user_id}  Name: {args.name}")


def cmd_user_list(args, store):
    """
    Handle: user list [--search QUERY]
    Lists all users, optionally filtered by name.
    """
    print_header("All Users")
    if args.search:
        users = store.find_users_by_name(args.search)
        print_info(f"Showing results for: '{args.search}'")
    else:
        users = store.get_all_users()
    display_users(users)


def cmd_user_show(args, store):
    """
    Handle: user show USER_ID
    Shows full details and projects for a specific user.
    """
    user = store.get_user(args.user_id)
    if not user:
        print_error(f"User '{args.user_id}' not found.")
        return
    print_header(f"User: {user.name}")
    print_info(f"ID:    {user.user_id}")
    print_info(f"Email: {user.email}")
    projects = store.get_user_projects(args.user_id)
    display_projects(projects, owner_name=user.name)


def cmd_user_delete(args, store):
    """
    Handle: user delete USER_ID
    Deletes a user and all their associated projects and tasks.
    """
    user = store.get_user(args.user_id)
    if not user:
        print_error(f"User '{args.user_id}' not found.")
        return
    try:
        store.delete_user(args.user_id)
        print_success(f"Deleted user '{user.name}' and all their projects/tasks.")
    except KeyError as e:
        print_error(str(e))


# ── Project commands ─────────────────────────────────────────────────────────

def cmd_project_add(args, store):
    """
    Handle: project add --name NAME --owner OWNER_ID [--desc DESC]
    Creates a new project linked to the specified owner.
    """
    owner = store.get_user(args.owner)
    if not owner:
        print_error(f"Owner user '{args.owner}' not found.")
        return
    project_id = generate_id("p")
    desc = args.desc or ""
    project = Project(project_id, args.name.strip(), desc, args.owner)
    try:
        store.add_project(project)
        print_success(
            f"Project created — ID: {project_id}  Name: {args.name}  "
            f"Owner: {owner.name}"
        )
    except (ValueError, KeyError) as e:
        print_error(str(e))


def cmd_project_list(args, store):
    """
    Handle: project list [--user USER_ID] [--search QUERY]
    Lists all projects, or those belonging to a specific user.
    """
    if args.user:
        user = store.get_user(args.user)
        if not user:
            print_error(f"User '{args.user}' not found.")
            return
        print_header(f"Projects for {user.name}")
        projects = store.get_user_projects(args.user)
        display_projects(projects, owner_name=user.name)
    elif args.search:
        print_header(f"Projects matching '{args.search}'")
        projects = store.search_projects(args.search)
        display_projects(projects)
    else:
        print_header("All Projects")
        projects = store.get_all_projects()
        display_projects(projects)


def cmd_project_show(args, store):
    """
    Handle: project show PROJECT_ID
    Shows project details and its task list.
    """
    project = store.get_project(args.project_id)
    if not project:
        print_error(f"Project '{args.project_id}' not found.")
        return
    owner = store.get_user(project.owner_id)
    owner_name = owner.name if owner else project.owner_id
    print_header(f"Project: {project.name}")
    print_info(f"ID:          {project.project_id}")
    print_info(f"Owner:       {owner_name}")
    print_info(f"Status:      {project.status}")
    print_info(f"Description: {project.description or '—'}")
    tasks = store.get_project_tasks(args.project_id)
    display_tasks(tasks, project_name=project.name)


def cmd_project_update(args, store):
    """
    Handle: project update PROJECT_ID [--name N] [--desc D] [--status S]
    Updates one or more fields of a project.
    """
    project = store.get_project(args.project_id)
    if not project:
        print_error(f"Project '{args.project_id}' not found.")
        return
    kwargs = {}
    if args.name:
        kwargs["name"] = args.name
    if args.desc is not None:
        kwargs["description"] = args.desc
    if args.status:
        if args.status not in ("active", "completed", "archived"):
            print_error("Status must be one of: active, completed, archived")
            return
        kwargs["status"] = args.status
    if not kwargs:
        print_warning("Nothing to update. Provide --name, --desc, or --status.")
        return
    try:
        store.update_project(args.project_id, **kwargs)
        print_success(f"Project '{args.project_id}' updated.")
    except KeyError as e:
        print_error(str(e))


def cmd_project_delete(args, store):
    """
    Handle: project delete PROJECT_ID
    Deletes a project and all its tasks.
    """
    project = store.get_project(args.project_id)
    if not project:
        print_error(f"Project '{args.project_id}' not found.")
        return
    try:
        store.delete_project(args.project_id)
        print_success(f"Deleted project '{project.name}' and all its tasks.")
    except KeyError as e:
        print_error(str(e))


# ── Task commands ────────────────────────────────────────────────────────────

def cmd_task_add(args, store):
    """
    Handle: task add --project PROJECT_ID --title TITLE [options]
    Adds a new task to the specified project.
    """
    if not store.get_project(args.project):
        print_error(f"Project '{args.project}' not found.")
        return
    if args.due and not validate_date(args.due):
        print_error("Due date must be in YYYY-MM-DD format.")
        return
    task_id = generate_id("t")
    task = Task(task_id, args.title.strip(), args.desc or "", args.due or None)
    try:
        store.add_task(task, args.project)
        print_success(f"Task created — ID: {task_id}  Title: {args.title}")
    except (ValueError, KeyError) as e:
        print_error(str(e))


def cmd_task_list(args, store):
    """
    Handle: task list --project PROJECT_ID
    Lists all tasks in a project.
    """
    project = store.get_project(args.project)
    if not project:
        print_error(f"Project '{args.project}' not found.")
        return
    print_header(f"Tasks for project: {project.name}")
    tasks = store.get_project_tasks(args.project)
    display_tasks(tasks, project_name=project.name)


def cmd_task_complete(args, store):
    """
    Handle: task complete TASK_ID
    Marks a task as completed.
    """
    try:
        store.complete_task(args.task_id)
        print_success(f"Task '{args.task_id}' marked as complete.")
    except KeyError as e:
        print_error(str(e))


def cmd_task_reopen(args, store):
    """
    Handle: task reopen TASK_ID
    Reopens a completed task.
    """
    try:
        store.reopen_task(args.task_id)
        print_success(f"Task '{args.task_id}' reopened.")
    except KeyError as e:
        print_error(str(e))


def cmd_task_assign(args, store):
    """
    Handle: task assign TASK_ID --user USER_ID
    Assigns a contributor to a task.
    """
    try:
        store.assign_contributor(args.task_id, args.user)
        user = store.get_user(args.user)
        print_success(
            f"Assigned '{user.name}' as contributor to task '{args.task_id}'."
        )
    except KeyError as e:
        print_error(str(e))


def cmd_task_delete(args, store):
    """
    Handle: task delete TASK_ID
    Deletes a task and removes it from its project.
    """
    task = store.get_task(args.task_id)
    if not task:
        print_error(f"Task '{args.task_id}' not found.")
        return
    try:
        store.delete_task(args.task_id)
        print_success(f"Deleted task '{task.title}'.")
    except KeyError as e:
        print_error(str(e))
