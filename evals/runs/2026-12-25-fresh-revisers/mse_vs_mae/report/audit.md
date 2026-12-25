# Audit

## Files opened
- /home/user/Shape-Rotator/evals/runs/2026-12-25-fresh-revisers/mse_vs_mae/report/feedback.txt
- /home/user/Shape-Rotator/evals/runs/2026-12-25-fresh-revisers/mse_vs_mae/report/prompt.txt (it is in the task folder; it holds a copy of the task instructions)
- /home/user/Shape-Rotator/evals/runs/2026-12-25-fresh-revisers/mse_vs_mae/report/scene.py (read, then edited in place)
- manim source, read only (under /home/user/.venvs/shaperotator/lib/python3.12/site-packages/manim):
  - mobject/graphing/coordinate_systems.py (get_x_axis_label / get_y_axis_label / _get_axis_label, Axes defaults incl. numbers_to_exclude, Axes.get_axis_labels)
  - mobject/graphing/number_line.py (get_tick_range, NumberLine defaults: number font_size 36, line_to_number_buff)
  - scene/scene.py (add / remove / add_foreground_mobjects / bring_to_front)
  - camera/camera.py, renderer/cairo_renderer.py, utils/family.py (grep for use_z_index)
  - mobject/mobject.py (set_z_index)
  - constants.py, mobject/text/text_mobject.py, mobject/text/tex_mobject.py (grep for text scale constants)
  - mobject/text/numbers.py (grep for DecimalNumber.set_value edge_to_fix)

## Files written
- scene.py (edited), edits.md, audit.md (this folder)

## Commands run
1. `ls -la <report folder>`
2. `cat feedback.txt; cat prompt.txt; cat -n scene.py` (in the report folder)
3. `/home/user/.venvs/shaperotator/bin/python -I -c "<numpy + scipy copy of fit()>"`, run in the scratchpad /tmp/claude-0/s/432046582123/scratchpad. It computes the L1/L2/Linf fit lines and the residual vector. It does not import manim or scene.py. Purpose: check that the fit lines stay inside the axes' y-range.
4. `grep -n ... coordinate_systems.py; grep -n ... number_line.py`
5. `grep -n ... scene/scene.py`
6. `sed -n 255,400p / 1900,1945p / 2210,2250p coordinate_systems.py`
7. `grep -n "def get_tick_range" -A 25 number_line.py; sed -n 150,215p number_line.py`
8. `sed -n 470,540p; sed -n 700,800p scene/scene.py`
9. `grep -n use_z_index camera.py cairo_renderer.py family.py; grep -n "def set_z_index" -A 30 mobject.py`
10. `grep -n "TEXT2SVG_ADJUSTMENT_FACTOR|TEXT_MOB_SCALE_FACTOR|SCALE_FACTOR_PER_FONT_POINT" constants.py text_mobject.py tex_mobject.py; grep -n "def set_value" -A 40 numbers.py | grep move_to/edge_to_fix`
11. `sed -n 2250,2275p coordinate_systems.py; python -m py_compile scene.py; git -C /home/user/Shape-Rotator diff --stat -- <report>/scene.py`
12. `git diff -U0 -- scene.py` (in the report folder)

No rendering. Nothing ran manim or imported it.
