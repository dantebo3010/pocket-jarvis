from config import resolve_persona
from presets import AVAILABLE_VOICES, PRESETS


def test_all_presets_have_valid_voices_and_prompts():
    assert "jarvis" in PRESETS
    voice_names = {name for name, _ in AVAILABLE_VOICES}
    for preset_id, preset in PRESETS.items():
        assert preset.id == preset_id
        assert preset.default_voice in voice_names
        assert len(preset.system_prompt.strip()) > 50


def test_resolve_persona_defaults_and_voice_override():
    preset_id, voice, prompt = resolve_persona("jarvis", None)
    assert preset_id == "jarvis"
    assert voice == PRESETS["jarvis"].default_voice
    assert "J.A.R.V.I.S." in prompt

    preset_id2, voice2, _ = resolve_persona("jarvis", "Fenrir")
    assert preset_id2 == "jarvis"
    assert voice2 == "Fenrir"

    # Unknown preset falls back cleanly to default jarvis
    fallback_id, _, _ = resolve_persona("unknown-preset-xyz", None)
    assert fallback_id == "jarvis"
