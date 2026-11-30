import contextlib
import importlib.util
import io
import os
import threading

import pytest

EXERCISE = "exercise3"
TIME_LIMIT = 10  # seconds, so a loop that never ends cannot freeze the tests

# Each helper function checked on its own.
ALONE = {
    'get_rate_per_kg': (['destination'], [(('Domestic',), 5.0), (('International',), 15.0)]),
    'get_express_charge': (['is_express'], [((True,), 10.0), ((False,), 0.0)]),
}

# The main function, using the helpers together.
TOGETHER = ('calculate_shipping_quote', ['weight', 'destination', 'is_express'], [((2, 'Domestic', False), 10.0), ((2, 'Domestic', True), 20.0), ((2, 'International', False), 30.0), ((2, 'International', True), 40.0), ((0.5, 'Domestic', False), 2.5)])

# The helpers the main function must call (chaining).
USES = ['get_rate_per_kg', 'get_express_charge']
USES_ARGS = (2, 'Domestic', True)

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
    if isinstance(expected, bool):
        return actual is expected
    if isinstance(expected, (int, float)):
        return isinstance(actual, (int, float)) and not isinstance(actual, bool) and abs(actual - expected) < 0.01
    return actual == expected


def check(name, parameters, args, expected):
    function = load_function(name)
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


@pytest.mark.parametrize("name,args,expected", [
    (name, args, expected) for name, (parameters, cases) in ALONE.items() for args, expected in cases
])
def test_on_its_own(name, args, expected):
    check(name, ALONE[name][0], args, expected)


@pytest.mark.parametrize("args,expected", TOGETHER[2])
def test_together(args, expected):
    check(TOGETHER[0], TOGETHER[1], args, expected)


def test_calls_its_helpers():
    module = load_module()
    main = load_function(TOGETHER[0])
    called = []
    originals = {}
    for helper in USES:
        original = load_function(helper)
        originals[helper] = original

        def spy(*args, _name=helper, _original=original):
            called.append(_name)
            return _original(*args)

        setattr(module, helper, spy)
    crashed = False
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            run_with_time_limit(lambda: main(*USES_ARGS), TOGETHER[0])
    except Exception:
        crashed = True  # crashes are reported by test_together
    finally:
        for helper, original in originals.items():
            setattr(module, helper, original)
    if crashed:
        return
    missing = [helper for helper in USES if helper not in called]
    them = "them" if len(missing) > 1 else "it"
    assert not missing, (
        f"{TOGETHER[0]} does not call {' or '.join(missing)} - call {them} instead of doing the work again"
    )
