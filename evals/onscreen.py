"""Read numbers and numeric equations from on-screen text (TeX or plain), without a model.

Only fully numeric expressions are evaluated; anything with a variable or an unknown command is skipped.
Each value carries the rounding error its printed digits allow: 0.33 stands for 0.33 +/- 0.005.
"""
import ast
import math
import operator
import re

_TEX = [(r"\\(left|right|big|Big|bigg|Bigg|displaystyle|textstyle|,|;|:|!| )", ""), (r"\\[dt]frac", r"\\frac"),
        (r"\\frac\s*(\d)\s*(\d)", r"\\frac{\1}{\2}"), (r"\\sqrt\s*(\d)", r"\\sqrt{\1}"),
        (r"\\(cdot|times)(?![a-zA-Z])|[·×]", "*"), (r"\\pi(?![a-zA-Z])|π", " pi "), (r"\\%|%", " pct "),
        (r"\^\s*\{?\\circ\}?|°", ""), (r"÷", "/"), (r"[−–]", "-"), (r"²", "**2"), (r"³", "**3"),
        (r"(?<=\d),(?=\d{3}(?!\d))|\{,\}", ""), (r"\^", "**")]
_NUMBER = r"\d+(?:\.\d+)?|\.\d+"
_ALLOWED = re.compile(rf"(?:{_NUMBER}|pi|sqrt|pct|\*\*|[-+*/()\s])+")
_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
        ast.Pow: lambda a, b: float(a) ** b, ast.USub: operator.neg, ast.UAdd: operator.pos}
# Where one statement ends and the next begins. A side of an equation never reaches across these.
_BREAKS = re.compile(r"\\(?:Rightarrow|Longrightarrow|implies|iff|to|quad|qquad|leq?|geq?|neq?|\\)(?![a-zA-Z])"
                     r"|[<>≤≥≠→⇒;$\n&]|,(?!\d{3}(?!\d))|(?<!\.)\.\s|:\s")
_MODULAR = re.compile(r"(?<![a-zA-Z])[bp]?mod(?![a-zA-Z])")
_MIXED = re.compile(r"\d\s*\\[dt]?frac\s*\{?\d")  # 3\frac{1}{2} is 3.5 to one reader and 3/2 to another


def _to_python(text: str) -> str | None:
    for pattern, new in _TEX:
        text = re.sub(pattern, new, text)
    while (new := re.sub(r"\\sqrt\s*\{([^{}]*)\}", r" sqrt(\1)",
                         re.sub(r"\\frac\s*\{([^{}]*)\}\s*\{([^{}]*)\}", r"((\1)/(\2))", text))) != text:
        text = new
    text = text.replace("{", "(").replace("}", ")").strip()
    if not re.search(r"\d|pi", text) or not _ALLOWED.fullmatch(text) or re.search(r"[\d.]\s+[\d.]", text):
        return None
    text = re.sub(r"\s*pct", "/100", text)
    return re.sub(r"(\d|\)|pi)\s*(?=\(|sqrt|pi)|\)\s*(?=\d)", lambda m: m.group(0) + "*", text)


def _run(node, shift: dict[int, float]) -> float:
    if isinstance(node, ast.Constant):
        return node.value + shift.get(id(node), 0)
    if isinstance(node, ast.Name) and node.id == "pi":
        return math.pi
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "sqrt":
        return math.sqrt(_run(node.args[0], shift))
    if isinstance(node, ast.BinOp):
        return _OPS[type(node.op)](_run(node.left, shift), _run(node.right, shift))
    return _OPS[type(node.op)](_run(node.operand, shift))


def evaluate(text: str, rounded_ints: bool = False) -> tuple[float, float] | None:
    """(value, rounding error) of a numeric expression, or None. An integer is exact unless rounded_ints."""
    source = None if _MIXED.search(text) else _to_python(text)
    if source is None:
        return None
    try:
        tree = ast.parse(source.strip(), mode="eval").body
        value = _run(tree, {})
        error = 1e-9 * max(1.0, abs(value))
        for n in ast.walk(tree):
            if isinstance(n, ast.Constant):
                printed = ast.get_source_segment(source.strip(), n)
                places = len(printed.partition(".")[2])
                if places or (rounded_ints and n is tree):
                    error += abs(_run(tree, {id(n): 0.5 * 10.0 ** -places}) - value)
                elif rounded_ints and source.strip() == f"{printed}/100":  # "about 9%"
                    error += 0.005
    except (SyntaxError, ValueError, ZeroDivisionError, OverflowError, KeyError, TypeError, IndexError,
            AttributeError, RecursionError):
        return None
    return (value, error) if isinstance(value, (int, float)) and math.isfinite(value) else None


def _agree(printed: float, true: float, error: float) -> bool:
    """Whether printed is true rounded, or cut off (then it is the smaller one, by up to a whole last digit)."""
    short = abs(true) - abs(printed)
    return abs(true - printed) <= error or (true * printed > 0 and 0 <= short <= 2 * error)


def false_equations(text: str) -> tuple[int, list[str]]:
    """How many numeric equations the text states, and the ones that are false beyond rounding."""
    n, wrong = 0, []
    if _MODULAR.search(text):  # 7 * 15 = 1 (mod 26) is true
        return n, wrong
    for part in _BREAKS.split(text):
        sides = re.split(r"(=|\\approx|≈)", part)
        for left, sign, right in zip(sides[::2], sides[1::2], sides[2::2]):
            a, b = evaluate(left, sign != "="), evaluate(right, sign != "=")
            degrees = [bool(re.search(r"\\circ|°", side)) for side in (left, right)]
            if a and b and degrees[0] == degrees[1]:  # 180° = pi is a change of units, not a false equation
                n += 1
                printed, true = sorted((a, b), key=lambda v: -v[1])
                if not _agree(printed[0], true[0], a[1] + b[1]):
                    wrong.append(f"{left.strip()} {sign} {right.strip()}")
    return n, wrong


def shows(text: str, answer: float) -> bool:
    """Whether the text shows the answer: a number, a fraction, or an exact form with a root or pi in it.
    Unfinished arithmetic does not count: 3 * 4 - 1 is not showing 11.
    A whole number of three or more digits also shows the answer that rounds to it: 226 for 226.19."""
    found = [evaluate(side) for part in _BREAKS.split(text) for side in re.split(r"=|\\approx|≈", part)
             if re.search(r"sqrt|pi|π", side)]
    plain = re.sub(r"(?<=\d),(?=\d{3}(?!\d))|\{,\}", "", re.sub(r"[−–]", "-", text))
    found += [evaluate(m) for m in re.findall(rf"\\[dt]?frac\{{[^{{}}]*\}}\{{[^{{}}]*\}}|\d+/\d+", text)]
    for m in re.finditer(rf"(-\s*)?(?<![\d.])({_NUMBER})(?![\d]|\.\d)(\s*\\?%)?", plain):
        found.append(evaluate(m.group(0)))
        found.append(evaluate(m.group(2) + (m.group(3) or "")))  # the "-" may be a minus sign: 5 - 3
    for hit in found:
        # an exact value, or one with enough digits: 0.3 is too coarse to count as 1/3
        if hit and _agree(hit[0], answer, hit[1]) and hit[1] <= max(1e-6, 0.05 * abs(answer)):
            return True
        if hit and abs(hit[0] - answer) <= 1e-9 * max(1.0, abs(answer)):  # 0.6 for exactly 3/5
            return True
        if hit and abs(hit[0]) >= 100 and hit[0] == int(hit[0]) and abs(hit[0] - answer) <= 0.5:
            return True
    return False
