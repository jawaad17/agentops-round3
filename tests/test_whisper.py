from sandbox import whisper


def test_whisper() -> None:
    assert whisper("Ada") == "ada..."


def test_whisper_uppercase() -> None:
    assert whisper("ADA") == "ada..."


def test_whisper_empty() -> None:
    assert whisper("") == "..."
