"""Type stubs for VNNLib (typed AST)"""

from __future__ import annotations
from typing import List, Tuple, Optional, Any, Dict
from enum import Enum

# --- Exceptions --------------------------------------------------------------

class VNNLibException(Exception): ...

class SolverError(VNNLibException):
    """Raised when a solver cannot be run or its output cannot be understood."""
    reason: str
    """A short description of what went wrong."""
    executable: str
    arguments: List[str]
    """The command that was run, to allow the failure to be reproduced."""
    stdout: str
    stderr: str
    exit_code: Optional[int]
    """For `SolverExitedWithError`, the exit code (on Windows, crashes are NTSTATUS codes)."""
    signal: Optional[int]
    """For `SolverTerminatedBySignal`, the signal number."""
    output_line: Optional[int]
    """For `SolverOutputMalformed`, the 1-based line of stdout at fault, if a particular line is at fault."""

class SolverLaunchFailed(SolverError): ...
class SolverTerminatedBySignal(SolverError): ...
class SolverExitedWithError(SolverError): ...
class SolverOutputMalformed(SolverError): ...


# --- Enums / Aliases --------------------------------------------------------

class DType(Enum):
    Real: DType
    F16: DType
    F32: DType
    F64: DType
    BF16: DType
    F8E4M3FN: DType
    F8E5M2: DType
    F8E4M3FNUZ: DType
    F8E5M2FNUZ: DType
    F4E2M1: DType
    I8: DType
    I16: DType
    I32: DType
    I64: DType
    U8: DType
    U16: DType
    U32: DType
    U64: DType
    C64: DType
    C128: DType
    Bool: DType
    String: DType
    Unknown: DType
    NegativeIntConstant: DType
    PositiveIntConstant: DType
    FloatConstant: DType

class SymbolKind(Enum):
    Input: SymbolKind
    Hidden: SymbolKind
    Output: SymbolKind
    Unknown: SymbolKind

# --- Theory sets ---------------------------------------------------------------

class THiddenNode(Enum):
    NH: int
    H: int

class TInputOutput(Enum):
    SIO: int
    MIO: int

class TMultipleNetworks(Enum):
    SNET: int
    MENET: int
    MINET: int
    MNET: int

class TMultipleNodeComparisons(Enum):
    SNC: int
    MNC: int

class TArithmeticComplexity(Enum):
    BND: int
    OUTC: int
    LIN: int
    POLY: int

class VerificationResult(Enum):
    Sat: VerificationResult
    Unsat: VerificationResult
    Unknown: VerificationResult
    TimedOut: VerificationResult

class TensorAssignment:
    @property
    def name(self) -> str: ...
    @property
    def dtype(self) -> DType: ...
    @property
    def shape(self) -> List[int]: ...
    @property
    def values(self) -> List[str]: ...

class VerificationResponse:
    @property
    def status(self) -> VerificationResult: ...
    @property
    def assignments(self) -> Optional[List[TensorAssignment]]: ...

class HiddenNodeTheory(Enum):
    NH: HiddenNodeTheory
    H: HiddenNodeTheory

class MultipleInputOutputTheory(Enum):
    SIO: MultipleInputOutputTheory
    MIO: MultipleInputOutputTheory

class MultipleNetworkTheory(Enum):
    SNET: MultipleNetworkTheory
    MENET: MultipleNetworkTheory
    MINET: MultipleNetworkTheory
    MNET: MultipleNetworkTheory

class MultipleNodeComparisonTheory(Enum):
    SNC: MultipleNodeComparisonTheory
    MNC: MultipleNodeComparisonTheory

class ArithmeticComplexityTheory(Enum):
    BND: ArithmeticComplexityTheory
    OUTC: ArithmeticComplexityTheory
    LIN: ArithmeticComplexityTheory
    POLY: ArithmeticComplexityTheory

class SemanticVersion:
    @property
    def major(self) -> int: ...
    @property
    def minor(self) -> int: ...
    @property
    def patch(self) -> Optional[int]: ...
    @property
    def extra(self) -> str: ...

class VersionRange:
    @property
    def minimum(self) -> SemanticVersion: ...
    @property
    def maximum(self) -> SemanticVersion: ...

class OpsetRange:
    @property
    def minimum(self) -> int: ...
    @property
    def maximum(self) -> int: ...

class OperatorSupport:
    @property
    def name(self) -> str: ...
    @property
    def element_types(self) -> List[DType]: ...

class Solver:
    def __init__(self, executable: str) -> None: ...
    def name(self) -> str:
        """The solver's full name (`<solver> --name`), which may differ from the executable's name."""
    def version(self) -> str:
        """The solver's version (`<solver> --version`)."""
    def verify(
        self,
        query: str,
        networks: Dict[str, str],
        timeout: Optional[int] = ...,
        unsat_proofs: Optional[str] = ...,
        extra_arguments: List[str] = ...,
    ) -> VerificationResponse:
        """Run `<solver> verify` on the query.

        `unsat_proofs` is the path the solver should write a proof of unsatisfiability to, should the query be
        unsatisfiable. `extra_arguments` are non-standard arguments, passed to the solver verbatim after the
        standard ones.
        """
    def supports_onnx_opset_versions(self) -> OpsetRange: ...
    def supports_onnx_element_types(self) -> List[DType]: ...
    def supports_onnx_operators(self) -> List[OperatorSupport]: ...
    def supports_vnnlib_versions(self) -> VersionRange: ...
    def supports_hidden_node_theories(self) -> List[HiddenNodeTheory]: ...
    def supports_multiple_input_output_theories(self) -> List[MultipleInputOutputTheory]: ...
    def supports_multiple_network_theories(self) -> List[MultipleNetworkTheory]: ...
    def supports_multiple_node_comparison_theories(self) -> List[MultipleNodeComparisonTheory]: ...
    def supports_arithmetic_complexity_theories(self) -> List[ArithmeticComplexityTheory]: ...
    def supports_optimised_disjunctive_reasoning(self) -> bool: ...
    def supports_serialise_assignments(self) -> bool: ...
    def supports_unsat_proofs(self) -> bool: ...
    def supports_onnx_operators_unsat_proofs(self) -> List[OperatorSupport]: ...
    def supports_non_standard(self, capability: str) -> List[str]:
        """Query a capability not defined by the standard, e.g. `"--gpu"`, passed to the solver verbatim.

        Returns the lines of the solver's output.
        """


Shape = List[int]


# --- Base node ---------------------------------------------------------------

class Node:
    def __str__(self) -> str: ...
    def children(self) -> Tuple[Node, ...]: ...


# --- Arithmetic --------------------------------------------------------------

class ArithExpr(Node):
    @property
    def dtype(self) -> DType: ...
    def to_linear_expr(self) -> LinearArithExpr: ...

class Var(ArithExpr):
    @property
    def name(self) -> str: ...
    @property
    def indices(self) -> List[int]: ...
    @property
    def dtype(self) -> DType: ...
    @property
    def shape(self) -> Shape: ...
    @property
    def kind(self) -> SymbolKind: ...
    @property
    def onnx_name(self) -> Optional[str]: ...
    @property
    def network_name(self) -> str: ...
    @property
    def line(self) -> int: ...

class Literal(ArithExpr):
    @property
    def lexeme(self) -> str: ...
    @property
    def line(self) -> int: ...

class Float(ArithExpr):
    @property
    def value(self) -> float: ...

class Int(ArithExpr):
    @property
    def value(self) -> int: ...

class IntExpr(ArithExpr):
    @property
    def value(self) -> int: ...
    @property
    def lexeme(self) -> str: ...

class Negate(ArithExpr):
    @property
    def expr(self) -> ArithExpr: ...

class Plus(ArithExpr):
    @property
    def args(self) -> Tuple[ArithExpr, ...]: ...

class Minus(ArithExpr):
    @property
    def head(self) -> ArithExpr: ...
    @property
    def rest(self) -> Tuple[ArithExpr, ...]: ...

class Multiply(ArithExpr):
    @property
    def args(self) -> Tuple[ArithExpr, ...]: ...


# --- Linear Arithmetic -------------------------------------------------------

class Term:
    @property
    def coeff(self) -> float: ...
    @property
    def var_name(self) -> str: ...
    @property
    def var(self) -> Var: ...

class LinearArithExpr:
    @property
    def terms(self) -> List[Term]: ...
    @property
    def constant(self) -> float: ...


# --- Boolean -----------------------------------------------------------------

class BoolExpr(Node):
    def to_dnf(self) -> List[List[Comparison]]: ...

class Comparison(BoolExpr):
    @property
    def lhs(self) -> ArithExpr: ...
    @property
    def rhs(self) -> ArithExpr: ...

class GreaterThan(Comparison): ...
class LessThan(Comparison): ...
class GreaterEqual(Comparison): ...
class LessEqual(Comparison): ...
class Equal(Comparison): ...
class NotEqual(Comparison): ...

class Connective(BoolExpr):
    @property
    def args(self) -> Tuple[BoolExpr, ...]: ...

class And(Connective): ...
class Or(Connective): ...


# --- Assertions --------------------------------------------------------------

class Assertion(Node):
    @property
    def expr(self) -> BoolExpr: ...


# --- Declarations ------------------------------------------------------------

class InputDefinition(Node):
    @property
    def name(self) -> str: ...
    @property
    def dtype(self) -> DType: ...
    @property
    def shape(self) -> Shape: ...
    @property
    def kind(self) -> SymbolKind: ...
    @property
    def onnx_name(self) -> Optional[str]: ...
    @property
    def network_name(self) -> str: ...

class HiddenDefinition(Node):
    @property
    def name(self) -> str: ...
    @property
    def dtype(self) -> DType: ...
    @property
    def shape(self) -> Shape: ...
    @property
    def kind(self) -> SymbolKind: ...
    @property
    def onnx_name(self) -> Optional[str]: ...
    @property
    def network_name(self) -> str: ...

class OutputDefinition(Node):
    @property
    def name(self) -> str: ...
    @property
    def dtype(self) -> DType: ...
    @property
    def shape(self) -> Shape: ...
    @property
    def kind(self) -> SymbolKind: ...
    @property
    def onnx_name(self) -> Optional[str]: ...
    @property
    def network_name(self) -> str: ...


# --- Network ---------------------------------------------------------

class Network(Node):
    @property
    def name(self) -> str: ...
    @property
    def equal_to(self) -> str: ...
    @property
    def isomorphic_to(self) -> str: ...
    @property
    def isometric_to(self) -> str:
        """Deprecated: Use isomorphic_to instead."""
        ...
    @property
    def inputs(self) -> Tuple[InputDefinition, ...]: ...
    @property
    def hidden(self) -> Tuple[HiddenDefinition, ...]: ...
    @property
    def outputs(self) -> Tuple[OutputDefinition, ...]: ...


# --- Version -----------------------------------------------------------

class Version(Node):
    @property
    def major(self) -> int: ...
    @property
    def minor(self) -> int: ...


class Query(Node):
    @property
    def networks(self) -> Tuple[Network, ...]: ...
    @property
    def assertions(self) -> Tuple[Assertion, ...]: ...
    def hidden_node_theory(self) -> THiddenNode: ...
    def input_output_theory(self) -> TInputOutput: ...
    def multiple_networks_theory(self) -> TMultipleNetworks: ...
    def multiple_node_comparisons_theory(self) -> TMultipleNodeComparisons: ...
    def arithmetic_complexity_theory(self) -> TArithmeticComplexity: ...
    def element_type_theories(self) -> List[DType]: ...


# --- Compatibility (Reachability Format) ------------------------------------

class Polytope:
    @property
    def coeff_matrix(self) -> List[List[float]]: ...
    @property
    def rhs(self) -> List[float]: ...

class SpecCase:
    @property
    def input_box(self) -> List[Tuple[float, float]]: ...
    @property  
    def output_constraints(self) -> List[Polytope]: ...


# --- Parse API (typed) -------------------------------------------------------

def parse_query_file(path: str) -> Query: ...
def parse_query_string(content: str) -> Query: ...
def transform_to_compat(query: Query) -> List[SpecCase]: ...

__version__: str
