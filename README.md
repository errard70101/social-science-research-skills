# Social Science Research Skills

Portable Agent Skills for repeatable social science research workflows.

## Supported Clients

- Google Antigravity
- Claude Code
- OpenAI Codex
- OpenCode
- GitHub Copilot CLI

## Install

```bash
git clone https://github.com/linshih-yang/social-science-research-skills.git
cd social-science-research-skills
python scripts/install.py --all
```

Install for one client:

```bash
python scripts/install.py \
  --skill rename-and-organize-references \
  --target claude
```

Preview without changing files:

```bash
python scripts/install.py --all --dry-run
```

Use symbolic links while developing:

```bash
python scripts/install.py --all --link
```

The installer copies skills by default. Codex, OpenCode, and Copilot CLI share
`~/.agents/skills`; Antigravity uses its current shared global directory,
`~/.gemini/config/skills`; Claude Code uses `~/.claude/skills`.

The installer does not remove copies left in Antigravity's legacy
`~/.gemini/antigravity/skills` directory. Review those separately after
confirming the current installation is discoverable.

## Skills

### `rename-and-organize-references`

Creates a reviewable mapping for academic paper PDFs and related materials,
validates it, and applies deterministic author-year-title names.

Runtime dependency:

```bash
python -m pip install "pypdf>=5.0"
```

### `summarize-academic-paper`

Produces a two-page LaTeX summary of an economics paper from a PDF, URL,
or DOI. The summary is written for an economics PhD outside the paper's
subfield and emits citation keys that can be used to populate
`references.bib` after rendering.

Runtime dependencies:

```bash
python -m pip install "pypdf>=5.0" "httpx>=0.27"
```

Optional page-snapshot headline visuals require the `render` extra:

```bash
python -m pip install '.[render]'
```

Optional environment variable `UNPAYWALL_EMAIL` enables Unpaywall fallback
for paywalled DOIs.

### `manage-latex-bibliography`

Scans LaTeX projects for missing citations, creates reviewable bibliography
proposals, and applies independently verified BibTeX entries with Chicago-style
headline capitalization.

The skill can configure a traditional BibTeX project for the AEA bibliography
style. It does not redistribute `aea.bst`; after explicit user confirmation,
the helper downloads the current LaTeX template directly from the official AEA
website and extracts the style into the user's project. Online metadata
verification also requires network access.

### `literature-search-repec`

Searches the IDEAS/RePEc database for economics working papers and journal articles. It can perform keyword searches, fetch the latest articles from specific journal handles (e.g., JPE, NBER), and extract citation counts via the CitEc API to evaluate paper impact.

Runtime dependencies:

```bash
python -m pip install httpx beautifulsoup4
```

### `query-zotero-library`

Searches a researcher's own Zotero library through read-only requests to the
official Zotero Local API, locates local PDF attachments across
macOS, Windows, and Linux, and extracts relevant pages for source-grounded
answers. It can also read child
notes and PDF annotations without modifying them. It requires Zotero Desktop to
be running with local application access enabled. A project can optionally name
a preferred Zotero collection in its agent instructions; otherwise the skill
searches the whole personal library.
Each cited claim can carry a `zotero://open-pdf` link that opens the PDF page,
or the exact highlight, in Zotero Desktop; the agent can open it on request.
It does not use Zotero Web API keys, third-party Zotero MCP servers, Zotero
writes, direct SQLite access, or vector indexing.

Runtime dependencies:

```bash
python -m pip install "httpx>=0.27" "pypdf>=5.0"
```

Optional PyMuPDF fallback for PDFs with difficult font encodings:

```bash
python -m pip install "pymupdf>=1.24"
```

This fallback improves text extraction but does not provide OCR.

### `manage-zotero-library`

Safely organizes a researcher's personal Zotero library. The official Local API
remains the default; an explicitly selected official Zotero Web API backend is
available for the same tag, collection-membership, and collection operations.
Both backends prepare reviewable plans and require exact plan approval,
current-version checks, and post-write receipts. On older GET-only Local API
versions, planning still works, but the user applies the approved plan in
Zotero Desktop and the skill verifies it with read-only requests.
The user can choose one-time authorization or store `Always Allow` securely in
macOS Keychain, Windows Credential Locker, or a supported Linux secret store.
Web API keys are validated through `/keys/current` for personal-library write
scope and are accepted only through a hidden prompt into one of those
recognized OS credential stores; if echo-free entry is unavailable, the
command stops before reading a key. Web plans are bound to the returned user ID
and a named credential profile; rejected writes preserve that credential for
explicit status or forget actions. Keys never enter arguments, environment
variables, plans, receipts, logs, chat, or repository files.
Collection deletion additionally requires the target key and never deletes
library items or attachments. Web collection deletion binds the reviewed
cascade to one library version and uses an atomic library-version guard. A
manifest command supports different tag and collection changes for each item;
multiple independent collections can also be reviewed and deleted in one Web
API plan. Collection verification ignores server-side membership ordering,
and indeterminate 5xx or timeout outcomes have a GET-only inspection command
that must run before any retry.

Installing this skill also installs the `zotero-read` provider used to discover
exact targets.

Runtime dependency:

```bash
python -m pip install "httpx>=0.27" "keyring>=25.0"
```

### `annotate-zotero-pdf`

Creates Zotero-native highlights and underlines in PDFs already attached to a
personal library. A JSON manifest can describe up to 50 marks, including exact
passages, colors, comments, and tags. The helper prepares a GET-only plan,
requests one exact approval for the whole batch rather than one confirmation
per mark, submits one versioned Local API write, and verifies every annotation
by reading it back. It does not import PDFs, use OCR, or edit/delete existing
annotations.

Installing this skill also installs `manage-zotero-library` for secure Local
API authorization and the `zotero-read` provider for target discovery.

Runtime dependencies:

```bash
python -m pip install "httpx>=0.27" "keyring>=25.0" "pymupdf>=1.24"
```

### `obsidian-notes`

Makes agents write notes into the user's Obsidian vault instead of saving
Markdown files in the working repository. A shell script (macOS, Linux) and a
PowerShell script (Windows) locate the vault through `OBSIDIAN_VAULT`,
Obsidian's own vault registry, or the official Obsidian CLI, so the vault can
sit at a different path on each computer. Note types, destination folders,
templates, and whether to confirm before writing come from a policy file kept
inside the vault, which the user can edit at any time. The skill creates new
notes without overwriting existing files, changes an existing note only after
confirmation, and stops instead of writing to the repository when the vault
cannot be found or written. See
`skills/obsidian-notes/references/setup.md` for per-machine setup.

No runtime dependencies.

### `implement-review-fix-workflow`

An Agentic CI/CD engine that runs a non-interactive implementation and review loop. It coordinates a maker (implementer) and a checker (reviewer) to autonomously develop, refine, and verify repository skills or tasks until they pass review.

## Development

```bash
python -m pip install -e '.[dev]'
python -m pytest
python -m ruff check .
```

Add each canonical skill under `skills/<skill-name>/`. The directory name must
match the `name` in `SKILL.md`. Keep bundled paths relative and avoid
client-specific or machine-specific assumptions.
