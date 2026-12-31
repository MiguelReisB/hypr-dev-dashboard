# Imports
from rich.console import Console, Group # pyright: ignore[reportMissingImports]
from rich.table import Table # pyright: ignore[reportMissingImports]
from rich.text import Text # pyright: ignore[reportMissingImports]
from rich.rule import Rule # pyright: ignore[reportMissingImports]
from rich.layout import Layout # pyright: ignore[reportMissingImports]
from models import ContributionCalendar
from models import LocalRepository
from repository_stats import summarize_repositories, get_recent_commits
from models import RemoteSummary, RemoteActivity

# Widget's color palette
LAVENDER = "#C4B5FD" 
PURPLE = "#A78BFA"
VIOLET = "#8B5CF6"
MUTED = "#8B829E"
DIVIDER = "#392B50"
WARNING = "#E9B86B" 
COMMIT_MESSAGE_COLOR = "#00DFFC"

# Font Awesome Brands icons for the panel titles
GIT_ICON = "\uf841"
GITHUB_ICON = "\uf09b"

# Contribution calendar colors and symbol
CONTRIBUTION_COLORS = {
    "NONE": "#20182D",
    "FIRST_QUARTILE": "#452775",
    "SECOND_QUARTILE": "#7041B8",
    "THIRD_QUARTILE": "#9B6DFF",
    "FOURTH_QUARTILE": "#C4A1FF"
}
CONTRIBUTION_SYMBOL = "𜴳 "

# Renders the local repositories panel with summary statistics and recent commits
def render_local_panel(
    repositories: list[LocalRepository],
    error_count: int = 0
) -> Group:

    summary = summarize_repositories(repositories)

    title = Text(
        f"{GIT_ICON}  LOCAL REPOSITORIES",
        style=f"bold {LAVENDER}"
    )

    stats = Table.grid(
        expand=True,
        padding=(0, 1)
    )

    stats.add_column(style=MUTED)
    stats.add_column(style=PURPLE, justify="right")
    stats.add_column(style=MUTED)
    stats.add_column(style=PURPLE, justify="right")

    stats.add_row(
        "Repositories",
        f"{summary.total:02}",
        "Uncommitted",
        Text(
            f"{summary.dirty:02}",
            style=WARNING if summary.dirty else PURPLE
        )
    )

    stats.add_row(
        "Untracked files",
        f"{summary.untracked:02}",
        "Upstream data",
        f"{summary.upstream_known}/{summary.total}"
    )

    stats.add_row(
        "Repos to push",
        f"{summary.pending_push:02}",
        "Repos to pull",
        f"{summary.pending_pull:02}"
    )

    return Group(
        title,
        stats,
        Rule(style=DIVIDER),
        render_recent_commits(repositories),
        *(
            [Text(f"Read errors: {error_count}", style=WARNING)]
            if error_count else []
        )
    )

# Renders the recent commits panel with the most recent commits from local repositories
def render_recent_commits(
    repositories: list[LocalRepository]
) -> Group:

    title = Text(
        "RECENT COMMITS",
        style=f"bold {PURPLE}"
    )

    table = Table.grid(
        expand=True,
        padding=(0, 1)
    )

    table.add_column(
        style=LAVENDER,
        max_width=15,
        no_wrap=True,
        overflow="ellipsis"
    )

    table.add_column(
        no_wrap=True,
        overflow="ellipsis",
        ratio=1
    )

    table.add_column(
        style=MUTED,
        justify="right",
        no_wrap=True
    )

    recent = get_recent_commits(repositories)

    if not recent:
        return Group(
            title,
            Text("No recent commits", style=MUTED)
        )

    for repo in recent:
        table.add_row(
            Text(repo.name),
            Text(repo.last_commit or "", style=COMMIT_MESSAGE_COLOR),
            repo.last_commit_date.strftime("%d %b")
        )

    return Group(title, table)

# Renders the months labels for the contribution calendar panel
def render_month_labels(
    calendar: ContributionCalendar
) -> Text:

    labels = [" "] * (len(calendar.weeks) * 2 + 1)

    for index, week in enumerate(calendar.weeks):

        for contribution in week:

            if contribution.day.day == 1:

                position = index * 2

                month = contribution.day.strftime("%b")[:3]

                labels[position:position + 3] = list(month)

    return Text(
        "    " + "".join(labels),
        style=MUTED
    )

# Renders the contribution calendar panel with the contribution activity for each day
def render_contribution_calendar(
    calendar: ContributionCalendar
) -> Group:

    title = Text(
        f"{GITHUB_ICON}  CONTRIBUTION ACTIVITY · {calendar.total} contributions",
        style=f"bold {LAVENDER}"
    )

    rows = [
        title,
        render_month_labels(calendar)
    ]

    weekdays = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]

    weeks = [
        {day.weekday: day for day in week}
        for week in calendar.weeks
    ]

    for weekday in range(7):

        row = Text(
            f"{weekdays[weekday]:<4}",
            style=MUTED
        )

        for week in weeks:

            contribution = week.get(weekday)

            if contribution is None:
                row.append("  ")
                continue

            color = CONTRIBUTION_COLORS[contribution.level]

            row.append(
                CONTRIBUTION_SYMBOL,
                style=color
            )

        rows.append(row)

    rows.append(render_contribution_legend())

    return Group(*rows)

# Renders the legend for the contribution calendar panel, indicating the color coding for contribution levels
def render_contribution_legend() -> Text:

    legend = Text("Less ", style=MUTED)

    for color in CONTRIBUTION_COLORS.values():

        legend.append(
            CONTRIBUTION_SYMBOL,
            style=color
        )

    legend.append("More", style=MUTED)

    return legend

# Renders the remote repositories panel with summary statistics and recent activity
def render_remote_panel(
    username: str,
    summary: RemoteSummary,
    activity: list[RemoteActivity]
) -> Group:

    title = Text(
        f"{GITHUB_ICON}  GITHUB · {username}",
        style=f"bold {LAVENDER}",
        no_wrap=True,
        overflow="ellipsis"
    )

    stats = Table.grid(
        expand=True,
        padding=(0, 1)
    )

    stats.add_column(style=MUTED)
    stats.add_column(style=PURPLE, justify="right")
    stats.add_column(style=MUTED)
    stats.add_column(style=PURPLE, justify="right")

    stats.add_row(
        "Repositories",
        f"{summary.total:02}",
        "Open PRs",
        f"{summary.open_prs:02}"
    )

    stats.add_row(
        "Public",
        f"{summary.public:02}",
        "Assigned issues",
        f"{summary.assigned_issues:02}"
    )

    stats.add_row(
        "Private",
        f"{summary.private:02}",
        "Archived",
        f"{summary.archived:02}"
    )

    return Group(
        title,
        stats,
        Rule(style=DIVIDER),
        render_recent_activity(activity)
    )

# Renders the recent activity panel with the most recent events from remote repositories
def render_recent_activity(
    activity: list[RemoteActivity]
) -> Group:

    title = Text(
        "RECENT ACTIVITY",
        style=f"bold {PURPLE}"
    )

    table = Table.grid(
        expand=True,
        padding=(0, 1)
    )

    table.add_column(
        style=LAVENDER,
        max_width=15,
        no_wrap=True,
        overflow="ellipsis"
    )

    table.add_column(
        ratio=1,
        no_wrap=True,
        overflow="ellipsis"
    )

    table.add_column(
        style=MUTED,
        justify="right",
        no_wrap=True
    )

    if not activity:
        return Group(
            title,
            Text("No recent activity", style=MUTED)
        )

    for event in activity:

        table.add_row(
            Text(event.repository),

            Text(
                event.description,
                style=COMMIT_MESSAGE_COLOR
            ),

            event.created_at.astimezone().strftime("%d %b")
        )

    return Group(title, table)

# Builds the overall dashboard layout with local repositories panel (meant to be at the top left), 
# remote repositories panel (meant to be at the top right), 
# and contribution calendar panel (below the other two and spanning the width of the dashboard)
def build_dashboard(
    local_panel: Group,
    remote_panel: Group,
    calendar_panel: Group
) -> Layout:

    layout = Layout(name="root")

    layout.split_column(
        Layout(name="header", size=1),
        Layout(name="upper", size=9),
        Layout(name="divider", size=1),
        Layout(name="calendar", size=10)
    )

    layout["upper"].split_row(
        Layout(name="local", ratio=1),
        Layout(name="separator", size=3),
        Layout(name="remote", ratio=1)
    )

    layout["header"].update(
        Text(
            "DEVELOPER DASHBOARD",
            style=f"bold {VIOLET}",
            justify="center"
        )
    )

    layout["local"].update(local_panel)
    layout["remote"].update(remote_panel)

    layout["separator"].update(
        Group(*[
            Text(" │ ", style=DIVIDER)
            for _ in range(9)
        ])
    )

    layout["divider"].update(
        Rule(style=DIVIDER)
    )

    layout["calendar"].update(calendar_panel)

    return layout

# Main function  that runs the dashboard, collecting local repositories, fetching remote data, and rendering the dashboard layout
if __name__ == "__main__":

    from local_repositories import (
        get_desktop_path,
        collect_repositories
    )

    desktop = get_desktop_path()

    repositories, errors = collect_repositories(desktop)

    console = Console(width=56)

    console.print(
        render_local_panel(repositories, len(errors))
    )

    from github_api import get_contribution_calendar

    calendar = get_contribution_calendar()

    full_console = Console(width=115)

    full_console.print()
    full_console.print(
        render_contribution_calendar(calendar)
    )
