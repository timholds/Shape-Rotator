# audit.md

Paths are relative to `/home/user/Shape-Rotator/evals/runs/2026-12-25-fresh-revisers/gradient_sharpness/report_sheet` unless they are absolute. SCRATCH = `/tmp/claude-0/s/432046582123/scratchpad`.

## Files opened
- `scene.py` (read, then edited in place)
- `feedback.txt`
- `contact_sheet.png`
- Enlarged crops of contact-sheet cells that I made in SCRATCH/cells: `c06.png`, `c09.png`, `c16.png`, `c25.png`, `c27.png`
- My own scratch scripts: SCRATCH/calc/geom.py and SCRATCH/calc/labels.py (numpy only, no manim)
- ManimCE source, read with grep, under /home/user/.venvs/shaperotator/lib/python3.12/site-packages/manim:
  - `mobject/geometry/shape_matchers.py` (BackgroundRectangle default buff)
  - `mobject/mobject.py` (add_background_rectangle, set_y / get_y / match_y)
  - `mobject/graphing/coordinate_systems.py` (Axes.plot x_range handling)
- `prompt.txt` is in the folder but I did not open it.

## Commands run
1. `ls -la <folder>`
2. `ls /home/user/.venvs/shaperotator/bin/ | head -50; /home/user/.venvs/shaperotator/bin/python -c "import PIL; print(PIL.__version__)"; python3 -c "import PIL; print(PIL.__version__)"`. This listed the venv's bin directory, which is outside the folder and outside the manim source tree, to find a Python with Pillow. It also checked the Pillow version.
3. `mkdir -p SCRATCH/cells && python3 -I -c "<PIL: crop each contact-sheet cell and upscale 3x into SCRATCH/cells>"`
4. Wrote SCRATCH/calc/geom.py with a heredoc and ran `python3 -I SCRATCH/calc/geom.py`. It uses numpy only, to get the contour, start-point and GD-path extents in axis coordinates.
5. Wrote SCRATCH/calc/labels.py with a heredoc and ran `python3 -I SCRATCH/calc/labels.py`. It uses numpy only, to get label-box clearance from the contours, arrows and axes for candidate placements.
6. `sed -i ... SCRATCH/calc/labels.py && python3 -I SCRATCH/calc/labels.py` re-ran the check for the chosen 8 x 4.8 axes geometry.
7. `grep -n ...` over the three manim source files listed above.
8. `python -m py_compile scene.py && cat -n scene.py | sed -n '34,125p'; git -C /home/user/Shape-Rotator status --short -- <folder>; ls __pycache__`. This is a syntax check (OK) plus a listing of the edited lines. The git status touched only this folder's path and showed that scene.py was modified.
9. `rm -r __pycache__ && ls -la`. This removed the bytecode cache that step 8's py_compile had created in the folder.
10. Edited `scene.py` with four exact-string replacements, and wrote `edits.md` and `audit.md`.

I did not render, run manim or render_check, or import manim.
