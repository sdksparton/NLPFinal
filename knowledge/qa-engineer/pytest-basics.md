# pytest basics

Notes from the official pytest documentation (stable), read 2026-11-30.

## Test discovery

From "Conventions for Python test discovery":

- "If no arguments are specified then collection starts from `testpaths` (if configured) or the current directory."
- "Recurse into directories, unless they match `norecursedirs`."
- "In those directories, search for `test_*.py` or `*_test.py` files".
- From those files, collect:
  - "`test` prefixed test functions or methods outside of class."
  - "`test` prefixed test functions or methods inside `Test` prefixed test classes (without an `__init__` method)."

So: files are named `test_something.py`, functions are named `test_something`. A file named `checks.py` or a function named `check_json` is silently not collected.

Recommended layout (tests outside the application code):

```
pyproject.toml
src/
    mypkg/
        __init__.py
        app.py
tests/
    test_app.py
    test_view.py
```

The docs recommend the `importlib` import mode for new projects:

```toml
# content of pytest.toml
[pytest]
addopts = ["--import-mode=importlib"]
```

## A test

```python
def test_compound_score_is_in_range():
    score = analyze("Great game, loved it")["compound"]
    assert -1.0 <= score <= 1.0
```

A plain `assert` is all that is needed. pytest reports the values on failure.

## Fixtures

"Test functions request fixtures by declaring them as arguments."

```python
import pytest

@pytest.fixture
def fruit_bowl():
    return [Fruit("apple"), Fruit("banana")]

def test_fruit_salad(fruit_bowl):
    ...
```

Scopes (when the fixture is destroyed):

| Scope | Meaning (quoted) |
| --- | --- |
| `function` | "the default scope, the fixture is destroyed at the end of the test." |
| `class` | "destroyed during teardown of the last test in the class." |
| `module` | "destroyed during teardown of the last test in the module." |
| `package` | "destroyed during teardown of the last test in the package where the fixture is defined". |
| `session` | "destroyed at the end of the test session." |

Sharing: "Fixtures can be shared across multiple test modules by placing them into a separate `conftest.py` file." pytest finds `conftest.py` by itself. Do not import it.

Teardown with `yield`:

```python
@pytest.fixture
def sending_user(mail_admin):
    user = mail_admin.create_user()
    yield user
    mail_admin.delete_user(user)
```

Code after `yield` runs when the test is done, even if the test failed.

For PixelPulse, load slow things once per session:

```python
# tests/conftest.py
import json
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent

@pytest.fixture(scope="session")
def summary():
    return json.loads((ROOT / "site" / "data" / "summary.json").read_text(encoding="utf-8"))

@pytest.fixture(scope="session")
def nlp():
    import spacy
    return spacy.load("en_core_web_sm")
```

The file names are placeholders. `tmp_path` is a built-in pytest fixture that gives each test an empty temporary folder. It is useful for running the build into a scratch output folder. (It is not described on the fixtures how-to page we read. It is documented elsewhere in the pytest docs.)

## Parametrize

```python
# content of test_expectation.py
import pytest

@pytest.mark.parametrize("test_input,expected", [("3+5", 8), ("2+4", 6), ("6*9", 42)])
def test_eval(test_input, expected):
    assert eval(test_input) == expected
```

"Here, the `@parametrize` decorator defines three different `(test_input,expected)` tuples so that the `test_eval` function will run three times using them in turn".

Mark one case as an expected failure:

```python
@pytest.mark.parametrize(
    "test_input,expected",
    [("3+5", 8), ("2+4", 6), pytest.param("6*9", 42, marks=pytest.mark.xfail)],
)
```

"To get all combinations of multiple parametrized arguments you can stack `parametrize` decorators".

For PixelPulse:

```python
@pytest.mark.parametrize("text,label", [
    ("Absolutely loved this game, a masterpiece.", "positive"),
    ("Buggy, boring, and a waste of money.", "negative"),
    ("The game was released in 2020.", "neutral"),
])
def test_sentiment_label(text, label):
    assert classify(text) == label
```

Sarcasm and mixed reviews are known hard cases. Mark them with `pytest.param(..., marks=pytest.mark.xfail)` and report them, instead of deleting them.

## Running a subset

| Command | What it runs |
| --- | --- |
| `pytest test_mod.py` | tests in a module |
| `pytest testing/` | tests in a directory |
| `pytest -k 'MyClass and not method'` | tests whose names match the keyword expression |
| `pytest tests/test_mod.py::test_func` | one test function |
| `pytest tests/test_mod.py::TestClass` | all tests in a class |
| `pytest tests/test_mod.py::TestClass::test_method` | one test method |
| `pytest tests/test_mod.py::test_func[x1,y2]` | one parametrization of a test |
| `pytest -m slow` | tests decorated with `@pytest.mark.slow` |
| `pytest --pyargs pkg.testing` | tests from a package |

Suggested markers for this project: `slow` for tests that load spaCy, `browser` for Playwright tests. Then `pytest -m "not browser"` is the fast run. Register custom markers in the pytest config, so pytest does not warn about unknown markers.

Other common flags: `-x` stops at the first failure, `-q` gives quiet output, `-v` gives verbose output. (These are standard pytest flags. They were not on the excerpt of the usage page we read.)

## Exit codes

| Code | Meaning (quoted) |
| --- | --- |
| 0 | "All tests were collected and passed successfully" |
| 1 | "Tests were collected and run but some of the tests failed" |
| 2 | "Test execution was interrupted by the user" |
| 3 | "Internal error happened while executing tests, or a plugin raised while importing" |
| 4 | "pytest command line usage error, including a plugin that cannot be found or a `conftest.py` that fails to import" |
| 5 | "No tests were collected" |

Exit code 5 matters: a naming mistake that hides every test gives 5, not 0. If pytest ever runs inside the Netlify build command, any non-zero code fails the deploy.

## Sources

- https://docs.pytest.org/en/stable/explanation/goodpractices.html
- https://docs.pytest.org/en/stable/how-to/fixtures.html
- https://docs.pytest.org/en/stable/how-to/parametrize.html
- https://docs.pytest.org/en/stable/how-to/usage.html
- https://docs.pytest.org/en/stable/reference/exit-codes.html
