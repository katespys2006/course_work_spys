from toolkit.slugify import slugify


def test_slugify_ascii() -> None:
    assert slugify("Hello World") == "hello-world"


def test_slugify_ukrainian_basic() -> None:
    assert slugify("Київ") == "kyiv"


def test_slugify_ukrainian_phrase() -> None:
    assert slugify("Привіт, світе!") == "pryvit-svite"
