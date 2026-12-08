# VNN-LIB Python

A Python package for parsing and manipulating neural network properties in the updated [VNN-LIB format](https://www.vnnlib.org/). 

Features include:
- Query syntax AST
- Query parsing
- Query type-checking
- Solver interface
- Various utility functions (e.g. linearisation, disjunctive normal form conversion)

## Installation

Install the latest stable version via PyPi:
```bash
pip install vnnlib
```

## Basic Usage

```python
import vnnlib

# Parse a VNN-LIB specification
query = vnnlib.parse_query_file("my-query.vnnlib")

for assertion in query.assertions:
    print(assertion)
```

`vnnlib.solver.Solver` can be used to invoke a VNN-LIB compliant solver. For example, to verify a query one can write:

```python
from vnnlib.solver import Solver

solver = Solver("my-solver")
result = solver.verify("my-query.vnnlib", {"N": "model.onnx"})
print(result.status)

if result.assignments is not None:
    for tensor in result.assignments:
        print(tensor.name, tensor.shape, tensor.values)
```

## Version compatibility

| VNNLIB-Python version | VNNLIB version |
| --- | --- |
| v1.2.0 | v2.0 - v2.1 |
| v1.1.0 | v2.0  |
| v1.0.1 | v2.0 |
| v1.0 | v2.0 |
| v0.0.1 | v1.0 |
