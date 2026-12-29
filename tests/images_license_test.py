import pytest

from ddgs.engines.duckduckgo_images import DuckduckgoImages
from ddgs.exceptions import DDGSException

VALID_LICENSES = ["any", "Public", "Share", "ShareCommercially", "Modify", "ModifyCommercially"]


@pytest.fixture
def engine(monkeypatch: pytest.MonkeyPatch) -> DuckduckgoImages:
    """A DuckduckgoImages engine whose vqd lookup is offline."""
    duckduckgo_images = DuckduckgoImages()
    monkeypatch.setattr(duckduckgo_images, "_get_vqd", lambda query: "vqd-1234")
    return duckduckgo_images


def test_each_documented_license_value_reaches_the_payload(engine: DuckduckgoImages) -> None:
    for value in VALID_LICENSES:
        payload = engine.build_payload("tomato", "us-en", "moderate", None, page=1, license_image=value)
        assert payload["f"] == f",,,,,license:{value}"


def test_invalid_license_image_raises_instead_of_searching(engine: DuckduckgoImages) -> None:
    for value in ("PublicDomain", "publicdomain", "cc", "CreativeCommons"):
        with pytest.raises(DDGSException, match="license_image"):
            engine.build_payload("tomato", "us-en", "moderate", None, page=1, license_image=value)


def test_invalid_license_image_message_lists_valid_values(engine: DuckduckgoImages) -> None:
    with pytest.raises(DDGSException, match="ShareCommercially"):
        engine.build_payload("tomato", "us-en", "moderate", None, page=1, license_image="Wrong")


def test_license_image_none_omits_the_f_param(engine: DuckduckgoImages) -> None:
    payload = engine.build_payload("tomato", "us-en", "moderate", None, page=1)
    assert "f" not in payload


def test_license_image_is_combined_with_other_filters(engine: DuckduckgoImages) -> None:
    payload = engine.build_payload(
        "tomato", "us-en", "moderate", "w", page=1, size="Wallpaper", license_image="Public"
    )
    assert payload["f"] == "time:Week,size:Wallpaper,,,,license:Public"
