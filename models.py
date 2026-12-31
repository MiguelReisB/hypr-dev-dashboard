# Special file to define data models for local and remote repositories, as well as contribution calendars and summaries
# Imports
from dataclasses import dataclass
from pathlib import Path
from datetime import datetime, date

# Model for a local git repository, including its name, path, branch, and various status indicators
@dataclass
class LocalRepository:
    name: str
    path: Path
    branch: str | None = None

    staged: int = 0
    unstaged: int = 0
    untracked: int = 0
    conflicts: int = 0

    ahead: int | None = None
    behind: int | None = None

    last_commit: str | None = None
    last_commit_date: datetime | None = None

    # Returns True if the repository has any changes, False otherwise
    @property
    def is_dirty(self) -> bool:
        return any((
            self.staged,
            self.unstaged,
            self.untracked,
            self.conflicts
        ))

# Model for a summary of local git repositories
@dataclass
class LocalSummary:
    total: int
    dirty: int
    untracked: int
    pending_push: int
    pending_pull: int
    upstream_known: int

# Model for a remote git repository, including its full name, privacy status, and whether it is archived or a fork
@dataclass
class RemoteRepository:
    full_name: str
    private: bool
    archived: bool
    fork: bool

# Model of a single day of contributions, including the date, count of contributions, level of activity, and weekday 
@dataclass
class ContributionDay:
    day: date
    count: int
    level: str
    weekday: int

# Model for the contribution calendar, which includes the total number of contributions and a list of weeks, each containing a list of ContributionDay objects
@dataclass
class ContributionCalendar:
    total: int
    weeks: list[list[ContributionDay]]

# Model for a summary of remote git repositories, including total counts of public, private, and archived repositories, as well as counts of open pull requests and assigned issues
@dataclass
class RemoteSummary:
    total: int
    public: int
    private: int
    archived: int
    open_prs: int
    assigned_issues: int

# Model for a single activity in a remote repository, including the repository name, description of the activity, and the date it was created
@dataclass
class RemoteActivity:
    repository: str
    description: str
    created_at: datetime