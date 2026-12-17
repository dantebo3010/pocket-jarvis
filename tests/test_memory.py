import memory


def test_empty_memory_returns_defaults_and_empty_prompt(tmp_path, monkeypatch):
    monkeypatch.setattr(memory, "MEMORY_PATH", tmp_path / "memory.json")

    res = memory.list_memory()
    assert res == {"ok": True, "facts": {}, "notes": []}
    assert memory.format_memory_for_prompt() == ""


def test_remember_fact_and_delete_fact(tmp_path, monkeypatch):
    monkeypatch.setattr(memory, "MEMORY_PATH", tmp_path / "memory.json")

    assert memory.remember_fact("   ", "val")["ok"] is False
    assert memory.remember_fact("key", "   ")["ok"] is False

    saved = memory.remember_fact("ciudad", "Mendoza")
    assert saved == {"ok": True, "saved": {"ciudad": "Mendoza"}}

    listed = memory.list_memory()
    assert listed["facts"] == {"ciudad": "Mendoza"}
    assert "ciudad: Mendoza" in memory.format_memory_for_prompt()

    deleted = memory.delete_memory("ciudad")
    assert deleted == {"ok": True, "deleted_fact": "ciudad"}
    assert memory.list_memory()["facts"] == {}


def test_add_list_and_delete_notes_by_1_based_index(tmp_path, monkeypatch):
    monkeypatch.setattr(memory, "MEMORY_PATH", tmp_path / "memory.json")

    assert memory.add_note("   ")["ok"] is False

    first = memory.add_note("Revisar PRs de mcp-trace")
    second = memory.add_note("Subir CI a pocket-jarvis")
    assert first["ok"] is True and first["index"] == 1
    assert second["ok"] is True and second["index"] == 2

    listed = memory.list_memory()
    assert [n["index"] for n in listed["notes"]] == [1, 2]
    assert listed["notes"][0]["text"] == "Revisar PRs de mcp-trace"
    assert "Notas/pendientes guardados:" in memory.format_memory_for_prompt()

    deleted = memory.delete_memory("1")
    assert deleted["ok"] is True
    assert deleted["deleted_note"]["text"] == "Revisar PRs de mcp-trace"

    missing = memory.delete_memory("99")
    assert missing["ok"] is False


def test_corrupt_memory_json_recovers_gracefully(tmp_path, monkeypatch):
    path = tmp_path / "memory.json"
    path.write_text("{not valid json", encoding="utf-8")
    monkeypatch.setattr(memory, "MEMORY_PATH", path)

    assert memory.list_memory() == {"ok": True, "facts": {}, "notes": []}
    assert memory.remember_fact("os", "Windows")["ok"] is True
    assert memory.list_memory()["facts"] == {"os": "Windows"}
