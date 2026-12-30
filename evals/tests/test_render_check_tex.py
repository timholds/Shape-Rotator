"""In-process tests for how render_check measures TeX glyphs: the DVI reader, the font map and its caches, and the
glyph tags. They compile a few formulas with LaTeX (a few seconds).

Run from the repo root:  python -m pytest evals/tests -q
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import render_check as rc  # noqa: E402

manim = pytest.importorskip("manim")


@pytest.fixture
def tex(tmp_path, monkeypatch):
    """Make TeX mobjects into a fresh tex dir that keeps each DVI, as render_check does, with empty font caches."""
    monkeypatch.setattr(rc, "_SVG_FONTS", {})
    monkeypatch.setattr(rc, "_SVG_COMPILER", {})
    monkeypatch.setattr(rc, "_TEX_UNREAD", set())
    with manim.tempconfig({"tex_dir": str(tmp_path), "media_dir": str(tmp_path / "media"), "no_latex_cleanup": True}):
        def make(cls, *args, **kwargs):
            mob = getattr(manim, cls)(*args, **kwargs)
            rc._tag_glyphs(mob)
            return mob
        yield make


def test_the_dvi_says_which_font_and_size_each_glyph_is(tex):
    mob = tex("MathTex", r"x^2 + \tfrac{1}{16} = \frac{a}{b}")
    svg = Path(mob.file_name)
    fonts = rc._glyph_fonts(svg.read_text(), svg.with_suffix(".dvi").read_bytes())
    assert set(fonts.values()) == {("cmmi", 10.0), ("cmr", 10.0), ("cmr", 7.0)}


def test_a_formula_is_as_small_as_its_smallest_glyph(tex):
    # x^2 at 24: the x draws like Text at 16.3, the 2 (7 pt) like Text at 11.4
    assert rc._draws_as(tex("MathTex", "x^2", font_size=24), 24.0) == (11.4, 7.0)
    # second-order scripts are set at 5 pt
    assert rc._draws_as(tex("MathTex", "x_{i_j}", font_size=48), 48.0) == (16.3, 5.0)


def test_a_fraction_bar_is_not_an_unknown_glyph(tex):
    # an unknown glyph would add the mobject's own size (here 1.0) to the measure
    assert rc._draws_as(tex("MathTex", r"\tfrac{1}{2}", font_size=40), 1.0) == (19.0, 7.0)


@pytest.mark.parametrize("formula", [r"36^\circ", r"36^{\circ}", "f'(x)"])
def test_degree_signs_and_primes_are_small_by_design(tex, formula):
    assert rc._draws_as(tex("MathTex", formula, font_size=30), 30.0) == (20.4, 10.0)


def test_numbers_are_measured_by_their_digits(tex):
    number = manim.DecimalNumber(0.5, font_size=20)
    for digit in number.submobjects:
        rc._tag_glyphs(digit)
    assert rc._draws_as(number, 20.0) == (13.6, 10.0)


def test_fonts_are_read_from_the_tex_when_the_dvi_is_gone_and_then_from_a_sidecar(tex, monkeypatch):
    # an SVG from the shared cache has no DVI; its .tex is compiled again once, and the fonts are saved beside it
    mob = tex("MathTex", "x^2", font_size=24)
    svg = Path(mob.file_name)
    svg.with_suffix(".dvi").unlink()
    assert rc._draws_as(mob, 24.0) == (11.4, 7.0)
    side = svg.with_name(svg.stem + ".fonts.json")
    assert side.exists() and not svg.with_suffix(".dvi").exists()
    svg.with_suffix(".tex").unlink()
    monkeypatch.setattr(rc, "_SVG_FONTS", {})
    assert rc._draws_as(mob, 24.0) == (11.4, 7.0)


def test_unreadable_fonts_fall_back_to_the_mobject_size(tex):
    mob = tex("MathTex", "x^2", font_size=24)
    svg = Path(mob.file_name)
    for suffix in (".dvi", ".tex"):
        svg.with_suffix(suffix).unlink()
    assert rc._draws_as(mob, 24.0) == (16.3, None)
    assert rc._TEX_UNREAD == {str(svg)}


def test_a_glyph_reshaped_unevenly_is_unknown(tex):
    mob = tex("MathTex", "x^2", font_size=24)
    superscript = mob[0][1]
    superscript.stretch(2, dim=0)
    assert rc._glyph_size(superscript) is None
    assert rc._draws_as(mob, 24.0)[0] == 16.3  # the x, and the mobject's own size for the unknown glyph


def test_a_scaled_formula_is_measured_at_its_new_size(tex):
    mob = tex("MathTex", "x^2", font_size=48)
    mob.scale(0.5)
    assert rc._draws_as(mob, 24.0) == (11.4, 7.0)


def test_a_transform_hands_on_the_target_glyphs(tex):
    source, target = tex("MathTex", "x", font_size=34), tex("MathTex", "x_{i}", font_size=34)
    animation = manim.Transform(source, target)
    animation.begin()
    animation.finish()
    rc._retag(animation)
    assert rc._draws_as(source, 34.0) == (16.2, 7.0)


def test_a_transform_from_copy_keeps_its_own_glyphs(tex):
    # TransformFromCopy animates the target from the source's shape back to its own
    source, target = tex("MathTex", "x_{i}", font_size=34), tex("MathTex", "y", font_size=34)
    animation = manim.TransformFromCopy(source, target)
    animation.begin()
    animation.finish()
    rc._retag(animation)
    assert rc._draws_as(target, 34.0) == (23.1, 10.0)


@pytest.mark.parametrize("text,is_number", [
    ("3", True), ("-0.5", True), ("−1", True), ("+2", True), (".5", True), ("1,000", True), ("90^\\circ", True),
    ("90^{\\circ}", True), ("45°", True), ("50\\%", True), ("100\\,\\%", True), ("$12$", True), ("3.", True),
    ("x", False), ("1/6", False), ("\\frac{1}{6}", False), ("10^{-3}", False), ("\\pm 1", False), ("1,2", False),
    ("2x", False), ("", False)])
def test_what_counts_as_a_number_on_its_own(text, is_number):
    assert rc._is_number_text(text) is is_number


def test_an_empty_formula_is_not_tagged(tex):
    # an empty part of a MathTex: no glyphs, so no height and no font_size; must not raise
    mob = tex("SingleStringMathTex", r"\quad")
    assert mob.family_members_with_points() == []
