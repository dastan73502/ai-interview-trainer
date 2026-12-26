// Runs the candidate's Python in a worker, so an endless loop cannot freeze the page.
import { loadPyodide } from "https://cdn.jsdelivr.net/npm/pyodide@314.0.8/pyodide.mjs";

const HARNESS = `
import contextlib, io, json, sys, traceback

def _plain(value):
    if isinstance(value, (list, tuple)):
        return [_plain(item) for item in value]
    return value

def _same(a, b):
    a, b = _plain(a), _plain(b)
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(map(_same, a, b))
    return isinstance(a, bool) == isinstance(b, bool) and a == b

def _short(value, limit=300):
    text = value if isinstance(value, str) else repr(value)
    return text if len(text) <= limit else text[:limit] + "..."

def _error(exc):
    lines = [f.lineno for f in traceback.extract_tb(exc.__traceback__) if f.filename == "solution.py"]
    message = str(exc)
    if isinstance(exc, SyntaxError) and exc.filename == "solution.py":
        lines, message = [exc.lineno], exc.msg
    where = f" (line {lines[-1]})" if lines else ""
    return _short(f"{type(exc).__name__}: {message}{where}")

def run_all(code, function, tests_json, on_test):
    space, results = {"__name__": "solution"}, []
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(code, "solution.py", "exec"), space)
        solve = space.get(function)
        if not callable(solve):
            raise NameError(f"The function {function} is missing. Keep its name.")
    except BaseException as exc:
        return json.dumps({"error": _error(exc)})
    for i, test in enumerate(json.loads(tests_json)):
        on_test(i)
        out, call = io.StringIO(), ", ".join(_short(arg) if not isinstance(arg, str) else repr(arg) for arg in test["args"])
        result = {"call": f"{function}({call})", "expected": _short(repr(test["expected"]))}
        try:
            with contextlib.redirect_stdout(out):
                got = solve(*test["args"])
            result |= {"passed": _same(got, test["expected"]), "got": _short(repr(got))}
        except BaseException as exc:
            result |= {"passed": False, "got": _error(exc)}
        results.append(result | {"printed": _short(out.getvalue(), 1000)})
    return json.dumps({"results": results})
`;

let python = null;
try {
  python = await loadPyodide();
  python.runPython(HARNESS);
  postMessage({ type: "ready" });
} catch (error) {
  postMessage({ type: "failed", message: String(error) });
}

onmessage = ({ data }) => {
  const runAll = python.globals.get("run_all");
  const output = runAll(data.code, data.function, JSON.stringify(data.tests), (index) => postMessage({ type: "test", index }));
  postMessage({ type: "done", output: JSON.parse(output) });
};
