from __future__ import annotations

import ast
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "reportv1.5" / "preflight" / "V14_PREFLIGHT.md"
KNOWN = ("triangular_pair", "doubling_bars", "odd_layers", "difference_of_squares")


def command(*args: str) -> str:
    return subprocess.check_output(args, cwd=ROOT, text=True, encoding="utf-8", errors="replace").strip()


def main() -> None:
    scene = (ROOT / "app/manim_engine/scenes/generic_math_scene.py").read_text(encoding="utf-8").lower()
    recipe = (ROOT / "app/manim_engine/recipes/declarative.py").read_text(encoding="utf-8").lower()
    engine = (ROOT / "app/director/engine.py").read_text(encoding="utf-8").lower()
    router = (ROOT / "app/director/capabilities.py").read_text(encoding="utf-8").lower()
    qa = (ROOT / "app/qa/rendered_visual_qa.py").read_text(encoding="utf-8").lower()
    checks = {
        "generic scene has no topic/blueprint strings": not any(x in scene for x in KNOWN),
        "declarative recipe has no topic/blueprint strings": not any(x in recipe for x in KNOWN),
        "temporary unseen fixture test exists": "test_unseen_temporary_data_fixture_renders" in (ROOT / "tests/test_v14_hardening.py").read_text(encoding="utf-8"),
        "difference is declarative data": "scene.difference.v2" in (ROOT / "content/benchmark/content_director_v1/scene_specs.json").read_text(encoding="utf-8"),
        "scoring has no index bonus": "*index" not in engine.replace(" ", ""),
        "pairwise comparisons exist": "pairwise_tournament" in engine and "comparisons" in engine,
        "router has no render mode": "render_mode" not in router,
        "pixel occupancy is separate": "measured_width_fraction" in qa and "semantic_bbox" in qa,
        "generic scene parses": ast.parse(scene) is not None,
    }
    test_result = subprocess.run(["python", "-m", "pytest", "-q"], cwd=ROOT, env={**__import__("os").environ, "PYTHONPATH": "."}, text=True, capture_output=True)
    checks["full test suite passes"] = test_result.returncode == 0
    lines = [
        "# V1.4 Preflight",
        "",
        f"- Branch: `{command('git', 'branch', '--show-current')}`",
        f"- Actual HEAD: `{command('git', 'rev-parse', 'HEAD')}`",
        f"- Working tree: `{command('git', 'status', '--short') or 'clean'}`",
        "- Network work: **NOT STARTED before this gate**",
        "",
        "| Invariant | Result |",
        "|---|---|",
    ]
    lines.extend(f"| {name} | {'PASS' if result else 'FAIL'} |" for name, result in checks.items())
    lines += ["", "## Test output", "", "```text", test_result.stdout + test_result.stderr, "```", ""]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("\n".join(lines), encoding="utf-8")
    if not all(checks.values()):
        raise SystemExit("V1.4 preflight failed")


if __name__ == "__main__":
    main()
