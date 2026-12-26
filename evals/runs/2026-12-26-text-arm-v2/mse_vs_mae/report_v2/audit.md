# Audit

## Files opened (read)
- /home/user/Shape-Rotator/evals/runs/2026-12-26-text-arm-v2/mse_vs_mae/report_v2/prompt.txt
- /home/user/Shape-Rotator/evals/runs/2026-12-26-text-arm-v2/mse_vs_mae/report_v2/feedback.txt
- /home/user/Shape-Rotator/evals/runs/2026-12-26-text-arm-v2/mse_vs_mae/report_v2/scene.py
- manim source (read with grep/sed, under /home/user/.venvs/shaperotator/lib/python3.12/site-packages/manim):
  - mobject/text/tex_mobject.py (font_size scaling of SingleStringMathTex)
  - constants.py (SCALE_FACTOR_PER_FONT_POINT, DEFAULT_FONT_SIZE, START_X/Y)
  - mobject/svg/svg_mobject.py (height/width handling)
  - mobject/text/text_mobject.py (Text scaling, TEXT2SVG_ADJUSTMENT_FACTOR)
  - mobject/graphing/coordinate_systems.py (add_coordinates, Axes defaults, get_axis_labels / _get_axis_label)
  - mobject/graphing/number_line.py (get_number_mobject, add_numbers, get_tick_range)
  - mobject/mobject.py (shift_onto_screen, next_to)

## Files written
- work/fits.py, work/geom.py (scratch geometry scripts, numpy/scipy only, no manim)
- work/scene_orig.py (copy of the original scene.py)
- scene.py (edited in place), edits.md, audit.md

## Commands run
1. `cd report_v2 && ls -la . work && cat -n feedback.txt`
2. `cd .../site-packages/manim && grep -n "SCALE_FACTOR_PER_FONT_POINT\|font_size\b" mobject/text/tex_mobject.py | head -40; grep -rn "SCALE_FACTOR_PER_FONT_POINT\s*=" constants.py; grep -n "def initial_height\|initial_height\|height=" mobject/text/tex_mobject.py | head`
3. `sed -n 55,130p mobject/text/tex_mobject.py; grep -n "height\|scale\|width" mobject/svg/svg_mobject.py | sed -n 1,60p`
4. `grep -n "TEXT_MOB_SCALE_FACTOR\|DEFAULT_FONT_SIZE\|TEXT2SVG_ADJUSTMENT_FACTOR\|START_X\|START_Y" constants.py mobject/text/text_mobject.py | head -30`
5. `sed -n 570,610p mobject/text/text_mobject.py; sed -n 815,860p mobject/text/text_mobject.py`
6. `grep -n "def add_coordinates" -A 60 mobject/graphing/coordinate_systems.py | ...`
7. `sed -n 444,455p mobject/graphing/coordinate_systems.py; grep ... mobject/graphing/number_line.py`
8. `sed -n 430,560p mobject/graphing/number_line.py`
9. `grep -n "numbers_to_exclude\|label_direction\|..." mobject/graphing/coordinate_systems.py; grep -n "def get_axis_labels" -A 40 ...; grep -n "def get_x_axis_label\|def get_y_axis_label\|def _get_axis_label" -A 45 ...`
10. `mkdir -p work && cat > work/fits.py ... && /home/user/.venvs/shaperotator/bin/python -I fits.py` (numpy/scipy: fit lines and residuals)
11. `grep -n "def get_tick_range" -A 25 mobject/graphing/number_line.py; grep -n "def shift_onto_screen" -A 15 mobject/mobject.py; grep -n "def next_to" -A 50 mobject/mobject.py | grep ...`
12. `cp scene.py work/scene_orig.py && python3 - <<EOF ... EOF` (string replacements in scene.py, no manim import) `&& python -m py_compile scene.py && diff work/scene_orig.py scene.py`
13. `cat > work/geom.py ... && /home/user/.venvs/shaperotator/bin/python -I geom.py` (numpy only: checks the \hat y_1 label box against the three balls)
14. `cat > edits.md ...; cat > audit.md ...; python -m py_compile scene.py`

No render was run and no code imported manim.
