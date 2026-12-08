"""Static typing smoke test, checked with ``mypy --strict`` against the *installed* package.

This is not a pytest module: it exists so CI fails if the wheel stops shipping its
type stubs, or if the stubs stop describing the enums and re-exports correctly.
"""

from typing import List, NoReturn

from vnnlib.compat import SpecCase, transform
from vnnlib.query import DType, HiddenNodeTheory, InputOutputTheory, Query, parse_query_string
from vnnlib.solver import ArithmeticComplexityTheory, VerificationResult


def assert_never(value: NoReturn) -> NoReturn:
    raise AssertionError(value)


def describe(result: VerificationResult) -> str:
    # Exhaustiveness: mypy reports an error here if a member is missing from the stubs.
    if result is VerificationResult.Sat:
        return "sat"
    elif result is VerificationResult.Unsat:
        return "unsat"
    elif result is VerificationResult.Unknown:
        return "unknown"
    elif result is VerificationResult.TimedOut:
        return "timed-out"
    else:
        assert_never(result)


dtype: DType = DType.F32
dtype_value: int = DType.F32.value
dtype_name: str = DType.F32.name
all_results: List[VerificationResult] = list(VerificationResult)

# vnnlib.query's theory names are aliases of the query theory enums,
# which are distinct from the solver's theory enums of the same name.
query_hidden: HiddenNodeTheory = HiddenNodeTheory.H
query_io: InputOutputTheory = InputOutputTheory.MIO
solver_ac: ArithmeticComplexityTheory = ArithmeticComplexityTheory.LIN


def compat_cases(text: str) -> List[SpecCase]:
    query: Query = parse_query_string(text)
    return transform(query)
