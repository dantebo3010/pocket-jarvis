from jarvis import SessionLogger


def test_session_logger_writes_markdown_header_turns_and_tools(tmp_path):
    log_file = tmp_path / "logs" / "my-session.md"
    logger = SessionLogger(log_file, preset_id="jarvis")

    # Empty turns are ignored and don't create the file prematurely
    logger.log_turn("Vos", "   ")
    assert not log_file.exists()

    logger.log_turn("Vos", "Abrí Figma por favor")
    logger.log_tool("open_app", {"app_name": "figma"}, {"ok": True})
    logger.log_turn("Jarvis", "Abriendo Figma, señor.")
    logger.log_tool("read_file_snippet", {"path": ".env"}, {"ok": False, "error": "bloqueado"})

    content = log_file.read_text(encoding="utf-8")
    assert "# Pocket Jarvis Session Log" in content
    assert "**Preset:** `jarvis`" in content
    assert "Vos:** Abrí Figma por favor" in content
    assert "Tool `open_app`(app_name='figma'):** OK" in content
    assert "Jarvis:** Abriendo Figma, señor." in content
    assert "ERROR: bloqueado" in content


def test_session_logger_default_path_uses_data_logs():
    logger = SessionLogger("__default__", preset_id="jarvis")
    assert logger.path.parent.name == "logs"
    assert logger.path.name.startswith("session-")
    assert logger.path.suffix == ".md"
