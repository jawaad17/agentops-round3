from sandbox import greeting


def test_greeting() -> None:
    assert greeting("Ada") == "Hello, Ada!"
