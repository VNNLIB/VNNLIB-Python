# VNN-LIB Python

A Python package for parsing and manipulating neural network properties in the updated [VNN-LIB format](https://www.vnnlib.org/). 

## Features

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
query = vnnlib.parse_query_file("path/to/spec.vnnlib")

for assertion in query.assertions:
    print(assertion)
```

## Version compatibility

| VNNLIB-Python version | VNNLIB version |
| --- | --- |
| v1.2.0 | v2.0 - v2.1 |
| v1.1.0 | v2.0  |
| v1.0.1 | v2.0 |
| v1.0 | v2.0 |
| v0.0.1 | v1.0 |
