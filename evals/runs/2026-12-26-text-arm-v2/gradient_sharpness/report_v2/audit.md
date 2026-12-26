# Audit

## Files opened
- /home/user/Shape-Rotator/evals/runs/2026-12-26-text-arm-v2/gradient_sharpness/report_v2/prompt.txt
- /home/user/Shape-Rotator/evals/runs/2026-12-26-text-arm-v2/gradient_sharpness/report_v2/scene.py (read, then edited in place)
- /home/user/Shape-Rotator/evals/runs/2026-12-26-text-arm-v2/gradient_sharpness/report_v2/feedback.txt
- ManimCE source, read only, under /home/user/.venvs/shaperotator/lib/python3.12/site-packages/manim:
  - mobject/text/tex_mobject.py (how font_size scales Tex)
  - constants.py (DEFAULT_FONT_SIZE, SCALE_FACTOR_PER_FONT_POINT, buff constants)
  - mobject/svg/svg_mobject.py (SVG import units and scaling)
  - mobject/text/text_mobject.py (Text scale constants)
  - mobject/geometry/shape_matchers.py (BackgroundRectangle default buff)
  - mobject/mobject.py (add_background_rectangle, arrange, set_x / set_coord / get_coord)
- Created: edits.md and audit.md in this folder.

## Commands run
1. `cd .../report_v2 && ls -la && ls -la work`
2. `cd .../site-packages/manim && grep -n "font_size\|SCALE_FACTOR\|initial_height\|def __init__" mobject/text/tex_mobject.py | head -60; grep -rn "SCALE_FACTOR_PER_FONT_POINT\|DEFAULT_FONT_SIZE" constants.py`
3. `cd .../site-packages/manim && sed -n 55,130p mobject/text/tex_mobject.py; grep -n "height\|scale" mobject/svg/svg_mobject.py | head -40`
4. `cd .../site-packages/manim && sed -n 95,135p mobject/svg/svg_mobject.py; grep -n "def generate_mobject\|def get_mobjects_from\|ppi\|Matrix\|transform\|SVG(" mobject/svg/svg_mobject.py | head -30`
5. `cd .../site-packages/manim && sed -n 190,260p mobject/svg/svg_mobject.py`
6. `cd .../site-packages/manim && grep -n "TEXT_MOB_SCALE_FACTOR\|TEXT2SVG_ADJUSTMENT_FACTOR\|DEFAULT_LINE_SPACING_SCALE\|line_spacing" mobject/text/text_mobject.py | head -30; grep -n "TEXT_MOB_SCALE_FACTOR\|TEXT2SVG\|DEFAULT_STROKE_WIDTH\|MED_LARGE_BUFF\|SMALL_BUFF\|MED_SMALL_BUFF\|DEFAULT_MOBJECT_TO_EDGE" constants.py`
7. `cd .../site-packages/manim && grep -n "class BackgroundRectangle" -A 45 mobject/geometry/shape_matchers.py | grep -n "buff\|def __init__\|opacity"; grep -n "def add_background_rectangle" -A 30 mobject/mobject.py | head -45`
8. `cd .../site-packages/manim && grep -n "    def arrange(" -A 40 mobject/mobject.py | ...; grep -n "    def set_x" -A 4 mobject/mobject.py`
9. `cd .../site-packages/manim && grep -n "    def set_coord\|    def get_coord" -A 8 mobject/mobject.py | head -30`
10. Four in-place edits to scene.py, made with the Edit tool.
11. `cd .../report_v2 && python -m py_compile scene.py && echo OK && sed -n 34,60p scene.py && sed -n 70,100p scene.py && sed -n 108,118p scene.py; find . -name "__pycache__" -maxdepth 1`. Result: OK. It found the `__pycache__/` that py_compile had made.
12. `cd .../report_v2 && rm -rf __pycache__ && grep -n "<edited-line patterns>" scene.py && ls -la`. This removed the py_compile byproduct and listed the edited line numbers for edits.md.

Nothing rendered, no manim run, no render_check, and no code that imports manim. No scratch files were needed, so work/ is untouched.
