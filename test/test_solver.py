import os
import time
from concurrent.futures import ThreadPoolExecutor

import pytest
from vnnlib.query import DType, VNNLibException
from vnnlib.solver import (
    Solver,
    SolverError,
    SolverLaunchFailed,
    SolverTerminatedBySignal,
    SolverExitedWithError,
    SolverOutputMalformed,
    VerificationResult,
    HiddenNodeTheory,
    MultipleInputOutputTheory,
    MultipleNetworkTheory,
    MultipleNodeComparisonTheory,
    ArithmeticComplexityTheory,
)


def get_test_solver():
    executable = os.environ.get("VNNLIB_TEST_SOLVER")
    if not executable:
        pytest.skip("VNNLIB_TEST_SOLVER is not set")
    return executable


@pytest.mark.parametrize(
    "result, expected",
    [
        ("unsat", VerificationResult.Unsat),
        ("unknown", VerificationResult.Unknown),
        ("timed-out", VerificationResult.TimedOut),
    ],
)
def test_verify_results(tmp_path, monkeypatch, result, expected):
    query = tmp_path / "query.vnnlib"
    query.write_text(
        """
(vnnlib-version <2.0>)
(declare-network f
    (declare-input X float32 [1])
    (declare-output Y float32 [1])
)
(assert (<= X[0] 1.0))
"""
    )

    config = tmp_path / "solver.toml"
    config.write_text(
        f"""
[solver]
name = "Test Solver"
version = "0.1.0"

[[rules]]
match = "*"
result = "{result}"
"""
    )

    monkeypatch.setenv("VNNLIB_TEST_SOLVER_CONFIG", str(config))

    solver = Solver(get_test_solver())

    response = solver.verify(str(query), {})

    assert response.status == expected
    assert response.assignments is None


def test_verify_allows_stderr(tmp_path, monkeypatch):
    query = tmp_path / "query.vnnlib"
    query.write_text(
        """
(vnnlib-version <2.0>)
(declare-network f
    (declare-input X float32 [1])
    (declare-output Y float32 [1])
)
(assert (<= X[0] 1.0))
"""
    )

    # The test solver only returns assignments when given a model for each network
    model = tmp_path / "model.onnx"
    model.write_text("")

    config = tmp_path / "solver.toml"
    config.write_text(
        """
[solver]
name = "Test Solver"
version = "0.1.0"

[[rules]]
match = "*"
result = "sat"
stderr = "solver warning"

[rules.assignments]
X = [0.5]
Y = [0.0]
"""
    )

    monkeypatch.setenv("VNNLIB_TEST_SOLVER_CONFIG", str(config))

    solver = Solver(get_test_solver())

    assert solver.verify(str(query), {"f": str(model)}).status == VerificationResult.Sat


def test_verify_rejects_nonzero_exit(tmp_path, monkeypatch):
    query = tmp_path / "query.vnnlib"
    query.write_text(
        """
(vnnlib-version <2.0>)
(declare-network f
    (declare-input X float32 [1])
    (declare-output Y float32 [1])
)
(assert (<= X[0] 1.0))
"""
    )

    config = tmp_path / "solver.toml"
    config.write_text(
        """
[solver]
name = "Test Solver"
version = "0.1.0"

[[rules]]
match = "*"
result = "sat"
exit_code = 7
"""
    )

    monkeypatch.setenv("VNNLIB_TEST_SOLVER_CONFIG", str(config))

    solver = Solver(get_test_solver())

    with pytest.raises(SolverExitedWithError) as error:
        solver.verify(str(query), {})

    assert error.value.exit_code == 7
    assert error.value.arguments == ["verify", str(query)]
    assert "exited with code 7" in str(error.value)


def test_verify_rejects_malformed_output(tmp_path, monkeypatch):
    query = tmp_path / "query.vnnlib"
    query.write_text(
        """
(vnnlib-version <2.0>)
(declare-network f
    (declare-input X float32 [1])
    (declare-output Y float32 [1])
)
(assert (<= X[0] 1.0))
"""
    )

    config = tmp_path / "solver.toml"
    config.write_text(
        """
[solver]
name = "Test Solver"
version = "0.1.0"

[[rules]]
match = "*"
result = "sat"
raw_stdout = "invalid"
"""
    )

    monkeypatch.setenv("VNNLIB_TEST_SOLVER_CONFIG", str(config))

    solver = Solver(get_test_solver())

    with pytest.raises(SolverOutputMalformed) as error:
        solver.verify(str(query), {})

    assert error.value.output_line == 1
    assert error.value.stdout.startswith("invalid")
    assert "found 'invalid'" in error.value.reason


def test_verify_rejects_abnormal_termination(tmp_path, monkeypatch):
    query = tmp_path / "query.vnnlib"
    query.write_text(
        """
(vnnlib-version <2.0>)
(declare-network f
    (declare-input X float32 [1])
    (declare-output Y float32 [1])
)
(assert (<= X[0] 1.0))
"""
    )

    config = tmp_path / "solver.toml"
    config.write_text(
        """
[solver]
name = "Test Solver"
version = "0.1.0"

[[rules]]
match = "*"
result = "sat"
crash = true
"""
    )

    monkeypatch.setenv("VNNLIB_TEST_SOLVER_CONFIG", str(config))

    solver = Solver(get_test_solver())

    with pytest.raises((SolverTerminatedBySignal, SolverExitedWithError)):
        solver.verify(str(query), {})


def test_verify_rejects_missing_executable():
    solver = Solver("definitely-not-a-real-vnnlib-solver")

    with pytest.raises(SolverLaunchFailed) as error:
        solver.verify("query.vnnlib", {})

    assert isinstance(error.value, SolverError)
    assert isinstance(error.value, VNNLibException)
    assert error.value.executable == "definitely-not-a-real-vnnlib-solver"
    assert error.value.arguments == ["verify", "query.vnnlib"]
    assert error.value.exit_code is None
    assert error.value.signal is None
    assert error.value.output_line is None
    assert "Could not start solver 'definitely-not-a-real-vnnlib-solver'" in str(error.value)


def test_verify_forwards_timeout(tmp_path, monkeypatch):
    query = tmp_path / "query.vnnlib"
    query.write_text(
        """
(vnnlib-version <2.0>)
(declare-network f
    (declare-input X float32 [1])
    (declare-output Y float32 [1])
)
(assert (<= X[0] 1.0))
"""
    )

    config = tmp_path / "solver.toml"
    config.write_text(
        """
[solver]
name = "Test Solver"
version = "0.1.0"

[[rules]]
match = "*"
result = "sat"
delay_seconds = 2
"""
    )

    monkeypatch.setenv("VNNLIB_TEST_SOLVER_CONFIG", str(config))

    solver = Solver(get_test_solver())

    assert solver.verify(str(query), {}, 1).status == VerificationResult.TimedOut


def test_verify_forwards_networks(tmp_path, monkeypatch):
    query = tmp_path / "query.vnnlib"
    query.write_text(
        """
(vnnlib-version <2.0>)
(declare-network f
    (declare-input X float32 [1])
    (declare-output Y float32 [1])
)
(assert (<= X[0] 1.0))
"""
    )

    model = tmp_path / "model.onnx"
    model.write_text("")

    config = tmp_path / "solver.toml"
    config.write_text(
        """
[solver]
name = "Test Solver"
version = "0.1.0"

[[rules]]
match = "*"
result = "sat"

[rules.model_element_types]
X = "float32"

[rules.assignments]
X = [0.5]
Y = [0.0]
"""
    )

    monkeypatch.setenv("VNNLIB_TEST_SOLVER_CONFIG", str(config))

    solver = Solver(get_test_solver())

    assert solver.verify(
        str(query),
        {"f": str(model)},
    ).status == VerificationResult.Sat


def test_verify_returns_assignments(tmp_path, monkeypatch):
    query = tmp_path / "query.vnnlib"
    query.write_text(
        """
(vnnlib-version <2.0>)
(declare-network f
    (declare-input X float32 [1])
    (declare-output Y float32 [1])
)
(assert (<= X[0] 1.0))
"""
    )

    model = tmp_path / "model.onnx"
    model.write_text("")

    config = tmp_path / "solver.toml"
    config.write_text(
        """
[solver]
name = "Test Solver"
version = "0.1.0"

[[rules]]
match = "*"
result = "sat"

[rules.assignments]
X = [0.5]
Y = [0.0]
"""
    )

    monkeypatch.setenv("VNNLIB_TEST_SOLVER_CONFIG", str(config))

    solver = Solver(get_test_solver())

    response = solver.verify(
        str(query),
        {"f": str(model)},
    )

    assert response.status == VerificationResult.Sat
    assert response.assignments is not None
    assert [a.name for a in response.assignments] == ["X", "Y"]
    assert [a.dtype for a in response.assignments] == [DType.F32, DType.F32]
    assert [a.shape for a in response.assignments] == [[1], [1]]
    assert [len(a.values) for a in response.assignments] == [1, 1]
    assert float(response.assignments[0].values[0]) == 0.5
    assert float(response.assignments[1].values[0]) == 0.0


def test_verify_rejects_sat_without_assignments(tmp_path, monkeypatch):
    query = tmp_path / "query.vnnlib"
    query.write_text(
        """
(vnnlib-version <2.0>)
(declare-network f
    (declare-input X float32 [1])
    (declare-output Y float32 [1])
)
(assert (<= X[0] 1.0))
"""
    )

    config = tmp_path / "solver.toml"
    config.write_text(
        """
[solver]
name = "Test Solver"
version = "0.1.0"

[[rules]]
match = "*"
result = "sat"
"""
    )

    monkeypatch.setenv("VNNLIB_TEST_SOLVER_CONFIG", str(config))

    solver = Solver(get_test_solver())

    with pytest.raises(SolverOutputMalformed) as error:
        solver.verify(str(query), {})

    assert error.value.reason == "expected an assignment after 'sat' but the output ended"



def test_verify_runs_concurrently(tmp_path, monkeypatch):
    query = tmp_path / "query.vnnlib"
    query.write_text(
        """
(vnnlib-version <2.0>)
(declare-network f
    (declare-input X float32 [1])
    (declare-output Y float32 [1])
)
(assert (<= X[0] 1.0))
"""
    )

    # The test solver only returns assignments when given a model for each network
    model = tmp_path / "model.onnx"
    model.write_text("")

    config = tmp_path / "solver.toml"
    config.write_text(
        """
[solver]
name = "Test Solver"
version = "0.1.0"

[[rules]]
match = "*"
result = "sat"
delay_seconds = 1

[rules.assignments]
X = [0.5]
Y = [0.0]
"""
    )

    monkeypatch.setenv("VNNLIB_TEST_SOLVER_CONFIG", str(config))

    solver = Solver(get_test_solver())
    calls = 4

    start = time.monotonic()
    with ThreadPoolExecutor(max_workers=calls) as pool:
        responses = list(pool.map(lambda _: solver.verify(str(query), {"f": str(model)}), range(calls)))
    elapsed = time.monotonic() - start

    assert all(r.status == VerificationResult.Sat for r in responses)
    # Run serially (i.e. holding the GIL) the calls would take at least `calls` seconds
    assert elapsed < calls - 0.5


SUPPORTS_CONFIG = """
[solver]
name = "Test Solver"
version = "0.1.0"

[capabilities]
onnx-opset-versions = ["13", "21"]
onnx-element-types = ["real", "float32", "float64", "int32"]
vnnlib-versions = ["2.0", "2.0"]
hidden-node-theories = ["NH"]
multiple-input-output-theories = ["SIO"]
multiple-network-theories = ["SNET"]
multiple-node-comparison-theories = ["SNC"]
arithmetic-complexity-theories = ["BND", "LIN"]
optimised-disjunctive-reasoning = false
serialise-assignments = false

[[capabilities.onnx-operators]]
name = "Gemm"
element-types = ["float32", "float64"]

[[capabilities.onnx-operators]]
name = "Relu"

[soundness]
sound-for = ["real", "float32", "float64", "int32"]
"""


def get_supports_solver(tmp_path, monkeypatch, injection=""):
    config = tmp_path / "supports.toml"
    config.write_text(SUPPORTS_CONFIG + injection)

    monkeypatch.setenv("VNNLIB_TEST_SOLVER_CONFIG", str(config))

    return Solver(get_test_solver())


@pytest.mark.parametrize(
    "method, expected",
    [
        ("supports_onnx_opset_versions", (13, 21)),
        ("supports_vnnlib_versions", ((2, 0, None, ""), (2, 0, None, ""))),
    ],
)
def test_supports_version_ranges(tmp_path, monkeypatch, method, expected):
    solver = get_supports_solver(tmp_path, monkeypatch)

    result = getattr(solver, method)()

    if method == "supports_onnx_opset_versions":
        assert (result.minimum, result.maximum) == expected
    else:
        minimum, maximum = expected
        assert (
            result.minimum.major,
            result.minimum.minor,
            result.minimum.patch,
            result.minimum.extra,
        ) == minimum
        assert (
            result.maximum.major,
            result.maximum.minor,
            result.maximum.patch,
            result.maximum.extra,
        ) == maximum


@pytest.mark.parametrize(
    "method, expected",
    [
        (
            "supports_onnx_element_types",
            [
                DType.Real,
                DType.F32,
                DType.F64,
                DType.I32,
            ],
        ),
        ("supports_hidden_node_theories", [HiddenNodeTheory.NH]),
        ("supports_multiple_input_output_theories", [MultipleInputOutputTheory.SIO]),
        ("supports_multiple_network_theories", [MultipleNetworkTheory.SNET]),
        ("supports_multiple_node_comparison_theories", [MultipleNodeComparisonTheory.SNC]),
        (
            "supports_arithmetic_complexity_theories",
            [ArithmeticComplexityTheory.BND, ArithmeticComplexityTheory.LIN],
        ),
    ],
)
def test_supports_lists(tmp_path, monkeypatch, method, expected):
    solver = get_supports_solver(tmp_path, monkeypatch)

    assert getattr(solver, method)() == expected


@pytest.mark.parametrize(
    "method, expected",
    [
        ("supports_optimised_disjunctive_reasoning", False),
        ("supports_serialise_assignments", False),
    ],
)
def test_supports_booleans(tmp_path, monkeypatch, method, expected):
    solver = get_supports_solver(tmp_path, monkeypatch)

    assert getattr(solver, method)() == expected


def test_supports_rejects_missing_executable():
    solver = Solver("definitely-not-a-real-vnnlib-solver")

    with pytest.raises(SolverLaunchFailed) as error:
        solver.supports_onnx_opset_versions()

    assert error.value.arguments == ["supports", "--onnx-opset-versions"]


def test_supports_operators(tmp_path, monkeypatch):
    solver = get_supports_solver(tmp_path, monkeypatch)

    operators = solver.supports_onnx_operators()

    assert [operator.name for operator in operators] == ["Gemm", "Relu"]
    assert [operator.element_types for operator in operators] == [
        [DType.F32, DType.F64],
        [],
    ]


def test_supports_allows_stderr(tmp_path, monkeypatch):
    solver = get_supports_solver(
        tmp_path,
        monkeypatch,
        """
[injection]
stderr = "solver warning"
""",
    )

    result = solver.supports_onnx_opset_versions()

    assert result.minimum == 13
    assert result.maximum == 21


def test_supports_rejects_nonzero_exit(tmp_path, monkeypatch):
    solver = get_supports_solver(
        tmp_path,
        monkeypatch,
        """
[injection]
exit_code = 7
""",
    )

    with pytest.raises(SolverExitedWithError) as error:
        solver.supports_onnx_opset_versions()

    assert error.value.exit_code == 7


def test_supports_rejects_malformed_output(tmp_path, monkeypatch):
    solver = get_supports_solver(
        tmp_path,
        monkeypatch,
        """
[injection]
raw_stdout = "13"
""",
    )

    with pytest.raises(SolverOutputMalformed) as error:
        solver.supports_onnx_opset_versions()

    assert error.value.output_line is None
    assert "expected 2 lines" in error.value.reason


def test_supports_rejects_abnormal_termination(tmp_path, monkeypatch):
    solver = get_supports_solver(
        tmp_path,
        monkeypatch,
        """
[injection]
crash = true
""",
    )

    with pytest.raises((SolverTerminatedBySignal, SolverExitedWithError)):
        solver.supports_onnx_opset_versions()


def test_name_and_version(tmp_path, monkeypatch):
    solver = get_supports_solver(tmp_path, monkeypatch)

    assert solver.name() == "Test Solver"
    assert solver.version() == "0.1.0"


def test_name_rejects_malformed_output(tmp_path, monkeypatch):
    solver = get_supports_solver(
        tmp_path,
        monkeypatch,
        """
[injection]
raw_stdout = "Test\\nSolver\\n"
""",
    )

    with pytest.raises(SolverOutputMalformed) as error:
        solver.name()

    assert "expected a single line" in error.value.reason


def test_verify_forwards_unsat_proofs_and_extra_arguments():
    solver = Solver("definitely-not-a-real-vnnlib-solver")

    with pytest.raises(SolverLaunchFailed) as error:
        solver.verify(
            "query.vnnlib",
            {},
            unsat_proofs="proof.out",
            extra_arguments=["--flag", "value"],
        )

    assert error.value.arguments == [
        "verify",
        "query.vnnlib",
        "--unsat-proofs",
        "proof.out",
        "--flag",
        "value",
    ]


@pytest.mark.parametrize(
    "call, arguments",
    [
        (lambda solver: solver.name(), ["--name"]),
        (lambda solver: solver.version(), ["--version"]),
        (lambda solver: solver.supports_unsat_proofs(), ["supports", "--unsat-proofs"]),
        (
            lambda solver: solver.supports_onnx_operators_unsat_proofs(),
            ["supports", "--onnx-operators-unsat-proofs"],
        ),
        (lambda solver: solver.supports_non_standard("--gpu"), ["supports", "--gpu"]),
    ],
)
def test_new_methods_pass_expected_arguments(call, arguments):
    solver = Solver("definitely-not-a-real-vnnlib-solver")

    with pytest.raises(SolverLaunchFailed) as error:
        call(solver)

    assert error.value.arguments == arguments
