# Audit

## Files opened (read)
- /home/user/Shape-Rotator/evals/runs/2026-12-26-text-arm-v2/hilbert_projection_theorem/report_v2/prompt.txt
- /home/user/Shape-Rotator/evals/runs/2026-12-26-text-arm-v2/hilbert_projection_theorem/report_v2/scene.py
- /home/user/Shape-Rotator/evals/runs/2026-12-26-text-arm-v2/hilbert_projection_theorem/report_v2/feedback.txt
- ManimCE source, all under /home/user/.venvs/shaperotator/lib/python3.12/site-packages/manim, read with grep/sed:
  - mobject/text/tex_mobject.py (font_size scaling, lines 55-130)
  - mobject/text/text_mobject.py (Text scaling and Pango size, around lines 575-615 and 815-860; TEXT2SVG_ADJUSTMENT_FACTOR)
  - mobject/svg/svg_mobject.py (default SVG sizing)
  - constants.py (DEFAULT_FONT_SIZE, SCALE_FACTOR_PER_FONT_POINT, buffs, DEFAULT_DOT_RADIUS)
  - mobject/mobject.py (move_to, next_to, to_corner/to_edge, set_z_index)
  - camera/camera.py (use_z_index)
  - mobject/geometry/arc.py (Dot/Circle constructor kwargs)
  - _config/default.cfg (grep for frame size; nothing matched)

## Files written
- scene.py (edited in place)
- edits.md, audit.md (this folder)
- work/scene_original.py (copy of the original scene)
- work/layout_model.py, work/search.py, work/search2.py, work/search3.py, work/diag.py, work/verify.py, work/verify2.py: numpy-only scratch geometry model and parameter searches. They do not import manim.
- work/__pycache__/ (created by Python when the scratch scripts imported layout_model)

## Commands run
- `ls -la report_v2 report_v2/work`
- `grep`/`sed -n` over the manim source files listed above (read-only)
- `/home/user/.venvs/shaperotator/bin/python -I layout_model.py` (in work/)
- `timeout 600 .../python -I search.py 0.70` (in work/; timed out, no result)
- `.../python -I search2.py 0.70 -1.5 {-1.15,-1.05,-0.95}` (in work/)
- `python3 -` (a heredoc that wrote work/search3.py from search2.py)
- `.../python -I search3.py` with several (K, Sx, Sy, caption-buff) settings (in work/)
- `.../python -I diag.py` (in work/; failed once on a split bug, fixed with `sed -i`, then rerun)
- `.../python -I verify.py` and `.../python -I verify2.py` (in work/; `sed -i` changed pbuff in verify.py)
- `.../python -I -` (a heredoc that measured how long p waits at each corner, in work/)
- `cp scene.py work/scene_original.py`
- `/home/user/.venvs/shaperotator/bin/python -m py_compile scene.py`, which passed. This created report_v2/__pycache__/, which I removed with `rm -r __pycache__`.
- `diff -u work/scene_original.py scene.py`
- `grep -n ... scene.py` (to get line numbers for edits.md)
- No render. Nothing that imports manim was run.
