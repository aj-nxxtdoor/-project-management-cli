#!/usr/bin/env python3
"""
main.py — Entry point for the Project Management CLI Tool.

Usage:
    python main.py user add --name "Alice" --email alice@example.com
    python main.py project add --name "Sprint 1" --owner u-abc123
    python main.py task add --project p-xyz789 --title "Write tests"
    python main.py --help
"""
import argparse
import sys

from store import Store
from commands import (
    cmd_user_add, cmd_user_list, cmd_user_show, cmd_user_delete,
    cmd_project_add, cmd_project_list, cmd_project_show,
    cmd_project_update, cmd_project_delete,
    cmd_task_add, cmd_task_list, cmd_task_complete,
    cmd_task_reopen, cmd_task_assign, cmd_task_delete,
)


def build_parser() -> argparse.ArgumentParser:
    """
    Construct and return the top-level argument parser with all sub-commands.

    Returns:
        argparse.ArgumentParser: The fully configured parser.
    """
    parser = argparse.ArgumentParser(
        prog="pm",
        description="📋  Project Management CLI Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py user add --name "Alice" --email alice@example.com
  python main.py user list
  python main.py project add --name "Sprint 1" --owner <user_id>
  python main.py project list --user <user_id>
  python main.py task add --project <project_id> --title "Write tests" --due 2026-07-01
  python main.py task complete <task_id>
        """,
    )

    sub = parser.add_subparsers(dest="entity", metavar="ENTITY",
                                help="user | project | task")
    sub.required = True

    # ── user ──────────────────────────────────────────────────────────────────
    user_p = sub.add_parser("user", help="Manage users")
    user_sub = user_p.add_subparsers(dest="action", metavar="ACTION")
    user_sub.required = True

    # user add
    ua = user_sub.add_parser("add", help="Create a new user")
    ua.add_argument("--name", required=True, help="Full name")
    ua.add_argument("--email", required=True, help="Email address")

    # user list
    ul = user_sub.add_parser("list", help="List all users")
    ul.add_argument("--search", metavar="QUERY", help="Filter by name")

    # user show
    us = user_sub.add_parser("show", help="Show user details and projects")
    us.add_argument("user_id", help="User ID")

    # user delete
    ud = user_sub.add_parser("delete", help="Delete a user (and their projects)")
    ud.add_argument("user_id", help="User ID")

    # ── project ───────────────────────────────────────────────────────────────
    proj_p = sub.add_parser("project", help="Manage projects")
    proj_sub = proj_p.add_subparsers(dest="action", metavar="ACTION")
    proj_sub.required = True

    # project add
    pa = proj_sub.add_parser("add", help="Create a new project")
    pa.add_argument("--name", required=True, help="Project name")
    pa.add_argument("--owner", required=True, metavar="USER_ID",
                    help="Owner's user ID")
    pa.add_argument("--desc", metavar="TEXT", help="Project description")

    # project list
    pl = proj_sub.add_parser("list", help="List projects")
    pl.add_argument("--user", metavar="USER_ID", help="Filter by owner")
    pl.add_argument("--search", metavar="QUERY", help="Search by name/description")

    # project show
    ps = proj_sub.add_parser("show", help="Show project details and tasks")
    ps.add_argument("project_id", help="Project ID")

    # project update
    pu = proj_sub.add_parser("update", help="Update project fields")
    pu.add_argument("project_id", help="Project ID")
    pu.add_argument("--name", help="New name")
    pu.add_argument("--desc", metavar="TEXT", help="New description")
    pu.add_argument("--status", choices=["active", "completed", "archived"],
                    help="New status")

    # project delete
    pd = proj_sub.add_parser("delete", help="Delete a project (and its tasks)")
    pd.add_argument("project_id", help="Project ID")

    # ── task ──────────────────────────────────────────────────────────────────
    task_p = sub.add_parser("task", help="Manage tasks")
    task_sub = task_p.add_subparsers(dest="action", metavar="ACTION")
    task_sub.required = True

    # task add
    ta = task_sub.add_parser("add", help="Add a task to a project")
    ta.add_argument("--project", required=True, metavar="PROJECT_ID",
                    help="Project ID")
    ta.add_argument("--title", required=True, help="Task title")
    ta.add_argument("--desc", metavar="TEXT", help="Task description")
    ta.add_argument("--due", metavar="YYYY-MM-DD", help="Due date")

    # task list
    tl = task_sub.add_parser("list", help="List tasks in a project")
    tl.add_argument("--project", required=True, metavar="PROJECT_ID",
                    help="Project ID")

    # task complete
    tc = task_sub.add_parser("complete", help="Mark a task as complete")
    tc.add_argument("task_id", help="Task ID")

    # task reopen
    tr = task_sub.add_parser("reopen", help="Reopen a completed task")
    tr.add_argument("task_id", help="Task ID")

    # task assign
    tassign = task_sub.add_parser("assign", help="Assign a contributor to a task")
    tassign.add_argument("task_id", help="Task ID")
    tassign.add_argument("--user", required=True, metavar="USER_ID",
                          help="User ID of contributor")

    # task delete
    tdel = task_sub.add_parser("delete", help="Delete a task")
    tdel.add_argument("task_id", help="Task ID")

    return parser


# Dispatch table mapping (entity, action) → handler function
DISPATCH = {
    ("user", "add"):      cmd_user_add,
    ("user", "list"):     cmd_user_list,
    ("user", "show"):     cmd_user_show,
    ("user", "delete"):   cmd_user_delete,
    ("project", "add"):    cmd_project_add,
    ("project", "list"):   cmd_project_list,
    ("project", "show"):   cmd_project_show,
    ("project", "update"): cmd_project_update,
    ("project", "delete"): cmd_project_delete,
    ("task", "add"):      cmd_task_add,
    ("task", "list"):     cmd_task_list,
    ("task", "complete"): cmd_task_complete,
    ("task", "reopen"):   cmd_task_reopen,
    ("task", "assign"):   cmd_task_assign,
    ("task", "delete"):   cmd_task_delete,
}


def main():
    """Parse arguments, initialize the store, and dispatch to the handler."""
    parser = build_parser()
    args = parser.parse_args()

    store = Store()
    key = (args.entity, args.action)
    handler = DISPATCH.get(key)

    if handler:
        handler(args, store)
    else:
        parser.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
