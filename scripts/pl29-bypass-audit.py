#!/usr/bin/env python3
"""PL-29 s6.5 / s7 / s8 Protected-Branch & Admin Bypass Audit Script."""
import argparse
import datetime
import json
import os
import sys
import urllib.request

API = "https://api.github.com"


def gh_get(path: str, token: str):
    req = urllib.request.Request(
        f"{API}/{path.lstrip('/')}",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "tinvex-pl29-bypass-audit/1.0",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def audit_repo(owner: str, repo_info: dict, token: str, lookback_days: int):
    name = repo_info["name"]
    if repo_info.get("archived"):
        return {
            "repository": name,
            "archived": True,
            "default_branch": repo_info.get("default_branch"),
            "merged_prs_checked": 0,
            "bypass_or_unreviewed_merges": [],
        }
    default_branch = repo_info["default_branch"]
    cutoff = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=lookback_days)).isoformat()
    prs = gh_get(f"repos/{owner}/{name}/pulls?state=closed&base={default_branch}&per_page=30", token)
    findings = []
    merged_checked = 0
    for pr in prs:
        merged_at = pr.get("merged_at")
        if not merged_at or merged_at < cutoff:
            continue
        merged_checked += 1
        pr_num = pr["number"]
        author = (pr.get("user") or {}).get("login")
        reviews = gh_get(f"repos/{owner}/{name}/pulls/{pr_num}/reviews", token)
        independent_approvals = [
            r["user"]["login"]
            for r in reviews
            if r.get("state") == "APPROVED" and (r.get("user") or {}).get("login") != author
        ]
        if not independent_approvals:
            findings.append({
                "pr_number": pr_num,
                "title": pr["title"],
                "author": author,
                "merged_at": merged_at,
                "html_url": pr["html_url"],
                "independent_approvals": independent_approvals,
                "audit_classification": "ADMIN_BYPASS_OR_PRE_TEAM_SOLO_MERGE_REQUIRES_REGISTER_RECONCILIATION",
            })
    return {
        "repository": name,
        "archived": False,
        "default_branch": default_branch,
        "merged_prs_checked": merged_checked,
        "bypass_or_unreviewed_merges": findings,
    }


def main():
    parser = argparse.ArgumentParser(description="PL-29 Protected-Branch & Admin Bypass Audit")
    parser.add_argument("--org", default="tinvex-io")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--repo", default=None)
    parser.add_argument("--out", default="pl29-governance-audit-report.json")
    parser.add_argument("--summary-md", default=None)
    args = parser.parse_args()

    token = os.environ.get("GH_AUDIT_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        print("ERROR: Set GH_AUDIT_TOKEN or GITHUB_TOKEN", file=sys.stderr)
        sys.exit(2)

    if args.repo:
        repos = [gh_get(f"repos/{args.org}/{args.repo}", token)]
    else:
        repos = gh_get(f"orgs/{args.org}/repos?per_page=100", token)

    results = [audit_repo(args.org, r, token, args.days) for r in repos]
    report = {
        "policy_reference": "TNVX-POL-CHG-001 (PL-29 s6.4, s6.5, s7, s8)",
        "generated_at_utc": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "organization": args.org,
        "lookback_days": args.days,
        "repositories_audited": len(results),
        "total_flagged_merges": sum(len(r["bypass_or_unreviewed_merges"]) for r in results),
        "results": results,
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    if args.summary_md:
        lines = [
            "## PL-29 Protected-Branch & Admin Bypass Audit",
            f"- **Generated (UTC):** `{report['generated_at_utc']}`",
            f"- **Repositories Audited:** `{report['repositories_audited']}`",
            f"- **Flagged Admin-Bypass / Unreviewed Merges ({args.days}d):** `{report['total_flagged_merges']}`",
            "",
            "| Repository | Default Branch | Merged PRs Checked | Flagged Merges |",
            "|---|---|---|---|",
        ]
        for item in results:
            status = "Archived" if item.get("archived") else str(item["merged_prs_checked"])
            lines.append(
                f"| `{item['repository']}` | `{item['default_branch']}` | {status} | {len(item['bypass_or_unreviewed_merges'])} |"
            )
        with open(args.summary_md, "a", encoding="utf-8") as sf:
            sf.write("\n".join(lines) + "\n")

    print(f"Wrote {args.out}: audited {len(results)} repo(s), flagged {report['total_flagged_merges']} merge(s).")


if __name__ == "__main__":
    main()
