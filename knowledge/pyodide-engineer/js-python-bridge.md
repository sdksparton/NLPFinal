# The JavaScript and Python bridge

Notes from the official Pyodide docs, stable (314.0.8), read 2026-11-30.

## Running Python

| Call | Description (quoted) |
| --- | --- |
| `pyodide.runPython(code, options)` | "Runs a string of Python code from JavaScript, using eval_code() to evaluate the code." |
| `pyodide.runPythonAsync(code, options)` | "Run a Python code string with top level await using eval_code_async() to evaluate the code." |
| `pyodide.pyimport(mod_name)` | "Imports a module and returns it." |

- Both return the value of the last expression in the code, translated to JavaScript.
- `runPython` is synchronous and blocks the page while it runs. `runPythonAsync` returns a promise and lets the Python code use `await`.
- `options.globals` picks the namespace the code runs in (see below).

## pyodide.globals

`pyodide.globals` is "An alias to the global Python namespace."

```js
let x = pyodide.globals.get("x");
pyodide.globals.set("x", 2);
```

Get a Python function and call it from JavaScript:

```js
let foo = pyodide.globals.get('foo');
foo();
foo.destroy();
```

## Which values convert by themselves

Implicit conversion happens for: `str`, `int`, `float`, `bool`, and `None`. A Python `str` comes back as a JavaScript string. Everything else is proxied:

- A Python object in JavaScript is a `PyProxy`.
- A JavaScript object in Python is a `JsProxy`.

## Explicit conversion

Python to JavaScript, from JavaScript: `proxy.toJs(options)`. "Converts the PyProxy into a JavaScript object as best as possible."

| Python | JavaScript (table in the 314.0.8 docs) |
| --- | --- |
| `list`, `tuple` | `Array` |
| `dict` | `Object` |
| `set` | `Set` |
| a buffer (`bytes`, numpy array) | `TypedArray` |

- "By default, the toJs() method does a recursive 'deep' conversion, to do a shallow conversion use `proxy.toJs({depth : 1})`."
- `dict_converter` option: "A function to be called on an iterable of pairs `[key, value]`". Example from the docs: `proxy.toJs({dict_converter : Object.fromEntries})`.
- Caution: older Pyodide versions converted `dict` to a JavaScript `Map`. The 314.0.8 table says `Object`, but the same page still has a sentence about passing `Object.fromEntries`. Do not depend on either behavior. Use the JSON string pattern below.

Python to JavaScript, from Python: `from pyodide.ffi import to_js`. It "behaves in much the same way" as `toJs()`.

JavaScript to Python: `pyodide.toPy(obj, options)` ("Convert a JavaScript object to a Python object as best as possible") or, in Python, `proxy.to_py()` (deep by default, `to_py(depth=1)` for shallow).

Python can also reach JavaScript directly:

```python
import js
js.document.title = 'New window title'
```

## Memory

"If the return value is a PyProxy, you must explicitly destroy it or else it will be leaked." Call `proxy.destroy()` when done. Strings and numbers are not proxies and need no cleanup.

## Passing a string in and getting JSON out (the PixelPulse pattern)

Do not paste user text into Python source code. Pass it as a variable. Two documented ways:

1. Set a global, then run code that reads it:

```js
pyodide.globals.set("review_text", textarea.value);
const json = pyodide.runPython(`
import json
json.dumps(analyze(review_text))
`);
const result = JSON.parse(json);
```

2. Use a private namespace (from the FAQ):

```js
let my_namespace = pyodide.toPy({ x: 2, y: [1, 2, 3] });
pyodide.runPython(
  `
  assert x == y[1]
  z = x ** x
  `,
  { globals: my_namespace }
);
my_namespace.get("z"); // ==> 4
```

Why return a JSON string: a `str` converts implicitly, so there is no `PyProxy` to destroy and no question about `Map` versus `Object`. `JSON.parse` then gives plain objects and arrays.

A third option is to fetch the function once and call it:

```js
const analyze = pyodide.globals.get("analyze_json"); // returns a JSON str
const result = JSON.parse(analyze(textarea.value));
```

Keep `analyze` for the life of the page, so there is nothing to destroy per call.

## Errors

A Python exception becomes a JavaScript error that `try`/`catch` can handle. The worker example in the docs does this and sends back `error.message`. In the other direction, "JavaScript errors are wrapped in a JsException."

## Output

Pass `stdout` and `stderr` callbacks to `loadPyodide`, or call `pyodide.setStdout()` / `pyodide.setStderr()`. Each callback is called once per line.

## Sources

- https://pyodide.org/en/stable/usage/type-conversions.html
- https://pyodide.org/en/stable/usage/api/js-api.html
- https://pyodide.org/en/stable/usage/faq.html
- https://pyodide.org/en/stable/usage/webworker.html
