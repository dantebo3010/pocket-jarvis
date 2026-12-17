import numpy as np
import pytest

from jarvis import VoiceFXProcessor, synthesize_hud_chime


def _sine_pcm(freq: float = 220.0, frames: int = 2400, sample_rate: int = 24000) -> bytes:
    t = np.linspace(0, frames / sample_rate, frames, endpoint=False, dtype=np.float32)
    sig = 0.4 * np.sin(2.0 * np.pi * freq * t)
    return np.clip(sig * 32767.0, -32768, 32767).astype(np.int16).tobytes()


def test_voice_fx_off_returns_input_unchanged():
    fx = VoiceFXProcessor(mode="off")
    assert fx.enabled is False
    pcm = _sine_pcm()
    assert fx.process(pcm) == pcm


@pytest.mark.parametrize("mode", ["subtle", "jarvis", "jarvis-heavy"])
def test_voice_fx_active_modes_preserve_length_and_transform_signal(mode):
    fx = VoiceFXProcessor(mode=mode)
    assert fx.enabled is True
    assert fx.process(b"") == b""

    pcm = _sine_pcm()
    out = fx.process(pcm)
    assert len(out) == len(pcm)
    assert out != pcm

    arr = np.frombuffer(out, dtype=np.int16)
    assert arr.size == len(pcm) // 2
    assert np.all(np.isfinite(arr))


def test_voice_fx_reset_makes_processing_deterministic():
    fx = VoiceFXProcessor(mode="jarvis")
    pcm = _sine_pcm()

    first = fx.process(pcm)
    second_without_reset = fx.process(pcm)
    assert second_without_reset != first

    fx.reset()
    after_reset = fx.process(pcm)
    assert after_reset == first


@pytest.mark.parametrize("kind,expected_frames", [("online", int(24000 * 0.38)), ("tool", int(24000 * 0.14))])
def test_synthesize_hud_chime_produces_non_silent_pcm16(kind, expected_frames):
    pcm = synthesize_hud_chime(kind=kind, sample_rate=24000)
    samples = np.frombuffer(pcm, dtype=np.int16)
    assert samples.size == expected_frames
    assert int(np.max(np.abs(samples))) > 0
