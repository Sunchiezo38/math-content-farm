from pathlib import Path

from app.pipeline.build import build


def test_production_status_semantics_are_explicit():
    source=Path("app/pipeline/build.py").read_text(encoding="utf-8")
    assert "SUCCESS_REVIEW" in source and "FAIL_VISUAL_QA" in source and "PUBLISH_READY" not in source

def test_rendered_visual_qa_declares_required_outputs():
    source=Path("app/qa/rendered_visual_qa.py").read_text(encoding="utf-8")
    for name in ("visual_motion_metrics.json","frame_occupancy_metrics.json","layout_metrics.json","contact_sheet.jpg","motion_strip.jpg"):
        assert name in source

def test_contact_sheet_is_not_poster_copy_implementation():
    source=Path("app/pipeline/build.py").read_text(encoding="utf-8")
    assert 'copy2(job/"render/poster.jpg",job/"render/contact_sheet.jpg")' not in source

def test_failure_states_are_documented_in_pipeline():
    source=Path("app/pipeline/build.py").read_text(encoding="utf-8")
    for state in ("FAIL_MATH","FAIL_RENDER","FAIL_AUDIO","FAIL_VISUAL_QA","FAIL_LINEAGE"): assert state in source
