# Imports
from pathlib import Path
import subprocess
from datetime import datetime
from models import LocalRepository

# Retrieves the path to the Desktop directory, since I, Miguel, use it as the default location for my git repositories
def get_desktop_path() -> Path:
    result = subprocess.run(
        ["xdg-user-dir", "DESKTOP"],
        capture_output=True,
        text=True,
        check=True,
        timeout=5
    )

    return Path(result.stdout.strip())

# Discovers all git repositories in the specified directory by checking for the presence of a .git folder or file
def discover_repositories(directory: Path) -> list[Path]:
    repositories = []

    for entry in directory.iterdir():
        if entry.is_symlink() or not entry.is_dir():
            continue

        git_path = entry / ".git"

        if git_path.is_dir() or git_path.is_file():
            repositories.append(entry)

    return sorted(repositories)

# Collects information about a single git repository, including its status, branch, and last commit
def run_git(repository: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "--no-optional-locks", "-C", str(repository), *args],
        capture_output=True,
        text=True,
        check=True,
        timeout=10
    )

    return result.stdout

# Parses the output of git status to update the LocalRepository object with its current state
def parse_git_status(
    repository: LocalRepository,
    output: str
) -> None:

    for line in output.split("\n"):

        if line.startswith("# branch.head "):
            branch = line.removeprefix("# branch.head ")

            repository.branch = (
                None if branch == "(detached)" else branch
            )

        elif line.startswith("# branch.ab "):
            _, _, ahead, behind = line.split()

            repository.ahead = int(ahead)
            repository.behind = abs(int(behind))

        elif line.startswith(("1 ", "2 ")):
            xy = line.split(" ", 2)[1]

            if xy[0] != ".":
                repository.staged += 1

            if xy[1] != ".":
                repository.unstaged += 1

        elif line.startswith("? "):
            repository.untracked += 1

        elif line.startswith("u "):
            repository.conflicts += 1

# Gets the last commit from a git repository
def get_last_commit(repository: Path) -> tuple[str, datetime]:
    output = run_git(
        repository,
        "log",
        "-1",
        "--no-show-signature",
        "--format=%cI%n%s"
    )

    date, _, message = output.partition("\n")

    return (
        message.rstrip("\n"),
        datetime.fromisoformat(date)
    )

# Collects information about each git repository in the specified directory
def collect_repository(path: Path) -> LocalRepository:

    root = run_git(path, "rev-parse", "--show-toplevel")

    if Path(root.strip()).resolve() != path.resolve():
        raise ValueError("Invalid repository root")

    repository = LocalRepository(
        name=path.name,
        path=path
    )

    status = run_git(
        path,
        "status",
        "--porcelain=v2",
        "--branch",
        "--ahead-behind",
        "--untracked-files=all"
    )

    parse_git_status(repository, status)

    if "# branch.oid (initial)" not in status.split("\n"):
        (
            repository.last_commit,
            repository.last_commit_date
        ) = get_last_commit(path)

    return repository

# Collects information about all git repositories from the previous functions and returns a list of LocalRepository objects
def collect_repositories(
    directory: Path
) -> tuple[list[LocalRepository], dict[str, str]]:

    repositories = []
    errors = {}

    for path in discover_repositories(directory):

        try:
            repositories.append(
                collect_repository(path)
            )

        except (
            subprocess.SubprocessError,
            OSError,
            ValueError
        ) as error:
            errors[path.name] = str(error)

    return repositories, errors

# Main function to collect and display information about git repositories in the Desktop directory
if __name__ == "__main__":
    desktop = get_desktop_path()
    repositories, errors = collect_repositories(desktop)

    for repository in repositories:

        print(f"\nRepository: {repository.name}")
        print(f"Branch: {repository.branch}")
        print(f"Staged: {repository.staged}")
        print(f"Unstaged: {repository.unstaged}")
        print(f"Untracked: {repository.untracked}")
        print(f"Conflicts: {repository.conflicts}")
        print(f"Ahead: {repository.ahead}")
        print(f"Behind: {repository.behind}")
        print(f"Dirty: {repository.is_dirty}")
        print(f"Last commit: {repository.last_commit}")
        print(f"Date: {repository.last_commit_date}")

        print("-" * 50)

    for name, error in errors.items():
        print(f"Error collecting {name}: {error}")