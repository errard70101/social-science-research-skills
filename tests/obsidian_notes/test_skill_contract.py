from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "obsidian-notes"
SKILL_TEXT = (SKILL / "SKILL.md").read_text(encoding="utf-8")
POLICY = (SKILL / "references" / "note-policy-template.md").read_text(encoding="utf-8")


def test_skill_documents_both_platform_scripts():
    assert '"$SKILL_DIR/scripts/find-vault.sh"' in SKILL_TEXT
    assert '"$SKILL_DIR/scripts/find-vault.ps1"' in SKILL_TEXT


def test_skill_never_falls_back_to_the_repository():
    assert "never fall back to writing the note in the repository" in SKILL_TEXT
    assert "do not save the note in the repository instead" in SKILL_TEXT


def test_skill_protects_memory_layer_and_existing_files():
    assert "never write to `09 Agent Memory/`" in SKILL_TEXT
    assert "Never overwrite." in SKILL_TEXT
    assert "Never delete, move," in SKILL_TEXT


def test_skill_forbids_destructive_cli_commands():
    for command in ("`delete`", "`move`", "`rename`", "`history:restore`"):
        assert command in SKILL_TEXT


def test_policy_template_has_fields_the_skill_reads():
    labels = (
        "預設確認：",
        "判斷不出來時用：",
        "來源欄位：",
        "## 專案對照",
        "## 筆記類型",
    )
    for label in labels:
        assert label in POLICY
    for field in ("什麼時候用：", "放哪裡：", "寫入前確認："):
        assert field in POLICY
    assert "## 不寫進 vault（留在 repo）" in POLICY


def test_skill_reads_the_same_policy_labels():
    labels = ("什麼時候用", "寫入前確認", "預設確認", "判斷不出來時用", "需要專案")
    for label in labels:
        assert label in SKILL_TEXT


def test_confirmation_is_decided_after_the_draft_is_final():
    compose = SKILL_TEXT.index("**Compose the note.**")
    confirm = SKILL_TEXT.index("**Decide whether to confirm**")
    write = SKILL_TEXT.index("**Write the file**")

    assert compose < confirm < write
    assert "decide again and ask again" in SKILL_TEXT
