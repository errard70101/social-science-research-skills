# Per-Machine Setup

Do these steps once on every computer. Paths differ between machines, so none of
them belong in the skill itself.

## 1. Install the skill

From a clone of this repository:

```bash
python scripts/install.py --skill obsidian-notes --link
```

`--link` creates symlinks, so `git pull` updates every agent at once. On Windows,
creating symlinks needs Developer Mode or an elevated shell; without it, omit
`--link` and rerun the installer after each update.

## 2. Let the skill find the vault

The skill looks for a vault named `obsidian-vault` in Obsidian's registry, so
usually nothing is needed. The registry is read from
`~/Library/Application Support/obsidian/obsidian.json` on macOS, from
`${XDG_CONFIG_HOME:-~/.config}/obsidian/obsidian.json` on Linux, or from
`~/.var/app/md.obsidian.Obsidian/config/obsidian/obsidian.json` for the Linux
Flatpak. Set one of these only when that fails:

- `OBSIDIAN_VAULT`: the vault's absolute path. Overrides everything else.
- `OBSIDIAN_VAULT_NAME`: the vault folder's name, if it is not `obsidian-vault`.

macOS (add to `~/.zshenv`, which every shell reads, not only interactive ones):

```bash
export OBSIDIAN_VAULT="$HOME/Documents/GitHub/obsidian-vault"
```

Linux (add to the file your login shell reads: `~/.bash_profile` or
`~/.profile` for bash, `~/.zshenv` for zsh; then log out and back in, or open a
new login shell):

```bash
export OBSIDIAN_VAULT="$HOME/Documents/GitHub/obsidian-vault"
```

Windows (PowerShell, user-level, takes effect in new terminals):

```powershell
setx OBSIDIAN_VAULT "$env:USERPROFILE\Documents\GitHub\obsidian-vault"
```

Check the result:

```bash
sh skills/obsidian-notes/scripts/find-vault.sh
```

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File skills\obsidian-notes\scripts\find-vault.ps1
```

## 3. Optional: enable the Obsidian CLI

In Obsidian, open Settings, General, Advanced, and turn on the command line
interface. The skill uses it only as a last-resort vault lookup and for
read-only searches. It works only while Obsidian is running.

## 4. Give each agent write access to the vault

The vault lives outside the working repository, so sandboxes block writes to it
by default. Use the vault's absolute path on this machine.

- **Claude Code**: add the vault to `permissions.additionalDirectories` in
  `~/.claude/settings.json`:

  ```json
  { "permissions": { "additionalDirectories": ["<vault path>"] } }
  ```

- **Codex**: add the vault to the workspace-write sandbox in
  `~/.codex/config.toml`:

  ```toml
  [sandbox_workspace_write]
  writable_roots = ["<vault path>"]
  ```

  On Windows, write the path with forward slashes or doubled backslashes.

- **Antigravity / Gemini CLI**: not yet verified. If its sandbox blocks the
  write, the skill stops and reports it instead of writing elsewhere.

## 5. Add the global rule

Paste the snippet from `global-rule.md` into each agent's global instruction
file.

## 6. Create the note policy in the vault

The vault is synced, so this is needed only once, not per machine. Copy
`note-policy-template.md` to `99 System/Agent Note Policy.md` in the vault,
then edit the note types and the project map.
