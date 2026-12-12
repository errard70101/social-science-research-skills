---
name: obsidian-notes
description: Write notes into the user's Obsidian vault instead of saving Markdown files in the working repository. Use whenever you are about to record something worth keeping outside the code, such as meeting notes, research or analysis findings, debugging lessons, reading notes, decisions, or a write-up the user asks you to "note down", "記下來", or "寫成筆記". Finds the vault on macOS, Linux, or Windows, follows the note policy stored in the vault to choose note type, folder, template, and whether to confirm first, then creates a new note and reports its path. Not for repository documentation such as README, docs/, or CHANGELOG.
metadata:
  capabilities: [note-taking]
---

# Obsidian Notes

Notes belong in the user's Obsidian vault, not in the repository you are working
in. The vault holds the rules; this skill holds the procedure. Read the vault's
rules every time, because the user edits them.

Before running a bundled script, locate this skill directory and assign its absolute path to `SKILL_DIR`.

## Workflow

1. **Decide whether this is a note.** Repository documentation that evolves
   with the code (README, `docs/`, CHANGELOG, contributor guides) stays in the
   repository. Everything the user wants to keep as knowledge, records, or
   findings is a note. The vault policy's exclusion list is authoritative when it
   exists.
2. **Locate the vault.** On macOS or Linux:

   ```bash
   sh "$SKILL_DIR/scripts/find-vault.sh"
   ```

   On Windows:

   ```powershell
   powershell -NoProfile -ExecutionPolicy Bypass -File "$SKILL_DIR/scripts/find-vault.ps1"
   ```

   The script prints the vault path on stdout and exits non-zero when it cannot
   decide. On failure, show the user its stderr and ask for the vault path. Do
   not guess a path, and never fall back to writing the note in the repository.
   `references/setup.md` explains the per-machine settings.
3. **Read the vault rules.** Read `<vault>/AGENTS.md`, then the note policy at
   `<vault>/99 System/Agent Note Policy.md`. `AGENTS.md` wins any conflict. If
   the policy file is missing, write a fleeting note in `01 Fleeting/` with the
   fleeting template and confirmation `ask`, and tell the user the policy can be
   created from
   `references/note-policy-template.md`. Do not create the policy yourself
   unless the user approves.
4. **Classify.** Pick the note type whose "什麼時候用" description fits best.
   For a type marked `需要專案：是`, resolve `{project}` with the policy's
   project map, keyed by the current repository's folder name; otherwise look
   for a matching folder under `05 Projects/`. Never guess a project. When the
   type is unclear, or a type needs a project that cannot be resolved, switch
   to the whole type named by `判斷不出來時用`: its folder, template, and
   confirmation setting together, never just its folder.
5. **Compose the note.**
   - Use the type's template when the policy names one, filling `{{title}}` and
     `{{date}}`. Follow the frontmatter schema in `AGENTS.md`.
   - Before writing, check that every frontmatter field `AGENTS.md` requires for
     the note's `type` is filled with a true value, and that the `type` matches
     the destination folder. If a required value is unknown (for example an
     experiment's `run_id`), do not invent it: switch to the fallback type and
     compose again with its template.
   - Add the provenance fields the policy lists. By default these are
     `source_repo` (the working repository's absolute path, or omitted outside a
     repository), `agent` (for example `claude-code`, `codex`, `agy`), and
     `machine` (`hostname -s` on macOS or Linux, `$env:COMPUTERNAME` on
     Windows).
   - Write distilled conclusions, not a transcript of the conversation.
   - Link with `[[WikiLink]]` only to notes you have confirmed exist.
   - Never write secrets, credentials, tokens, student names, grades, or other
     personal data about third parties. The vault is synced through git and may
     be committed automatically within minutes.
6. **Name the file safely for macOS, Linux, and Windows.**
   - Base the name on the note title.
   - Remove `\ / : * ? " < > |` and also `# ^ [ ]`, which break Obsidian links.
   - Remove trailing spaces and periods.
   - Avoid the Windows reserved names `CON`, `PRN`, `AUX`, `NUL`, `COM1` to
     `COM9`, and `LPT1` to `LPT9`.
   - Keep the name within 100 characters.
   - If the file exists, append ` 2`, ` 3`, and so on. Never overwrite.
7. **Decide whether to confirm**, only now that the final type, destination
   path, and draft are fixed. The first rule that applies wins:
   1. An explicit instruction from the user in this conversation, such as
      "直接寫" or "先給我看".
   2. The final note type's `寫入前確認` value.
   3. The policy's `預設確認` value.
   4. `ask`.

   For `ask`, show the target path, note type, the reason for that choice, and
   the full draft, then wait for approval. For `auto`, write and report. If the
   type, destination, or content changes after approval for any reason other
   than an edit the user asked for, decide again and ask again when required.
8. **Write the file** with your ordinary file tools, as UTF-8 with LF line
   endings. You may create subfolders inside existing top-level folders. Never
   create a new top-level folder, and never write to `09 Agent Memory/`, which
   belongs to the memory pipeline.
9. **Report** the note's path relative to the vault, its type, a one-line reason
   for the placement, and an `obsidian://open?vault=<vault name>&file=<path>`
   link with both the vault name and the path URL-encoded and the path
   without `.md`. Offer to move it if the placement is wrong.

## Existing notes

Only change an existing note when the user asks or when the policy names an
existing note as the destination; in both cases confirm first, regardless of
the confirmation setting. Prefer appending over rewriting. Never delete, move,
or rename notes without explicit approval.

## Obsidian CLI

The official `obsidian` CLI is optional. When it is available you may use
read-only commands to find related notes: `search`, `search:context`, `read`,
`files`, `folders`, `tags`, `properties`, `backlinks`, `links`, `vault`, and
`vaults`. Do not use `delete`, `move`, `rename`, `create` with `overwrite`,
`history:restore`, `command`, `restart`, `reload`, or any `plugin:`, `theme:`,
or `snippet:` command.

## When writing fails

If the write is blocked by a sandbox or permission prompt, stop and tell the
user. Point them to the write-access section of `references/setup.md`. Do not
retry through another tool, and do not save the note in the repository instead.
