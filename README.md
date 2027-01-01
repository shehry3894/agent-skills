# agent-skills

My personal collection of agent skills for GitHub Copilot and Claude.

| Skill | What it does |
| --- | --- |
| [pr-review-guide](skills/pr-review-guide/SKILL.md) | Guides you through reviewing someone else's pull request: understand it, comment, handle replies, re-check fixes and approve. Needs the [GitHub CLI](https://cli.github.com) and Python 3.9+. |

## Install

```bash
npx skills add shehry3894/agent-skills --skill pr-review-guide
```

Then, in your agent:

```text
/pr-review-guide <PR link>
```

## Credits

The explainer page in `pr-review-guide` is inspired by the `explain-diff-html` skill from [adamtait/dotfiles](https://github.com/adamtait/dotfiles).

## License

[MIT](LICENSE)
