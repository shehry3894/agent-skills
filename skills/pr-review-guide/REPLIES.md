# Handling replies

## Read them all

Fetch every thread on the PR's current head, including resolved and outdated ones, plus reviews and general comments. Check for new commits at the same time: the code may have changed since the reply was written.

For each new reply, give the user:

- Who wrote it, with a direct link, the file and the **current** line numbers. Outdated threads are collapsed on GitHub, so say how to find them.
- What it means, in one plain sentence.
- Which kind it is: **agrees**, **disagrees**, **explains** or **asks**.

Agrees: test the fix with [RECHECK.md](RECHECK.md). Explains: check that it gives a reason. "Same as the other service" says where a value came from, and the user may still need to know why it fits here.

## When someone disagrees

1. Find the one fact the disagreement rests on. Example: "Can a second request arrive while the first is running?"
2. Look for that fact in the code of every service involved. Say where you looked, and what you did and did not find.
3. Show the user the three positions, then what each answer leads to:

```text
Two orders sent together
├── What we said ....... the second order can get lost
├── The code now ....... orders-service sends both, one of them twice
└── What they say ...... the UI blocks a second order, so a simple send is enough

Can a second order arrive?
├── No  → they are right, use the simple send
└── Yes → keep the current code
```

4. Say which parts they are right about. When they are right, help the user agree gracefully.
5. When the fact is still unknown, draft a question. The user does not have to settle it.

## Tone

Write as a friendly colleague who wants to understand. Thank them for the useful part, ask one clear question, and give one concrete example.

| Stiff | Human |
| --- | --- |
| "This does not explain the rationale for the value." | "Thanks! That tells me where the value comes from. Do you know why it fits here?" |
| "No server-side check was found for concurrent requests." | "What happens if someone has two tabs open and sends from both?" |
| "This remains unresolved and must be addressed." | "I think this one is still open. I tried it on the latest commit and the order stays behind." |

Keep a reply to about four sentences. State only what the user knows or has tested, in the first person. Keep the docs link when the reply makes a technical claim.

## Draft, then post

Reply in the existing thread. Start a new comment only for a new problem, or when the old thread is resolved and the problem is back.

Show the exact text and where it goes. If the code or your view changes before posting, show the new version again. Post as described in step 6 of [SKILL.md](SKILL.md).
