from pathlib import Path
import pytest

import tools


@pytest.mark.parametrize(
    "filename,expected",
    [
        (".env", True),
        (".env.local", True),
        ("id_rsa", True),
        ("my_id_ed25519.pub", True),
        ("server.pem", True),
        ("private.key", True),
        ("client_credentials.json", True),
        ("gmail_token.json", True),
        ("jarvis.py", False),
        ("README.md", False),
        ("data.json", False),
    ],
)
def test_is_secret_path(filename, expected):
    assert tools._is_secret_path(Path(filename)) is expected


@pytest.mark.parametrize(
    "url,expected",
    [
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", True),
        ("https://music.youtube.com/playlist?list=PL123", True),
        ("https://youtu.be/dQw4w9WgXcQ", True),
        ("https://example.com/watch?v=123", False),
        ("not-a-url", False),
    ],
)
def test_is_youtube_playable_url(url, expected):
    assert tools._is_youtube_playable_url(url) is expected


def test_normalize_text_strips_accents_and_case():
    assert tools._normalize_text("  Luján de Cuyo, Mendoza  ") == "lujan de cuyo, mendoza"


def test_list_and_search_files_and_read_snippet(tmp_path):
    (tmp_path / "hello.py").write_text("line1\nline2\nline3\n", encoding="utf-8")
    (tmp_path / ".env").write_text("GEMINI_API_KEY=secret\n", encoding="utf-8")
    sub = tmp_path / "notes"
    sub.mkdir()
    (sub / "todo.txt").write_text("check tests\n", encoding="utf-8")

    listed = tools.list_files(str(tmp_path))
    assert listed["ok"] is True
    assert "hello.py" in listed["items"]

    found = tools.search_files("todo", directory=str(tmp_path))
    assert found["ok"] is True
    assert any("todo.txt" in p for p in found["matches"])

    snippet = tools.read_file_snippet(str(tmp_path / "hello.py"), max_lines=2)
    assert snippet["ok"] is True
    assert snippet["content"] == "line1\nline2"
    assert snippet["total_lines"] == 3

    blocked = tools.read_file_snippet(str(tmp_path / ".env"))
    assert blocked["ok"] is False

    missing = tools.read_file_snippet(str(tmp_path / "nope.py"))
    assert missing["ok"] is False


@pytest.mark.parametrize("cmd", ["rm -rf /", "shutdown /s /t 0", "format c:"])
def test_run_safe_command_blocks_dangerous_substrings(cmd, tmp_path):
    res = tools.run_safe_command(cmd, cwd=str(tmp_path))
    assert res["ok"] is False


def test_notify_antigravity_writes_inbox_entry(tmp_path, monkeypatch):
    inbox = tmp_path / "antigravity_inbox.md"
    monkeypatch.setattr(tools, "ANTIGRAVITY_INBOX_PATH", inbox)

    assert tools.notify_antigravity("   ")["ok"] is False

    res = tools.notify_antigravity("Revisar PRs pendientes", title="PR Review", copy_to_clipboard=False)
    assert res["ok"] is True
    content = inbox.read_text(encoding="utf-8")
    assert "Revisar PRs pendientes" in content
    assert "PR Review" in content


def test_load_user_apps_and_open_app_shortcuts(tmp_path, monkeypatch):
    apps_file = tmp_path / "apps.json"
    apps_file.write_text(
        '{"Figma": "https://figma.com", "evil": "rm -rf /", "editor": ["notepad"]}',
        encoding="utf-8",
    )
    monkeypatch.setattr(tools, "USER_APPS_PATH", apps_file)

    loaded = tools.load_user_apps()
    assert loaded == {"figma": "https://figma.com", "editor": ["notepad"]}
    assert "evil" not in loaded

    opened_urls: list[str] = []
    monkeypatch.setattr(tools.webbrowser, "open", lambda u: opened_urls.append(u) or True)
    res_url = tools.open_app("figma")
    assert res_url["ok"] is True
    assert opened_urls == ["https://figma.com"]

    launched: list[list[str]] = []
    monkeypatch.setattr(tools.subprocess, "Popen", lambda cmd, shell=False: launched.append(cmd))
    res_cmd = tools.open_app("editor", target="notes.txt")
    assert res_cmd["ok"] is True
    assert launched == [["notepad", "notes.txt"]]

    # Corrupt JSON returns empty dict safely
    apps_file.write_text("{broken", encoding="utf-8")
    assert tools.load_user_apps() == {}


def test_tool_declarations_and_unknown_execute_tool():
    decls = tools.get_tool_declarations()
    assert len(decls) == 1
    names = [fn.name for fn in decls[0].function_declarations]
    assert len(names) >= 20
    assert len(names) == len(set(names))

    res = tools.execute_tool("non_existent_tool_xyz", {})
    assert res["ok"] is False
