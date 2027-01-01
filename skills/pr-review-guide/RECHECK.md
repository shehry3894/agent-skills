# Re-checking fixes and deciding on approval

## Re-check

1. Fetch the PR. List the commits since the SHA you last tested, and read their full diff. Look for changes nobody asked for, and for an earlier fix being undone.
2. Read every new comment, reply and review, including those in resolved and outdated threads.
3. Test each fix by running the new code. Repeat the original reproduction, then try the cases next to it.
4. Check each fix for a **side effect**, above all a fix the user suggested. Example: "reject unknown keys" can move the error to a place where nothing handles it.
5. Run the full test suite, and the database tests when the PR changes a schema or query. Read the log of each failing CI check.
6. Check that companion PRs still match, and that changes this PR waits for exist.

Report one row per comment, using these results:

| Result | Meaning |
| --- | --- |
| Fixed | You ran it, and the problem is gone |
| Looks fixed | You read it, and say why you could not run it |
| Not fixed | The problem still happens, whatever the thread says |
| Waiting | It depends on another person or PR |

Done when: every comment by the user has a result, and every new commit has been read.

## Should I approve?

Start with the answer: **approve** or **not yet**. Then list only what blocks it.

- **Blocks**: a broken main flow, a security problem, data loss, a missing change in another service, or an open question whose answer could be one of these.
- **Follow-up**: rare cases, wording, speed without a measured problem.

Separate "ready from your side" from "can be merged". Merging may also need more approvals, green CI or a deploy order.

Approve only when the user says so. Confirm the head is still the SHA you tested, then pin the approval to it:

```bash
gh api repos/OWNER/REPO/pulls/N/reviews --method POST -f commit_id=TESTED_SHA -f event=APPROVE --jq .html_url
```

Send the user the approval link and what is still left before merging.

If the user has already approved and you then find a problem, say so at once, and say whether you would keep the approval.
