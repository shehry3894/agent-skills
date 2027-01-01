#!/usr/bin/env python3
"""Check PR review comments and replies and, with --post, publish them.

Dry run by default. Needs an authenticated GitHub CLI (gh).

The comments file is a JSON list. Each item is one of:
  {"path": ..., "start_line": ..., "line": ..., "body": ...}   new comment
  {"reply_to": COMMENT_ID, "body": ...}                        reply in a thread

New comments go out as one review, then the replies one by one.
API: https://docs.github.com/en/rest/pulls/reviews#create-a-review-for-a-pull-request
     https://docs.github.com/en/rest/pulls/comments#create-a-reply-for-a-review-comment
"""

import argparse
import json
import re
import subprocess
import sys

HUNK = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
THREADS = """
query($owner: String!, $repo: String!, $number: Int!, $endCursor: String) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      reviewThreads(first: 100, after: $endCursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          isResolved path line startLine
          comments(first: 100) {
            nodes { databaseId url createdAt author { login } }
          }
        }
      }
    }
  }
}
"""


def gh(*args, stdin=None):
    done = subprocess.run(
        ["gh", "api", *args], input=stdin, capture_output=True, text=True, check=False
    )
    if done.returncode:
        sys.exit(f"gh api failed: {done.stderr.strip() or done.stdout.strip()}")
    return json.loads(done.stdout)


def gh_list(path):
    return [item for page in gh(path, "--paginate", "--slurp") for item in page]


def post(path, payload):
    return gh(path, "--method", "POST", "--input", "-", stdin=json.dumps(payload))


def review_threads(repo, number):
    owner, name = repo.split("/")
    variables = ["-f", f"owner={owner}", "-f", f"repo={name}", "-F", f"number={number}"]
    pages = gh(
        "graphql", "--paginate", "--slurp", "-f", f"query={THREADS}", *variables
    )
    threads = []
    for page in pages:
        pull = page["data"]["repository"]["pullRequest"]
        threads += pull["reviewThreads"]["nodes"]
    return threads


def hunk_lines(patch):
    """The new-side line numbers of each hunk."""
    hunks, current = [], 0
    for row in patch.split("\n"):
        match = HUNK.match(row)
        if match:
            current = int(match[1])
            hunks.append(set())
        elif hunks and row[:1] in (" ", "+"):
            hunks[-1].add(current)
            current += 1
    return hunks


def authors(thread):
    nodes = thread["comments"]["nodes"]
    return [(node["author"] or {}).get("login", "ghost") for node in nodes]


def check_comment(item, patches, threads, login):
    """The problems that would stop this new comment from being posted."""
    path, line = item.get("path"), item.get("line")
    start = item.get("start_line") or line
    if not path or not isinstance(line, int):
        return ["needs path and line, or reply_to"]
    if not isinstance(start, int) or start > line:
        return ["start_line must be a number no greater than line"]
    if path not in patches:
        return ["file is not in this PR"]
    problems = []
    if patches[path] is None:
        problems.append("GitHub gives no diff for this file")
    elif not any({start, line} <= hunk for hunk in hunk_lines(patches[path])):
        problems.append("lines are not inside one hunk of the diff")
    for thread in threads:
        end = thread["line"]
        if thread["isResolved"] or thread["path"] != path or not end:
            continue
        overlaps = (thread["startLine"] or end) <= line and end >= start
        if overlaps and login in authors(thread):
            url = thread["comments"]["nodes"][0]["url"]
            problems.append(f"you have an open thread here, reply to it: {url}")
    return problems


def find_thread(threads, comment_id):
    for thread in threads:
        if comment_id in [node["databaseId"] for node in thread["comments"]["nodes"]]:
            return thread
    return None


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("repo", help="OWNER/REPO")
    parser.add_argument("number", type=int)
    parser.add_argument("comments", help="JSON file with comments and replies")
    parser.add_argument("--sha", required=True, help="head commit that was reviewed")
    parser.add_argument("--post", action="store_true", help="publish them")
    args = parser.parse_args()

    with open(args.comments, encoding="utf-8") as file:
        items = json.load(file)
    if not isinstance(items, list) or not items:
        sys.exit("The comments file must hold a non-empty JSON list")

    base = f"repos/{args.repo}/pulls/{args.number}"
    head = gh(base)["head"]["sha"]
    if len(args.sha) < 7 or not head.startswith(args.sha):
        sys.exit(f"PR has moved: reviewed {args.sha}, head is now {head}")

    login = gh("user")["login"]
    patches = {f["filename"]: f.get("patch") for f in gh_list(f"{base}/files")}
    threads = review_threads(args.repo, args.number)

    failed, comments, replies = False, [], []
    for number, item in enumerate(items, 1):
        body = (item.get("body") or "").strip()
        problems = [] if body else ["needs a body"]
        note = ""
        if "reply_to" in item:
            where = f"reply to {item['reply_to']}"
            thread = find_thread(threads, item["reply_to"])
            if thread is None:
                problems.append("no such comment on this PR")
            else:
                nodes = thread["comments"]["nodes"]
                # GitHub only accepts the thread's first comment as the target
                replies.append((nodes[0]["databaseId"], body))
                where += f" in {thread['path']}"
                state = ", resolved" if thread["isResolved"] else ""
                last = f"{authors(thread)[-1]} {nodes[-1]['createdAt']}"
                note = f" (latest message: {last}{state})"
        else:
            start, line = item.get("start_line"), item.get("line")
            where = f"{item.get('path')}:{start or line}-{line}"
            problems += check_comment(item, patches, threads, login)
            comment = {"path": item.get("path"), "line": line, "body": body}
            comment["side"] = "RIGHT"
            if start and start != line:
                comment.update(start_line=start, start_side="RIGHT")
            comments.append(comment)
        failed = failed or bool(problems)
        print(f"{number}. {where}: {'; '.join(problems) or 'ok'}{note}")

    if failed:
        sys.exit("Nothing posted: fix the problems above")
    if not args.post:
        print(f"Dry run for {login}: all ok, nothing posted")
        return

    if comments:
        payload = {"commit_id": head, "event": "COMMENT", "comments": comments}
        review = post(f"{base}/reviews", payload)
        posted = gh_list(f"{base}/reviews/{review['id']}/comments")
        done = f"{len(posted)} of {len(comments)}"
        print(f"Posted {done} comments: {review['html_url']}", flush=True)
    for target, body in replies:
        reply = post(f"{base}/comments/{target}/replies", {"body": body})
        print(f"Posted reply: {reply['html_url']}", flush=True)


if __name__ == "__main__":
    main()
