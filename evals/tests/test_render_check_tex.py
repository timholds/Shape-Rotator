"""In-process tests for how render_check measures TeX glyphs: the DVI reader, the glyph map and its caches, the
glyph tags, and the kind of each small glyph. They compile a few formulas with LaTeX (a few seconds).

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
    """Make TeX mobjects into a fresh tex dir that keeps each DVI, as render_check does, with empty glyph caches."""
    monkeypatch.setattr(rc, "_SVG_GLYPHS", {})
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
    uses = [(int(index), int(code)) for index, code in rc._USE.findall(svg.read_text())]
    fonts, stacked = rc._glyph_fonts(uses, svg.with_suffix(".dvi").read_bytes())
    assert set(fonts.values()) == {("cmmi", 10.0), ("cmr", 10.0), ("cmr", 7.0)}
    assert stacked == {3, 4, 5}  # of x 2 + 1 1 6 = a b: the digits of the \tfrac


def stacked_chars(mob) -> str:
    """The characters of a formula's DVI, each followed by * if it is stacked."""
    chars = rc._dvi_chars(Path(mob.file_name).with_suffix(".dvi").read_bytes())
    return " ".join(f"{chr(code) if 32 < code < 127 else code}{'*' if stacked else ''}" for *_, code, stacked in chars)


@pytest.mark.parametrize("formula,chars", [
    (r"\tfrac{1}{2} x_1", "1* 2* x 1"),
    (r"\frac{a}{b_1}", "a b 1"),                                  # the index of a full-size fraction is not stacked
    (r"\tfrac{a}{b_1} = 8", "a* b* 1* = 8"),
    (r"\sqrt{c} + \tfrac{1}{\sqrt{5}}", "p c + 1* p* 5*"),         # p is the root sign: one in cmsy10, one in cmsy7
    (r"A = \begin{bmatrix} 2 & 0 \\ 0 & \frac12 \end{bmatrix}", "A = 20 2 0 0 1* 2* 21"),  # a matrix sets its fractions small
    (r"x^{\sqrt{2}} + \overline{y_3}", "x p 2* + y 3"),
    (r"\sum_{q \to p} a_q", "X q ! p a q"),                       # limits are scripts, not a stack with a rule
    (r"a \\ \tfrac{1}{2} c", "a 1* 2* c"),                       # the line above a small fraction is not in its box
])
def test_the_dvi_says_which_glyphs_are_stacked_at_script_size(tex, formula, chars):
    assert stacked_chars(tex("MathTex", formula)) == chars


def test_a_fraction_in_running_text_is_stacked(tex):
    assert stacked_chars(tex("Tex", r"half $\frac{1}{2}$ $x_1$")) == "h a l f 1* 2* x 1"


def test_a_formula_is_as_small_as_its_smallest_glyph(tex):
    # x^2 at 24: the x draws like Text at 16.3, the 2 (7 pt) like Text at 11.4
    assert rc._draws_as(tex("MathTex", "x^2", font_size=24), 24.0) == (11.4, 7.0, "script")
    # second-order scripts are set at 5 pt
    assert rc._draws_as(tex("MathTex", "x_{i_j}", font_size=48), 48.0) == (16.3, 5.0, "nested")


@pytest.mark.parametrize("cls,formula,size,expected", [
    ("MathTex", "x_1", 30, (14.3, 7.0, "script")),
    ("MathTex", r"\frac{\partial L}{\partial w_1}", 30, (14.3, 7.0, "script")),
    ("MathTex", r"\tfrac{1}{2}", 36, (17.1, 7.0, "fraction")),
    ("MathTex", r"\tfrac{\partial L}{\partial w_1}", 36, (12.2, 5.0, "fraction")),
    ("MathTex", r"e^{z_i}", 36, (12.2, 5.0, "nested")),
    ("Tex", r"{\small small} print", 28, (17.1, 9.0, "sized")),
    ("Tex", r"$x$ and $y$", 30, (20.4, 10.0, None)),
])
def test_each_small_glyph_has_a_kind(tex, cls, formula, size, expected):
    assert rc._draws_as(tex(cls, formula, font_size=size), float(size)) == expected


def test_the_glyph_that_counts_is_the_smallest_against_its_limit(tex):
    # at 36 the index (17.1 of 14) passes and the \tfrac (17.1 of 18) does not; at 26 both fail, the fraction by more
    for size, drawn in ((36, 17.1), (26, 12.4)):
        mob = tex("MathTex", r"x_1 + \tfrac{1}{2}", font_size=size)
        assert rc._draws_as(mob, float(size)) == (drawn, 7.0, "fraction")
    # x_1 at 26: the x (17.7 of 18) and the index (12.4 of 14) both fail, the index by more
    assert rc._draws_as(tex("MathTex", "x_1", font_size=26), 26.0) == (12.4, 7.0, "script")
    assert rc._min_size("script") == rc.MIN_SCRIPT_SIZE < rc._min_size("fraction") == rc._min_size(None) == rc.MIN_FONT_SIZE


def test_a_fraction_bar_is_not_an_unknown_glyph(tex):
    # an unknown glyph would add the mobject's own size (here 1.0) to the measure
    assert rc._draws_as(tex("MathTex", r"\tfrac{1}{2}", font_size=40), 1.0) == (19.0, 7.0, "fraction")


@pytest.mark.parametrize("formula", [r"36^\circ", r"36^{\circ}", "f'(x)"])
def test_degree_signs_and_primes_are_small_by_design(tex, formula):
    assert rc._draws_as(tex("MathTex", formula, font_size=30), 30.0) == (20.4, 10.0, None)


def test_numbers_are_measured_by_their_digits(tex):
    number = manim.DecimalNumber(0.5, font_size=20)
    for digit in number.submobjects:
        rc._tag_glyphs(digit)
    assert rc._draws_as(number, 20.0) == (13.6, 10.0, None)


def test_the_parts_of_a_split_formula_keep_their_place_in_the_whole(tex):
    # MathTex compiles each part alone to count its glyphs, then gives it the glyphs of the whole formula
    mob = tex("MathTex", r"\tfrac{1}{2}", "x_1", font_size=36)
    assert [rc._draws_as(part, 36.0) for part in mob] == [(17.1, 7.0, "fraction"), (17.1, 7.0, "script")]


def test_glyphs_out_of_the_svg_order_are_held_to_the_stricter_limit(tex):
    mob = tex("MathTex", "x_1", font_size=30)
    index = mob[0][1]
    index._rc_tex = (index._rc_tex[0], 0, *index._rc_tex[2:])  # the place of the x
    assert rc._draws_as(mob, 30.0) == (14.3, 7.0, "fraction")
    assert rc._TEX_UNREAD == {str(mob.file_name)}


def test_fonts_are_read_from_the_tex_when_the_dvi_is_gone_and_then_from_a_sidecar(tex, monkeypatch):
    # an SVG from the shared cache has no DVI; its .tex is compiled again once, and the fonts are saved beside it
    mob = tex("MathTex", "x^2", font_size=24)
    svg = Path(mob.file_name)
    svg.with_suffix(".dvi").unlink()
    assert rc._draws_as(mob, 24.0) == (11.4, 7.0, "script")
    side = svg.with_name(svg.stem + ".glyphs.json")
    assert side.exists() and not svg.with_suffix(".dvi").exists()
    svg.with_suffix(".tex").unlink()
    monkeypatch.setattr(rc, "_SVG_GLYPHS", {})
    assert rc._draws_as(mob, 24.0) == (11.4, 7.0, "script")


def test_the_sidecar_says_which_glyphs_are_stacked(tex, monkeypatch):
    mob = tex("MathTex", r"x_1 + \tfrac{1}{2}", font_size=36)
    svg = Path(mob.file_name)
    assert rc._draws_as(mob, 36.0) == (17.1, 7.0, "fraction")
    for suffix in (".dvi", ".tex"):
        svg.with_suffix(suffix).unlink()
    monkeypatch.setattr(rc, "_SVG_GLYPHS", {})
    assert rc._draws_as(mob, 36.0) == (17.1, 7.0, "fraction")
    assert rc._TEX_UNREAD == set()


def test_a_sidecar_of_the_earlier_form_is_not_read(tex):
    # a cache filled before glyphs had a kind holds <hash>.fonts.json; the DVI is read again and the new sidecar written
    mob = tex("MathTex", r"\tfrac{1}{2}", font_size=36)
    svg = Path(mob.file_name)
    svg.with_name(svg.stem + ".fonts.json").write_text('{"0": ["cmr", 7.0]}')
    assert rc._draws_as(mob, 36.0) == (17.1, 7.0, "fraction")
    assert svg.with_name(svg.stem + ".glyphs.json").exists()


def test_unreadable_fonts_fall_back_to_the_mobject_size(tex):
    mob = tex("MathTex", "x^2", font_size=24)
    svg = Path(mob.file_name)
    for suffix in (".dvi", ".tex"):
        svg.with_suffix(suffix).unlink()
    assert rc._draws_as(mob, 24.0) == (16.3, None, None)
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
    assert rc._draws_as(mob, 24.0) == (11.4, 7.0, "script")


def test_a_transform_hands_on_the_target_glyphs(tex):
    source, target = tex("MathTex", "x", font_size=34), tex("MathTex", "x_{i}", font_size=34)
    animation = manim.Transform(source, target)
    animation.begin()
    animation.finish()
    rc._retag(animation)
    assert rc._draws_as(source, 34.0) == (16.2, 7.0, "script")


def test_a_transform_from_copy_keeps_its_own_glyphs(tex):
    # TransformFromCopy animates the target from the source's shape back to its own
    source, target = tex("MathTex", "x_{i}", font_size=34), tex("MathTex", "y", font_size=34)
    animation = manim.TransformFromCopy(source, target)
    animation.begin()
    animation.finish()
    rc._retag(animation)
    assert rc._draws_as(target, 34.0) == (23.1, 10.0, None)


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
