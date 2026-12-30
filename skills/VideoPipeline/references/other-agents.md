# Running outside Claude (Codex, Antigravity, other agents)

The stages, gates and house standard are the same. Only the way you act differs.

| This skill says | Do |
|---|---|
| Dialog, choice dialog | Ask in chat as a numbered list and end your turn. Never pick for the user. |
| Built-in browser, `preview_start`, Claude in Chrome | Use your own browser tool to open the page for the user, else give the links. |
| Invoke a skill with the Skill tool | If that engine skill is installed, open its `SKILL.md` and follow it; else use the engine playbook here. |
| Subagent | Use one if you have it, else do the work yourself. Never skip a check. |
| Edit and Write | Your file editing tools. |
| `<skill folder>` | The folder that holds this skill's `SKILL.md`. |

- Run the gates with Python 3 and FFmpeg: `python "<skill folder>/scripts/gate.py" "<project>/work/<slug>"`. On macOS or Linux the command may be `python3`.
- You must be able to look at images for the preview and QA checks. If you cannot, say so and ask the user to check the contact sheets.
- A gate pass is never replaced by your own judgement.
