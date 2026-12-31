# Imports
from models import LocalRepository, LocalSummary
from models import RemoteRepository, RemoteSummary

# Summarize the local repositories
def summarize_repositories(
    repositories: list[LocalRepository]
) -> LocalSummary:

    return LocalSummary(
        total=len(repositories),

        dirty=sum(
            repo.is_dirty for repo in repositories
        ),

        untracked=sum(
            repo.untracked for repo in repositories
        ),

        pending_push=sum(
            repo.ahead is not None and repo.ahead > 0
            for repo in repositories
        ),

        pending_pull=sum(
            repo.behind is not None and repo.behind > 0
            for repo in repositories
        ),

        upstream_known=sum(
            repo.ahead is not None and repo.behind is not None
            for repo in repositories
        )
    )

# Retrieves the recent commits from the local repositories
def get_recent_commits(
    repositories: list[LocalRepository],
    limit: int = 2
) -> list[LocalRepository]:

    valid = [
        repo for repo in repositories
        if repo.last_commit_date is not None
    ]

    return sorted(
        valid,
        key=lambda repo: repo.last_commit_date,
        reverse=True
    )[:limit]

def summarize_remote_repositories(
    repositories: list[RemoteRepository],
    open_prs: int,
    assigned_issues: int
) -> RemoteSummary:

    return RemoteSummary(
        total=len(repositories),

        public=sum(
            not repo.private for repo in repositories
        ),

        private=sum(
            repo.private for repo in repositories
        ),

        archived=sum(
            repo.archived for repo in repositories
        ),

        open_prs=open_prs,
        assigned_issues=assigned_issues
    )