# Imports
from rich.console import Console  # pyright: ignore[reportMissingImports]
from rich.live import Live  # pyright: ignore[reportMissingImports]
from rich.console import Group # pyright: ignore[reportMissingImports]
from rich.text import Text # pyright: ignore[reportMissingImports]
from pathlib import Path
import os
import signal
from renderer import VIOLET, MUTED, WARNING
import logging
from dataclasses import asdict
from datetime import datetime, date

from models import (
    LocalRepository,
    RemoteSummary,
    RemoteActivity,
    ContributionDay,
    ContributionCalendar
)

from widget_cache import (
    configure_logging,
    save_cache,
    load_cache
)

from local_repositories import (
    get_desktop_path,
    collect_repositories
)

from repository_stats import (
    summarize_remote_repositories
)

from github_api import (
    get_authenticated_username,
    get_remote_repositories,
    get_open_pull_requests,
    get_assigned_issues,
    get_recent_activity,
    get_contribution_calendar
)

from renderer import (
    render_local_panel,
    render_remote_panel,
    render_contribution_calendar,
    build_dashboard
)

# Refreshes the local repositories panel and saves the data to cache
def refresh_local() -> Group: 
    repositories, errors = collect_repositories(get_desktop_path())
    save_cache("local", {
        "repositories": [
            {
                **asdict(repo),
                "path": str(repo.path),
                "last_commit_date": repo.last_commit_date.isoformat() if repo.last_commit_date else None
            }
            for repo in repositories
        ],
        "errors": len(errors)
    })
    return render_local_panel(repositories, len(errors))

# Restores the local repositories panel from cache if available and if necessary
def restore_local() -> Group | None:
    data = load_cache("local")
    if data is None:
        return None
    repositories = []
    for record in data["repositories"]:
        record["path"] = Path(record["path"])
        if record["last_commit_date"]:
            record["last_commit_date"] = datetime.fromisoformat(record["last_commit_date"])
        repositories.append(LocalRepository(**record))
    return render_local_panel(repositories, data["errors"])

# Refreshes the remote repositories panel and saves the data to cache
def refresh_remote() -> Group:
    username = get_authenticated_username()
    repositories = get_remote_repositories()
    summary = summarize_remote_repositories(
        repositories,
        get_open_pull_requests(username),
        get_assigned_issues(username)
    )
    activity = get_recent_activity(username)

    save_cache(
            "remote",
            {
                "username": username,
                "summary": asdict(summary),
                "activity": [
                    {
                        **asdict(event),
                        "created_at": event.created_at.isoformat()
                    }
                    for event in activity
                ]
            }
        )

    return render_remote_panel(
        username,
        summary,
        activity
    )

# Refreshes the contribution calendar panel and saves the data to cache
def refresh_calendar() -> Group:

    calendar = get_contribution_calendar()

    save_cache(
        "calendar",
        {
            "total": calendar.total,
            "weeks": [
                [
                    {
                        **asdict(day),
                        "day": day.day.isoformat()
                    }
                    for day in week
                ]
                for week in calendar.weeks
            ]
        }
    )

    return render_contribution_calendar(
        calendar
    )

# Displays which parameter is currently being loaded in the widget
def loading_panel(message: str) -> Group:

    return Group(
        Text(message, style=MUTED)
    )

# Displays the header line with the title and any errors or cached data
def update_header(dashboard, errors, cached):

    title = Text(
        "DEVELOPER DASHBOARD",
        style=f"bold {VIOLET}",
        justify="center"
    )

    if cached:
        names = ", ".join(
            name.upper()
            for name in sorted(cached)
        )
        title.append(
            f" · CACHE: {names}",
            style=MUTED
        )

    if errors:
        failed = ", ".join(
            name.upper()
            for name in errors
        )
        title.append(
            f" · UPDATE FAILED: {failed}",
            style=WARNING
        )

    dashboard["header"].update(title)

# Restores the remote repositories panel from cache if available and if necessary
def restore_remote() -> Group | None:

    data = load_cache("remote")

    if data is None:
        return None

    summary = RemoteSummary(
        **data["summary"]
    )

    activity = [
        RemoteActivity(
            **{
                **event,
                "created_at": datetime.fromisoformat(
                    event["created_at"]
                )
            }
        )
        for event in data["activity"]
    ]

    return render_remote_panel(
        data["username"],
        summary,
        activity
    )

# Restores the contribution calendar panel from cache if available and if necessary
def restore_calendar() -> Group | None:

    data = load_cache("calendar")

    if data is None:
        return None

    weeks = [
        [
            ContributionDay(
                **{
                    **day,
                    "day": date.fromisoformat(day["day"])
                }
            )
            for day in week
        ]
        for week in data["weeks"]
    ]

    calendar = ContributionCalendar(
        total=data["total"],
        weeks=weeks
    )

    return render_contribution_calendar(
        calendar
    )

# Renders each panel with the appropriate data
def load_initial_panels():

    panels = {
        "local": loading_panel(
            "Loading local repositories..."
        ),
        "remote": loading_panel(
            "Loading GitHub data..."
        ),
        "calendar": loading_panel(
            "Loading contributions..."
        )
    }

    cached = set()

    restorers = {
        "local": restore_local,
        "remote": restore_remote,
        "calendar": restore_calendar
    }

    for name, restore in restorers.items():

        try:
            panel = restore()

            if panel is not None:

                panels[name] = panel

                cached.add(name)

        except Exception:

            logging.exception(
                "Failed to restore panel: %s",
                name
            )

    return panels, cached

# Main function that orchestrates the widget's behavior, including loading cached data, refreshing panels, and handling terminal resizing events
def main():
    configure_logging()
    session = os.environ.get("HYPRLAND_INSTANCE_SIGNATURE")
    previous = load_cache("session") or {}
    reopening = session and previous.get("id") == session and isinstance(previous.get("errors"), dict)
    panels, cached = load_initial_panels()
    errors = previous.get("errors", {}) if reopening else {}
    if reopening:
        for name in panels.keys() - cached:
            errors[name] = "Unavailable"
            panels[name] = loading_panel(f"{name.upper()} unavailable")
        cached.intersection_update(errors)
    dashboard = build_dashboard(panels["local"], panels["remote"], panels["calendar"])
    update_header(dashboard, errors, cached)

    collectors = {
        "local": refresh_local,
        "remote": refresh_remote,
        "calendar": refresh_calendar
    }
    with Live(dashboard, console=Console(), screen=True, auto_refresh=False) as live:
        if not reopening:
            for name, collect in collectors.items():
                try:
                    dashboard[name].update(collect())
                    cached.discard(name)
                except Exception as error:
                    logging.exception("Update failed: %s", name)
                    errors[name] = type(error).__name__
                    if name not in cached:
                        dashboard[name].update(loading_panel(f"{name.upper()} unavailable"))
                update_header(dashboard, errors, cached)
                live.refresh()

            if session:
                save_cache("session", {"id": session, "errors": errors})

        signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGWINCH})
        while True:
            signal.sigwait({signal.SIGWINCH})
            live.refresh()


if __name__ == "__main__":
    main()
