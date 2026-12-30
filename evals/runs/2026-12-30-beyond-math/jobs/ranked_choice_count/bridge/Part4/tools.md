## render_scene

Render the complete scene file and run the layout checker on the render. Call it with the whole file each time you write or change the scene: only a file that has rendered counts, and the last one that rendered is the one kept. Returns the render's status, a traceback if it failed, the video length, and each layout defect with the scene.py line that caused it.

Input schema:
```json
{
 "type": "object",
 "properties": {
  "code": {
   "type": "string",
   "description": "The complete scene.py."
  }
 },
 "required": [
  "code"
 ],
 "additionalProperties": false
}
```

## lookup_manim

Look up a name in the installed ManimCE 0.19 (for example `Axes`, `Axes.plot`, `always_redraw`): its signature, base classes, methods and docstring, or the closest names if it does not exist. Call it when you are not sure that a class, method or argument exists in ManimCE, as opposed to manimgl, before you rely on it. It does not count as a render.

Input schema:
```json
{
 "type": "object",
 "properties": {
  "name": {
   "type": "string",
   "description": "A name in the manim package."
  }
 },
 "required": [
  "name"
 ],
 "additionalProperties": false
}
```
