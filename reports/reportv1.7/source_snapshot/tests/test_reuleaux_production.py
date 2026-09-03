import hashlib
import json
from math import pi, sqrt
from pathlib import Path
import numpy as np
import pytest

from app.content.reuleaux import BEATS, reuleaux_content
from app.content.sample_content import sample_content
from app.manim_engine.reuleaux_geometry import ARC_SPECS, SIDE, VERTICES, active_support_pair, arc_angles, boundary_points, support_corrected, support_width
from app.storyboard.reuleaux import reuleaux_storyboard


def test_equilateral_vertices_and_arc_definitions_are_exact():
    sides=[np.linalg.norm(VERTICES[(i+1)%3]-VERTICES[i]) for i in range(3)]
    assert sides == pytest.approx([SIDE]*3, abs=1e-12)
    assert len(ARC_SPECS) == 3
    for center, first, second in ARC_SPECS:
        assert np.linalg.norm(VERTICES[first]-VERTICES[center]) == pytest.approx(SIDE, abs=1e-12)
        assert np.linalg.norm(VERTICES[second]-VERTICES[center]) == pytest.approx(SIDE, abs=1e-12)
        _, sweep=arc_angles((center,first,second))
        assert abs(sweep) == pytest.approx(pi/3, abs=1e-12)


def test_constant_width_over_at_least_720_orientations():
    widths=[support_width(theta) for theta in np.linspace(0,2*pi,720,endpoint=False)]
    assert max(abs(width-SIDE) for width in widths) < 1e-10


def test_support_correction_touches_fixed_rails_without_scale_change():
    canonical=boundary_points(720)
    canonical_edges=np.linalg.norm(np.diff(canonical,axis=0),axis=1)
    for theta in np.linspace(0,2*pi,73,endpoint=False):
        points,_,left,right=support_corrected(theta,3.05,720)
        assert points[:,0].min() == pytest.approx(-3.05, abs=2e-6)
        assert points[:,0].max() == pytest.approx(3.05, abs=2e-6)
        assert left[0] == pytest.approx(-3.05, abs=2e-5)
        assert right[0] == pytest.approx(3.05, abs=2e-5)
        assert np.median(np.linalg.norm(np.diff(points,axis=0),axis=1)) == pytest.approx(3.05*np.median(canonical_edges), rel=1e-10)


def test_threefold_symmetry_restores_boundary_and_translation():
    start,shift0,_,_=support_corrected(0,3.05,720)
    end,shift1,_,_=support_corrected(2*pi/3,3.05,720)
    # Point order rotates by one arc; sorted radial coordinates avoid relying on sampling order.
    assert sorted(map(tuple,np.round(start,8))) == sorted(map(tuple,np.round(end,8)))
    assert shift0 == pytest.approx(shift1, abs=1e-10)


def test_storyboard_and_content_registration_preserve_old_content():
    assert sum(duration for _,duration in BEATS) == pytest.approx(11.64)
    assert 11.5 <= reuleaux_storyboard().duration <= 11.8
    assert reuleaux_content()[0].title.startswith("Почему")
    assert sample_content()[0].title


def test_active_support_pair_is_exact_and_cycles_without_flicker():
    records=[]
    for theta in np.linspace(.03,2*pi+.03,721,endpoint=False):
        pair=active_support_pair(float(theta))
        vertex=np.asarray(pair["vertex_point"]); contact=np.asarray(pair["opposite_contact_point"])
        assert pair["active_vertex_index"] in (0,1,2)
        assert np.linalg.norm(contact-vertex) == pytest.approx(SIDE,abs=1e-12)
        assert abs(contact[1]-vertex[1]) < 1e-12
        assert pair["arc_center_match_error"] < 1e-12
        assert pair["rail_contact_error"] < 1e-10
        assert {round(vertex[0],10),round(contact[0],10)} == {-1.0,1.0}
        records.append(pair["active_vertex_index"])
    switches=[i for i in range(1,len(records)) if records[i]!=records[i-1]]
    assert set(records)=={0,1,2}
    assert 5 <= len(switches) <= 7
    assert min(np.diff(switches)) > 90


def test_visible_proof_trajectory_shows_two_role_switches():
    roles=[active_support_pair(theta)["active_vertex_index"] for theta in np.linspace(5*pi/6,29*pi/18,240)]
    compressed=[roles[0]]
    for role in roles[1:]:
        if role!=compressed[-1]: compressed.append(role)
    assert compressed == [1,2,0]


def test_task010_locks_human_selected_audio_and_alignment_contract():
    root = Path(__file__).resolve().parents[1]
    approved = root / "reports/reportv0.9/media/tts_auditions/chatterbox_v3_documentary.wav"
    assert hashlib.sha256(approved.read_bytes()).hexdigest() == "14d863894158cadba04cda40c2986454380ee13bf86c65e8ab3a0fead5ee74b9"
    alignment = json.loads((root / "reports/reportv0.10/design/narration_alignment.json").read_text(encoding="utf-8"))
    assert alignment["original_audio_duration_seconds"] == pytest.approx(11.44)
    assert len(alignment["sentences"]) == 3
    assert [beat["id"] for beat in alignment["visual_beats"]] == [name for name, _ in BEATS]
    active = next(beat for beat in alignment["visual_beats"] if beat["id"] == "active_radius_proof")
    assert active["start"] <= 7.22 <= active["end"]


def test_task011_three_source_hash_lock():
    expected = {
        "chatterbox_v3_neutral.wav": "5ac63cafb8c4ae58aa66da705908754b6621dbb6ef48c09f17eba0543bf4b964",
        "chatterbox_v3_curious.wav": "d76bb45f2a499e225e1768ac10b5145c76b421f1b363605fd25e17faf16ba41d",
        "chatterbox_v3_documentary.wav": "14d863894158cadba04cda40c2986454380ee13bf86c65e8ab3a0fead5ee74b9",
    }
    root = Path("reports/reportv0.9/media/tts_auditions")
    for filename, digest in expected.items():
        assert hashlib.sha256((root / filename).read_bytes()).hexdigest() == digest


def test_task011_timing_profiles_keep_fair_structure():
    from app.manim_engine.scenes.reuleaux_short import TIMING_PROFILES

    assert set(TIMING_PROFILES) == {"A_NEUTRAL", "B_CURIOUS", "C_DOCUMENTARY"}
    assert sum(TIMING_PROFILES["A_NEUTRAL"]) == pytest.approx(13.74)
    assert sum(TIMING_PROFILES["B_CURIOUS"]) == pytest.approx(11.92)
    assert sum(TIMING_PROFILES["C_DOCUMENTARY"]) == pytest.approx(11.64)
    assert {len(profile) for profile in TIMING_PROFILES.values()} == {5}


def test_task012_qwen_speaker_sources_remain_byte_locked():
    root = Path("reports/reportv0.9/media/tts_auditions")
    expected = {
        "qwen3_06b_ryan.wav": "83ee1cda3d3690262199ce1f7f799c0c6140423134ddec213da4c035ad9113dd",
        "qwen3_06b_aiden.wav": "cb9407ba2a040500c915f1b50ace5d85d1416663f2e51e400806836ecdfa0c87",
    }
    for filename, digest in expected.items():
        assert hashlib.sha256((root / filename).read_bytes()).hexdigest() == digest
