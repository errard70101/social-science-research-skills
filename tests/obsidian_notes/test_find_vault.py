from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "obsidian-notes"
SH_SCRIPT = SKILL / "scripts" / "find-vault.sh"
PS_SCRIPT = SKILL / "scripts" / "find-vault.ps1"

posix_only = pytest.mark.skipif(os.name == "nt", reason="find-vault.sh is POSIX")


def write_registry(
    path: Path, vault_paths: list[str], *, escape_slashes=False, ascii_only=False
):
    path.parent.mkdir(parents=True, exist_ok=True)
    vaults = {f"id{index}": {"path": p, "ts": 1} for index, p in enumerate(vault_paths)}
    text = json.dumps({"vaults": vaults, "cli": True}, ensure_ascii=ascii_only)
    if escape_slashes:
        text = text.replace("/", "\\/")
    path.write_text(text, encoding="utf-8")


def mac_registry(home: Path) -> Path:
    return home / "Library" / "Application Support" / "obsidian" / "obsidian.json"


def make_vault(parent: Path, name: str = "obsidian-vault") -> Path:
    vault = parent / name
    vault.mkdir(parents=True)
    return vault.resolve()


def stub_cli(bin_dir: Path, body: str) -> None:
    bin_dir.mkdir(parents=True, exist_ok=True)
    script = bin_dir / "obsidian"
    script.write_text("#!/bin/sh\n" + body + "\n", encoding="utf-8")
    script.chmod(0o755)


def run_sh(home: Path, *, bin_dir: Path | None = None, **extra: str):
    path = "/usr/bin:/bin"
    if bin_dir is not None:
        path = f"{bin_dir}:{path}"
    env = {"HOME": str(home), "PATH": path, "TMPDIR": str(home)}
    env.update(extra)
    return subprocess.run(
        ["sh", str(SH_SCRIPT)],
        capture_output=True,
        text=True,
        env=env,
        timeout=30,
    )


@posix_only
def test_env_override_wins(tmp_path):
    vault = make_vault(tmp_path / "elsewhere", "anything")
    write_registry(mac_registry(tmp_path), [str(make_vault(tmp_path / "reg"))])

    result = run_sh(tmp_path, OBSIDIAN_VAULT=str(vault))

    assert result.returncode == 0
    assert result.stdout.strip() == str(vault)
    assert "via OBSIDIAN_VAULT" in result.stderr


@posix_only
def test_invalid_env_override_fails_without_fallback(tmp_path):
    write_registry(mac_registry(tmp_path), [str(make_vault(tmp_path / "reg"))])

    result = run_sh(tmp_path, OBSIDIAN_VAULT=str(tmp_path / "missing"))

    assert result.returncode == 2
    assert result.stdout == ""
    assert "not a directory" in result.stderr


@posix_only
def test_registry_selects_vault_by_folder_name(tmp_path):
    wanted = make_vault(tmp_path / "github")
    other = make_vault(tmp_path / "icloud", "Documents")
    write_registry(mac_registry(tmp_path), [str(other), str(wanted)])

    result = run_sh(tmp_path)

    assert result.returncode == 0
    assert result.stdout.strip() == str(wanted)


@posix_only
def test_registry_ignores_entries_whose_folder_is_gone(tmp_path):
    wanted = make_vault(tmp_path / "current")
    stale = tmp_path / "old" / "obsidian-vault"
    write_registry(mac_registry(tmp_path), [str(stale), str(wanted)])

    result = run_sh(tmp_path)

    assert result.returncode == 0
    assert result.stdout.strip() == str(wanted)


@posix_only
def test_two_vaults_with_the_same_name_are_ambiguous(tmp_path):
    first = make_vault(tmp_path / "a")
    second = make_vault(tmp_path / "b")
    write_registry(mac_registry(tmp_path), [str(first), str(second)])

    result = run_sh(tmp_path)

    assert result.returncode == 2
    assert result.stdout == ""
    assert str(first) in result.stderr
    assert str(second) in result.stderr


@posix_only
def test_vault_name_can_be_overridden(tmp_path):
    default = make_vault(tmp_path / "a")
    custom = make_vault(tmp_path / "b", "My Notes")
    write_registry(mac_registry(tmp_path), [str(default), str(custom)])

    result = run_sh(tmp_path, OBSIDIAN_VAULT_NAME="My Notes")

    assert result.returncode == 0
    assert result.stdout.strip() == str(custom)


@posix_only
def test_linux_registry_location_and_escaped_slashes(tmp_path):
    vault = make_vault(tmp_path / "docs")
    registry = tmp_path / ".config" / "obsidian" / "obsidian.json"
    write_registry(registry, [str(vault)], escape_slashes=True)

    result = run_sh(tmp_path)

    assert result.returncode == 0
    assert result.stdout.strip() == str(vault)


@posix_only
def test_registry_decodes_unicode_escapes(tmp_path):
    vault = make_vault(tmp_path / "筆記")
    write_registry(mac_registry(tmp_path), [str(vault)], ascii_only=True)
    assert "\\u" in mac_registry(tmp_path).read_text(encoding="utf-8")

    result = run_sh(tmp_path)

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == str(vault)


@posix_only
def test_registry_handles_quotes_and_spaces_in_paths(tmp_path):
    vault = make_vault(tmp_path / 'my "quoted" dir')
    write_registry(mac_registry(tmp_path), [str(vault)])

    result = run_sh(tmp_path)

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == str(vault)


@posix_only
def test_malformed_registry_is_reported_and_skipped(tmp_path):
    registry = mac_registry(tmp_path)
    registry.parent.mkdir(parents=True)
    registry.write_text('{"vaults": {"x": {"path": ', encoding="utf-8")

    result = run_sh(tmp_path)

    assert result.returncode == 1
    assert result.stdout == ""


@posix_only
def test_cli_is_used_when_registry_has_no_match(tmp_path):
    vault = make_vault(tmp_path / "cli")
    bin_dir = tmp_path / "bin"
    stub_cli(bin_dir, f'[ "$1" = "vault=obsidian-vault" ] && echo "{vault}"')

    result = run_sh(tmp_path, bin_dir=bin_dir)

    assert result.returncode == 0
    assert result.stdout.strip() == str(vault)
    assert "via obsidian CLI" in result.stderr


@posix_only
def test_cli_error_message_is_not_mistaken_for_a_path(tmp_path):
    bin_dir = tmp_path / "bin"
    stub_cli(bin_dir, 'echo "Vault not found."; exit 0')

    result = run_sh(tmp_path, bin_dir=bin_dir)

    assert result.returncode == 1
    assert result.stdout == ""
    assert "no Obsidian vault" in result.stderr


@posix_only
def test_failed_cli_output_is_discarded(tmp_path):
    vault = make_vault(tmp_path / "cli")
    bin_dir = tmp_path / "bin"
    stub_cli(bin_dir, f'echo "{vault}"; exit 9')

    result = run_sh(tmp_path, bin_dir=bin_dir)

    assert result.returncode == 1
    assert result.stdout == ""


@posix_only
def test_cli_that_ignores_sigterm_is_killed(tmp_path):
    vault = make_vault(tmp_path / "cli")
    bin_dir = tmp_path / "bin"
    stub_cli(bin_dir, f"trap '' TERM; echo \"{vault}\"; sleep 30; sleep 30")

    started = time.monotonic()
    result = run_sh(tmp_path, bin_dir=bin_dir, OBSIDIAN_CLI_TIMEOUT="1")

    assert time.monotonic() - started < 10
    assert result.returncode == 1
    assert result.stdout == ""
    assert "did not answer" in result.stderr


@posix_only
def test_hanging_cli_times_out(tmp_path):
    bin_dir = tmp_path / "bin"
    stub_cli(bin_dir, "sleep 30")

    started = time.monotonic()
    result = run_sh(tmp_path, bin_dir=bin_dir, OBSIDIAN_CLI_TIMEOUT="1")

    assert time.monotonic() - started < 10
    assert result.returncode == 1
    assert "did not answer" in result.stderr


@posix_only
@pytest.mark.parametrize("value", ["bad", "1000", "9" * 40])
def test_invalid_timeout_is_rejected(tmp_path, value):
    bin_dir = tmp_path / "bin"
    stub_cli(bin_dir, "sleep 30")

    result = run_sh(tmp_path, bin_dir=bin_dir, OBSIDIAN_CLI_TIMEOUT=value)

    assert result.returncode == 2
    assert "0 to 999 seconds" in result.stderr


@posix_only
def test_nothing_found_exits_one(tmp_path):
    result = run_sh(tmp_path)

    assert result.returncode == 1
    assert result.stdout == ""
    assert "OBSIDIAN_VAULT" in result.stderr


def test_powershell_script_avoids_automatic_variables():
    text = PS_SCRIPT.read_text(encoding="utf-8")

    assert "$matches" not in text.lower()
    assert "^[0-9]{1,3}$" in text
    assert "OBSIDIAN_VAULT_NAME" in text
    assert "obsidian.json" in text


POWERSHELL = shutil.which("pwsh") or shutil.which("powershell")


@pytest.mark.skipif(POWERSHELL is None, reason="PowerShell is not installed")
def test_powershell_registry_lookup(tmp_path):
    vault = make_vault(tmp_path / "github")
    other = make_vault(tmp_path / "icloud", "Documents")
    appdata = tmp_path / "AppData"
    write_registry(appdata / "obsidian" / "obsidian.json", [str(other), str(vault)])
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.startswith("OBSIDIAN")
    }
    env["APPDATA"] = str(appdata)
    env["PATH"] = os.pathsep.join(
        part for part in env.get("PATH", "").split(os.pathsep) if part
        and not (Path(part) / "obsidian").exists()
    )

    result = subprocess.run(
        [
            POWERSHELL,
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(PS_SCRIPT),
        ],
        capture_output=True,
        text=True,
        env=env,
        timeout=60,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == str(vault)
