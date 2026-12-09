from sandbox import title_case


def test_title_case() -> None:
    assert title_case("ada lovelace") == "Ada Lovelace"


def test_title_case_mixed_case() -> None:
    assert title_case("ADA lOVELACE") == "Ada Lovelace"


def test_title_case_single_word() -> None:
    assert title_case("ada") == "Ada"


def test_title_case_empty() -> None:
    assert title_case("") == ""


def test_title_case_apostrophe() -> None:
    assert title_case("don't stop") == "Don't Stop"
