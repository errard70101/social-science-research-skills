# Global Rule Snippet

Agents only load a skill when they recognize that it applies, and an agent about
to save `notes.md` rarely stops to look for one. Add this short rule to each
agent's global instruction file so the skill is used every time:

| Agent | Global instruction file |
| --- | --- |
| Claude Code | `~/.claude/CLAUDE.md` |
| Codex | `~/.codex/AGENTS.md` |
| Antigravity / Gemini CLI | `~/.gemini/GEMINI.md` |

On Windows, `~` is the user profile folder (`%USERPROFILE%`).

```markdown
## Notes go to Obsidian

When you are about to write a note (findings, meeting notes, debugging lessons,
reading notes, decisions, or anything the user asks you to note down), use the
`obsidian-notes` skill and write it into the Obsidian vault. Do not create note
files in the working repository. Repository documentation such as README,
`docs/`, and CHANGELOG is not a note and stays in the repository.
```

The rule deliberately does not list note types. The vault's note policy decides
those, so the user can change them without editing three global files.
