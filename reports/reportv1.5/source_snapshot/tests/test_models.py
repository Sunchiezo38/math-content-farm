import pytest
from pydantic import ValidationError
from app.models import SponsorConfig, SponsorPlacement
from app.content.sample_content import sample_content
from app.storyboard.builder import build_storyboard


def test_storyboard_serialization_and_timing():
    _, script, _ = sample_content()
    storyboard = build_storyboard(script)
    assert storyboard.duration == pytest.approx(20.4)
    assert len(storyboard.model_dump_json()) > 100


def test_disabled_sponsor_rejects_placement():
    with pytest.raises(ValidationError):
        SponsorConfig(enabled=False, placement=SponsorPlacement.END_CARD)
