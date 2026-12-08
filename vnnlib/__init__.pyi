"""Type stubs for VNNLib Python bindings.

The root-level Query API names are deprecated aliases for ``vnnlib.query``.
"""

from ._core import (
    parse_query_file as parse_query_file,
    parse_query_string as parse_query_string,
    Query as Query,
    Network as Network,
    Assertion as Assertion,
    InputDefinition as InputDefinition,
    OutputDefinition as OutputDefinition,
    HiddenDefinition as HiddenDefinition,
    Version as Version,
    ArithExpr as ArithExpr,
    BoolExpr as BoolExpr,
    Var as Var,
    Literal as Literal,
    Float as Float,
    Int as Int,
    Negate as Negate,
    Plus as Plus,
    Minus as Minus,
    Multiply as Multiply,
    Comparison as Comparison,
    GreaterThan as GreaterThan,
    GreaterEqual as GreaterEqual,
    LessThan as LessThan,
    LessEqual as LessEqual,
    Equal as Equal,
    NotEqual as NotEqual,
    Connective as Connective,
    And as And,
    Or as Or,
    LinearArithExpr as LinearArithExpr,
    Term as Term,
    DType as DType,
    SymbolKind as SymbolKind,
    VNNLibException as VNNLibException,
)

__version__: str
__author__: str
__description__: str
__url__: str
