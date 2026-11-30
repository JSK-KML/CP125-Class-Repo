import contextlib
import importlib.util
import io
import os
import re
import subprocess
import sys
import threading

import pytest

EXERCISE = "exercise2"
TIME_LIMIT = 10  # seconds, so a loop that never ends cannot freeze the tests

FUNCTIONS = {
    'calculate_discount': (['subtotal'], [((0,), 0), ((49.99,), 0), ((50,), 2.5), ((99.99,), 4.9995), ((100,), 10), ((150,), 15), ((199.99,), 19.999), ((200,), 30), ((226.8,), 34.02), ((500,), 75)]),
    'calculate_delivery_fee': (['amount', 'distance_km'], [((80, 10), 0), ((120, 1), 0), ((94.5, 3), 0), ((79.99, 3), 5), ((47.5, 5), 5), ((0, 0), 5), ((47.5, 8), 9.5), ((30, 6), 6.5), ((60, 5.5), 5.75), ((79, 20), 27.5)]),
}

EXPECTED_OUTPUT = ['Order 1: RM57.00', 'Order 2: RM94.50', 'Order 3: RM192.78']

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), EXERCISE + ".py")
_state = {}


def run_with_time_limit(task, what):
    result = {}

    def target():
        try:
            result["value"] = task()
        except BaseException as error:
            result["error"] = error

    thread = threading.Thread(target=target, daemon=True)
    thread.start()
    thread.join(TIME_LIMIT)
    if thread.is_alive():
        message = f"{what} took too long (over {TIME_LIMIT} seconds) - check for a loop that never ends"
        _state["fail"] = message
        pytest.fail(message)
    if "error" in result:
        raise result["error"]
    return result.get("value")


def uses_input(error):
    return isinstance(error, OSError) and "reading from stdin" in str(error)


def load_module():
    if "fail" in _state:
        pytest.fail(_state["fail"])
    if "module" in _state:
        return _state["module"]

    def stop(message):
        _state["fail"] = message
        pytest.fail(message)

    if not os.path.isfile(PATH):
        stop(f"{EXERCISE}.py was not found in the {EXERCISE} folder")
    spec = importlib.util.spec_from_file_location("lab02_" + EXERCISE, PATH)
    module = importlib.util.module_from_spec(spec)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            run_with_time_limit(lambda: spec.loader.exec_module(module), EXERCISE + ".py")
    except Exception as error:
        if uses_input(error):
            stop(f"{EXERCISE}.py uses input() - remove it")
        stop(f"{EXERCISE}.py did not run: {type(error).__name__}: {error}")
    _state["module"] = module
    return module


def load_function(name):
    function = getattr(load_module(), name, None)
    if not callable(function):
        pytest.fail(f"no function called {name} in {EXERCISE}.py - check the name in your def line")
    return function


def same(actual, expected):
    if isinstance(expected, (int, float)) and not isinstance(expected, bool):
        return isinstance(actual, (int, float)) and not isinstance(actual, bool) and abs(actual - expected) < 0.01
    return actual == expected


CASES = [
    (name, args, expected)
    for name, (parameters, cases) in FUNCTIONS.items()
    for args, expected in cases
]


@pytest.mark.parametrize("name,args,expected", CASES)
def test_function(name, args, expected):
    function = load_function(name)
    parameters = FUNCTIONS[name][0]
    context = f"{name}: input " + ", ".join(f"{p}={v!r}" for p, v in zip(parameters, args))
    printed = io.StringIO()
    try:
        with contextlib.redirect_stdout(printed):
            actual = run_with_time_limit(lambda: function(*args), f"{context} -> the function")
    except TypeError as error:
        if name + "()" in str(error):
            pytest.fail(f"{context} -> the function could not be called: {error}")
        pytest.fail(f"{context} -> the function crashed: TypeError: {error}")
    except Exception as error:
        if uses_input(error):
            pytest.fail(f"{name} uses input() - remove it, the values come from the parameters")
        pytest.fail(f"{context} -> the function crashed: {type(error).__name__}: {error}")
    if printed.getvalue().strip():
        pytest.fail(f"{name} prints something - it should give its answer back with return, not print it")
    hint = " (did you forget to return the result?)" if actual is None else ""
    assert same(actual, expected), f"{context} -> expected {expected!r} but got {actual!r}{hint}"


NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def same_line(actual, expected):
    if NUMBER.sub("#", actual) != NUMBER.sub("#", expected):
        return False
    return all(abs(float(a) - float(e)) < 0.01 for a, e in zip(NUMBER.findall(actual), NUMBER.findall(expected)))


def test_output_unchanged():
    load_module()
    try:
        done = subprocess.run([sys.executable, PATH], capture_output=True, text=True,
                              stdin=subprocess.DEVNULL, timeout=TIME_LIMIT)
    except subprocess.TimeoutExpired:
        pytest.fail(f"{EXERCISE}.py took too long (over {TIME_LIMIT} seconds) - check for a loop that never ends")
    if done.returncode != 0:
        error = done.stderr.strip().splitlines()[-1] if done.stderr.strip() else "the program crashed"
        pytest.fail(f"{EXERCISE}.py did not run: {error}")
    lines = [line.rstrip() for line in done.stdout.strip().splitlines()]
    if len(lines) != len(EXPECTED_OUTPUT):
        pytest.fail(f"the program should print {len(EXPECTED_OUTPUT)} lines but printed {len(lines)}")
    for number, (actual, expected) in enumerate(zip(lines, EXPECTED_OUTPUT), 1):
        assert same_line(actual, expected), f"output line {number} changed: expected {expected!r} but got {actual!r}"
