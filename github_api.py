# Imports
import subprocess
import json
from typing import Any
from models import RemoteRepository
from datetime import datetime, date
from models import ContributionCalendar, ContributionDay
from models import RemoteActivity

# GraphQL query 
CONTRIBUTION_QUERY = """
query {
    viewer {
        contributionsCollection {
            contributionCalendar {
                totalContributions
                weeks {
                    contributionDays {
                        date
                        contributionCount
                        contributionLevel
                        weekday
                    }
                }
            }
        }
    }
}
"""

# Event types mapping
EVENT_TYPES = {
    "PushEvent": "Push",
    "PullRequestEvent": "Pull request",
    "IssuesEvent": "Issue",
    "CreateEvent": "Created",
    "ReleaseEvent": "Release",
    "ForkEvent": "Fork",
    "IssueCommentEvent": "Comment"
}

# Functions to interact with GitHub API -------------------
# Fetchs the contribution calendar
def get_contribution_calendar() -> ContributionCalendar:

    response = run_github_api(
        "graphql",
        "-f", f"query={CONTRIBUTION_QUERY}"
    )

    if response.get("errors"):
        raise ValueError("GitHub GraphQL query failed")

    calendar = response["data"]["viewer"][
        "contributionsCollection"
    ]["contributionCalendar"]

    weeks = []

    for week in calendar["weeks"]:

        days = []

        for day in week["contributionDays"]:

            days.append(
                ContributionDay(
                    day=date.fromisoformat(day["date"]),
                    count=day["contributionCount"],
                    level=day["contributionLevel"],
                    weekday=day["weekday"]
                )
            )

        weeks.append(days)

    return ContributionCalendar(
        total=calendar["totalContributions"],
        weeks=weeks
    )

# Runs a GitHub API (using gh)
def run_github_api(endpoint: str, *args: str) -> Any:

    result = subprocess.run(
        [
            "gh",
            "api",
            "--hostname",
            "github.com",
            endpoint,
            *args
        ],
        capture_output=True,
        text=True,
        check=True,
        timeout=30
    )

    return json.loads(result.stdout)

# Retrieves the list of remote repositories
def get_remote_repositories() -> list[RemoteRepository]:

    pages = run_github_api(
        "user/repos?affiliation=owner&per_page=100",
        "--paginate",
        "--slurp"
    )

    repositories = []

    for page in pages:
        for item in page:

            repository = RemoteRepository(
                full_name=item["full_name"],
                private=item["private"],
                archived=item["archived"],
                fork=item["fork"]
            )

            repositories.append(repository)

    return repositories

# Retrieves the username
def get_authenticated_username() -> str:
    data = run_github_api("user")

    return data["login"]

# Retrieves the count of search results for a given query
def search_count(query: str) -> int:

    data = run_github_api(
        "search/issues",
        "--method", "GET",
        "-f", f"q={query}",
        "-F", "per_page=1"
    )

    if data["incomplete_results"]:
        raise ValueError("Incomplete GitHub search results")

    return data["total_count"]

# Retrieves the count of open pull requests 
def get_open_pull_requests(username: str) -> int:
    return search_count(
        f"is:pr is:open user:{username}"
    )

# Retrieves the count of assigned issues
def get_assigned_issues(username: str) -> int:
    return search_count(
        f"is:issue is:open assignee:{username} user:{username}"
    )

# Retrieves the recent activity 
def get_recent_activity(
    username: str,
    limit: int = 2
) -> list[RemoteActivity]:

    events = run_github_api(
        f"users/{username}/events?per_page=100" # 100 per page
    )

    activity = []

    for event in events:

        event_type = event["type"]

        if event_type not in EVENT_TYPES:
            continue

        repository = event["repo"]["name"]

        owner, name = repository.split("/", 1)

        if owner.lower() != username.lower():
            continue

        description = EVENT_TYPES[event_type]

        action = event["payload"].get("action")

        if action:
            description = f"{description}: {action}"

        activity.append(
            RemoteActivity(
                repository=name,
                description=description,
                created_at=datetime.fromisoformat(
                    event["created_at"]
                )
            )
        )

    return sorted(
        activity,
        key=lambda event: event.created_at,
        reverse=True
    )[:limit]

# Main execution block
if __name__ == "__main__":

    repositories = get_remote_repositories()

    print(f"Total: {len(repositories)}")

    print(
        f"Public: {sum(not repo.private for repo in repositories)}"
    )

    print(
        f"Private: {sum(repo.private for repo in repositories)}"
    )

    print(
        f"Archived: {sum(repo.archived for repo in repositories)}"
    )

    print(
        f"Forks: {sum(repo.fork for repo in repositories)}"
    )

    calendar = get_contribution_calendar()

    print(f"\nContributions: {calendar.total}")
    print(f"Weeks: {len(calendar.weeks)}")

    days = [
        day
        for week in calendar.weeks
        for day in week
    ]

    print(f"Days: {len(days)}")

    if days:
        print(f"First day: {days[0]}")
        print(f"Last day: {days[-1]}")