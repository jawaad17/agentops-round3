from sandbox import shout


def test_shout() -> None:
    assert shout("Ada") == "ADA!"
