from toolkit.validators import is_valid_email


def test_valid_email_simple() -> None:
    assert is_valid_email("user@example.com")


def test_invalid_email_no_at() -> None:
    assert not is_valid_email("user.example.com")


def test_invalid_email_consecutive_dots() -> None:
    assert not is_valid_email("user..name@example.com")
