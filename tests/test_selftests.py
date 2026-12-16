# SPDX-FileCopyrightText: 2026 Churui Huang
# SPDX-License-Identifier: MIT

"""Self-tests, PDF integrity, composite-audit and skill-metadata checks.

Each self-test runs in a fresh directory, exactly as a user would run it, so a
broken import, a renamed helper or a failing export surfaces here.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys

import pytest

from support import PRODUCTION_ASSETS, ROOT, pdf_fonts

SELF_TESTS = {
    "nature_style.py": ["pdf/demo_figure.pdf", "svg/demo_figure.svg",
                        "png/demo_figure.png"],
    "nature_panels.py": ["demo_panels.png", "demo_panels_timeline.png"],
    "nature_quadrant.py": ["demo_quadrant.png"],
}


def _run(script, cwd):
    env = {**os.environ, "MPLBACKEND": "Agg"}
    return subprocess.run([sys.executable, str(PRODUCTION_ASSETS / script)],
                          cwd=cwd, env=env, capture_output=True, text=True,
                          timeout=600)


@pytest.mark.parametrize("script, outputs", SELF_TESTS.items(),
                         ids=list(SELF_TESTS))
def test_self_test_writes_its_outputs(script, outputs, tmp_path):
    result = _run(script, tmp_path)
    assert result.returncode == 0, result.stdout + result.stderr
    for out in outputs:
        assert (tmp_path / out).stat().st_size > 0, out


def test_style_pdf_keeps_text_as_embedded_truetype_and_exact_width(tmp_path):
    # spec.md: pdf.fonttype = 42 is required -- Type 3 turns text into outlines
    # that no one can edit, and an unembedded font renders as a substitute.
    # workflow.md: 1:1 export keeps exact 180 mm width without tight-bbox drift.
    assert _run("nature_style.py", tmp_path).returncode == 0
    pdf_path = tmp_path / "pdf" / "demo_figure.pdf"
    fonts = pdf_fonts(pdf_path)
    assert fonts, "no fonts found in the exported PDF"
    for name, (subtype, embedded) in fonts.items():
        assert subtype != "/Type3", f"{name} exported as Type 3"
        assert embedded, f"{name} is not embedded"

    sys.path.insert(0, str(PRODUCTION_ASSETS))
    import nature_style  # noqa: E402
    w_mm, h_mm = nature_style.pdf_size_mm(pdf_path)
    assert abs(w_mm - 180.0) < 0.5, f"PDF width drifted to {w_mm:.2f} mm"
    assert abs(h_mm - 72.0) < 0.5, f"PDF height drifted to {h_mm:.2f} mm"


def test_audit_figure_catches_font_bounds_nonuniformity_and_width_drift(tmp_path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sys.path.insert(0, str(PRODUCTION_ASSETS))
    import nature_style as ns  # noqa: E402

    # Clean 1:1 composite passes with 0 violations and uniform ticks/labels
    ns.set_outdir(tmp_path)
    fig, spec = ns.new_figure("double", height_mm=65)
    ax1, ax2 = fig.subplots(1, 2)
    ax1.plot([0, 1], [0, 1])
    ax2.plot([0, 1], [1, 0])
    ax1.set_xlabel("X one")
    ax2.set_xlabel("X two")
    ns.label_panels(fig, [ax1, ax2])
    ns.save_all("clean_fig", fig, spec=spec, audit=False)
    rep, violations = ns.audit_figure(
        fig, spec=spec, pdf_path=tmp_path / "pdf" / "clean_fig.pdf",
        verbose=False,
    )
    assert violations == 0
    assert rep["uniform_ticks"] is True
    assert rep["uniform_labels"] is True

    # Non-uniform tick size + below-floor text gets caught
    ax2.tick_params(labelsize=9.0)
    ax1.text(0.5, 0.5, "too small", fontsize=3.5)
    rep2, violations2 = ns.audit_figure(fig, spec=spec, verbose=False)
    assert violations2 >= 1
    assert rep2["uniform_ticks"] is False

    # Silent width drift from tight=True with protruding text gets caught
    ax2.text(1.5, 0.5, "protruding outside canvas" * 2,
             transform=ax2.transAxes, fontsize=7.0)
    ns.save_all("drifted_fig", fig, spec=spec, tight=True, audit=False)
    rep3, violations3 = ns.audit_figure(
        fig, spec=spec, pdf_path=tmp_path / "pdf" / "drifted_fig.pdf",
        verbose=False,
    )
    assert rep3["width_drift"] > 0.02
    assert violations3 >= 1
    plt.close(fig)


def test_label_panels_aligns_across_equal_aspect_panels():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    sys.path.insert(0, str(PRODUCTION_ASSETS))
    import nature_style as ns  # noqa: E402

    fig, _ = ns.new_figure("double", height_mm=90)
    axes = fig.subplots(2, 2).ravel()
    for ax in axes:
        ax.plot([0, 1], [0, 1])
    # Square aspect shrinks axes[3] inside its GridSpec slot
    axes[3].set_aspect("equal")

    placed = ns.label_panels(fig, axes)
    assert [t.get_text() for t in placed] == ["a", "b", "c", "d"]
    ys = [t.get_position()[1] for t in placed]
    xs = [t.get_position()[0] for t in placed]
    assert abs(ys[0] - ys[1]) < 1e-6, "row 0 letters not aligned"
    assert abs(ys[2] - ys[3]) < 1e-6, "row 1 letters not aligned across equal-aspect panel"
    assert abs(xs[0] - xs[2]) < 1e-6, "col 0 letters not aligned"
    assert abs(xs[1] - xs[3]) < 1e-6, "col 1 letters not aligned"
    plt.close(fig)


def test_map_module_imports_without_cartopy():
    # nature_map.py has no self-test (it needs real coordinates), but its
    # cartopy and geopandas imports are deferred, so the module must import
    # on a plain matplotlib install.
    code = f"import sys; sys.path.insert(0, {str(PRODUCTION_ASSETS)!r}); import nature_map"
    result = subprocess.run([sys.executable, "-c", code],
                            capture_output=True, text=True, timeout=120)
    assert result.returncode == 0, result.stderr


@pytest.mark.parametrize("skill_dir", ["chart-type-chooser", "nature-figure-production"])
def test_skill_frontmatter_openai_yaml_and_links(skill_dir):
    base = ROOT / skill_dir
    text = (base / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"^---\r?\n(.*?)\r?\n---", text, re.S)
    assert m, f"missing YAML frontmatter in {skill_dir}/SKILL.md"
    fm = m.group(1)

    name_m = re.search(r"^name:\s*(\S+)\s*$", fm, re.M)
    assert name_m and name_m.group(1) == skill_dir

    # Extract folded or inline description and verify <= 1,024 chars
    desc_m = re.search(r"^description:\s*>-\r?\n((?:[ \t]+.*\r?\n)+)", fm, re.M)
    assert desc_m, f"missing description in {skill_dir}/SKILL.md"
    desc = " ".join(line.strip() for line in desc_m.group(1).splitlines())
    assert 0 < len(desc) <= 1024, f"{skill_dir} description length {len(desc)} > 1024"

    # Codex default prompt mentions $<skill-name>
    yaml_text = (base / "agents" / "openai.yaml").read_text(encoding="utf-8")
    assert f"${skill_dir}" in yaml_text

    # Every relative markdown link in SKILL.md resolves to an existing file
    for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", text):
        if link.startswith(("http://", "https://", "#")):
            continue
        target = link.split("#", 1)[0]
        assert (base / target).exists(), f"broken link {link!r} in {skill_dir}/SKILL.md"
