"""Read public profile data from GitHub GraphQL. Never include private repositories."""
import json
import os
from urllib.request import Request, urlopen

QUERY = """
query Profile($after: String) {
  user(login: "NRanjan-17") {
    followers { totalCount }
    repositoriesContributedTo(privacy: PUBLIC, contributionTypes: [COMMIT, PULL_REQUEST, ISSUE, REPOSITORY]) { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions }
    }
    repositories(first: 100, after: $after, privacy: PUBLIC, ownerAffiliations: [OWNER]) {
      totalCount
      nodes { isFork stargazerCount }
      pageInfo { hasNextPage endCursor }
    }
  }
}
"""


def fetch():
    cursor = None
    stars = 0
    while True:
        req = Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": QUERY, "variables": {"after": cursor}}).encode(),
            headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                     "Content-Type": "application/json"},
        )
        with urlopen(req, timeout=30) as response:
            payload = json.load(response)
        if payload.get("errors"):
            raise ValueError([e["message"] for e in payload["errors"]])
        user = payload["data"]["user"]
        repos = user["repositories"]
        stars += sum(r["stargazerCount"] for r in repos["nodes"] if not r["isFork"])
        if not repos["pageInfo"]["hasNextPage"]:
            break
        cursor = repos["pageInfo"]["endCursor"]
    activity = user["contributionsCollection"]
    return dict(repos=repos["totalCount"], stars=stars, followers=user["followers"]["totalCount"],
                contributed=user["repositoriesContributedTo"]["totalCount"],
                commits=activity["totalCommitContributions"],
                contributions=activity["contributionCalendar"]["totalContributions"])
