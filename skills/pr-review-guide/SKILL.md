---
name: pr-review-guide
description: Guide the user through reviewing someone else's pull request, from understanding it to approving it. Use when the user shares a PR and asks to review or explain it, wants review comments or replies drafted or posted, asks what the author or others replied, says the comments are fixed, or asks whether to approve.
---

# PR Review Guide

The user is the reviewer; you are their guide. Success is the user understanding the change and posting comments they can defend.

Match the request to a branch, and apply [Every answer](#every-answer) to all of them:

- **New PR**: steps 1 to 6.
- **Question about the PR, a comment or a tool it uses**: [Answering questions](#answering-questions).
- **New replies, or how to respond**: [REPLIES.md](REPLIES.md).
- **"It's fixed", "check again", "should I approve?"**: [RECHECK.md](RECHECK.md).
- **"Post it"**: step 6.

## Every answer

**Current**: fetch the PR's head, threads and CI first. The author may have pushed, and the user may have edited or deleted comments.

**Plain**: lead with the answer in one sentence. Use everyday words, short sentences and one analogy per hard idea. When the user is lost, say less: one idea, one example.

**Located**: give the file, exact line numbers and a short snippet for everything you discuss, and a direct link for every comment.

**Drawn**: show the **complete nested tree**, from the user's action to the reply they get. Name the service that owns each level, with its file, line and limits. Then show each outcome that behaves differently. A recommendation gets its own tree of the recommended design.

```text
USER places an order and waits
└── SHOP-API: orders.py, line 40, waits up to 30s
    └── ORDER-WORKER: runs the steps
        ├── 1. Reserve stock ... stock-service, 10s per try
        └── 2. Take payment .... payment-service, 10s per try

A. Both work .............. user gets 200 ✅
B. Payment keeps failing .. stock is released, user gets an error ✅
C. 30s run out ............ stock stays reserved, user gets an error ❌
```

**Proven**: say what you ran and what you only read. Open the official docs before making a technical claim or suggestion, and link the exact section. When asked what the standard is, compare several primary sources, and say so when no single standard exists.

**Honest**: when an earlier answer or comment was wrong, say so first and give the corrected text.

## 1. Pin the PR

Check the PR out (use the `checkout_pr_session` tool when available, else a worktree). If there is no local clone, clone it beside the user's other repos and say so. Leave uncommitted work untouched.

Record the **pinned** head SHA, base branch, author, size, description, commits, CI result and every review thread. Diff from the merge base.

Done when: the checkout matches the pinned SHA, and each failing CI check has a cause read from its log.

## 2. Understand the system, then the change

Answer these from code before writing anything:

- Why does this repo exist, and who calls it?
- What did the code do before, and what does it do now?
- Which other repos does it touch? Read their side of each contract: API, arguments, proto, queue, topic, database. Compare both sides field by field. For a companion PR, read both and work out the deploy order.
- What does the PR do that its description leaves out?
- What does it rely on that is not built yet?

Read `AGENTS.md`, `CONTRIBUTING.md` and similar: a broken house rule is a finding.

Done when: every changed non-generated file is accounted for, and one realistic request can be traced end to end by file and function.

## 3. Find problems and prove them

Run the existing tests, then try to **reproduce** each suspected problem by running the pinned code. Use throwaway containers, ports and folders, with stand-ins for outside services, and remove them afterwards. The user's own databases and containers are off limits.

Question every configured value, such as a timeout, limit or retry count:

- Why this value? "Copied from another service" is a source, not a reason.
- Is it within the tool's documented default and maximum?
- Do the limits inside it fit? Add up the steps and their retries.
- What happens when it is reached: does cleanup run, and what does the user see?
- Which service should own it?

For each finding:

- **Evidence**: label it *reproduced* (with the observed output) or *from reading the code*.
- **Official docs**: check the claim against the docs of the installed version.
- **Existing threads**: compare with all of them. "Resolved" is a label, so check the code. If the problem remains, say so. If an open thread covers it, skip it.
- **Side effect of your fix**: work out what the suggested fix would break, and put the trade-off in the comment.

Rank the findings. Keep at most five main ones; the rest become short "smaller points".

Done when: every finding has an evidence label, a thread check, and a docs link where a library or tool is involved.

## 4. Build the page

Build it for a large PR, or a repo the user has not reviewed before. For a small PR in a familiar repo, explain it in chat and offer the page.

Copy [template.html](template.html) to `~/pr-explainers/YYYY-MM-DD-explanation-pr<N>-<slug>.html` and replace every `{{...}}`. Its comments show how to use each part.

- **Background**: a collapsed beginner section, then only the facts this change depends on.
- **Intuition**: one idea per change, each with a diagram carrying example data. Mark unbuilt parts with the `later` class.
- **Code**: a reading order. Name the files to skip. Use real snippets with file paths.
- **Quiz**: five questions that need real understanding, with the correct answers in varied positions.
- **Findings**: inside the closed `<details>`, followed by the comments to paste. The rest of the page may point at a risky line, but leaves the finding itself for the user to spot.

Serve it, because the VS Code browser blocks local files outside trusted folders. Reuse the server if port 18765 already serves that folder:

```bash
python3 -m http.server 18765 --bind 127.0.0.1 --directory ~/pr-explainers
```

Open the page and check it at phone and desktop width.

Done when: no `{{` is left, nothing scrolls sideways, all five quiz answers mark correctly, and the page is open for the user.

## 5. Hand over

Reply briefly with the page link, what the PR does in up to five points, test and CI results, and the **number** of findings with their severity. Keep their content hidden, and ask the user to write down their own concerns first. When they reply, compare the two lists.

## 6. Comments

Each comment is friendly, short and complete on its own, in the tone of [REPLIES.md](REPLIES.md#tone):

> What happens, in one plain sentence, with an example. Why it matters. Could we do X? [Official docs](link)

- Cover the **full statement or block** (`start_line` to `line`), so GitHub shows the context.
- One topic per comment. Ask a question when the intent is unclear.
- Put it on the PR and lines where the fix belongs, even when you found it from another PR.

Show the user the path, line range and exact text. Post only what they approve, when they say so. Write it to a JSON file: new comments as `{"path", "start_line", "line", "body"}` (leave out `start_line` for a single line), and thread replies as `{"reply_to", "body"}` with the comment's numeric ID. Run the script without `--post` first; that is a dry run:

```bash
python3 <skill-dir>/scripts/post_review.py OWNER/REPO N comments.json --sha PINNED_SHA --post
```

The script stops if the PR has moved, a range is outside the diff, or the user has an open thread there. When the PR has moved, read the new commits and re-check the text and lines before trying again. For a reply, the dry run shows the thread's latest message: read it first if it is new to you.

Done when: the script reports everything posted, and the user has each link.

## Answering questions

Explain one thing at a time, following [Every answer](#every-answer). When the user wants certainty about how a tool behaves, run a small local test with short values, and show the real result.

If they restate it in their own words, say which part is right and which needs fixing.

When the explanation changes a drafted or posted comment, show the corrected text and where it goes.
