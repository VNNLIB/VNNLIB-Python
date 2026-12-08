# Version 1.2.0

* `vnnlib.solver.Solver.verify` now returns a `VerificationResponse` instead of a bare `VerificationResult`. The verification status is available as `response.status`, and for SAT results `response.assignments` holds the solver's counterexample.

* `vnnlib.solver.Solver.verify` and the `supports_*` methods now release the GIL while the solver runs, so they can be called concurrently from multiple threads.

* `vnnlib.solver.Solver` methods now raise a subclass of the new `vnnlib.solver.SolverError` (itself a `VNNLibException`) describing what went wrong: `SolverLaunchFailed`, `SolverTerminatedBySignal`, `SolverExitedWithError` or `SolverOutputMalformed`. The exception carries the command that was run (`executable`, `arguments`), the solver's `stdout` and `stderr`, and the `exit_code`, `signal` or malformed `output_line` where relevant.

* `vnnlib.solver.Solver` now has improved coverage of the solver command-line interface in the standard:
  * Added `name()` and `version()` for the `--name` and `--version` global options.
  * Added the `unsat_proofs` argument to `verify` to request a proof of unsatisfiability, and the `extra_arguments` argument to pass non-standard arguments to the solver.
  * Added `supports_unsat_proofs()` and `supports_onnx_operators_unsat_proofs()`.
  * Added `supports_non_standard(capability)` to query capabilities not defined by the standard, returning the lines of the solver's output.

* The wheels now ship the `.pyi` type stubs. Previously only `py.typed` was included, so type checkers saw no types for the package.

* All enums (`DType`, `SymbolKind`, `VerificationResult` and the theory enums) are now genuine `enum.Enum` subclasses.

* Wheels are now built for 32-bit (`i686`) and ARM (`aarch64`) Linux. 32-bit Windows (`win32`) wheels are no longer built.

# Version 1.1.0

* Added `vnnlib.query` as the new public namespace for the Python Query API. Existing root-level Query API names remain available for backwards compatibility and emit `DeprecationWarning`.

* Added `vnnlib.solver` as a public interface to VNN-LIB compliant solvers.

* Deprecated the incorrect `isometric_to` name in favour of the new correct `isomorphic_to` name.

* As per the standard, the type-checker now rejects floating point constants that aren't exactly representable in the chosen floating point type, i.e. if x is a variable with a type float32 then x < 0.1 is not a valid assertion as 0.1 cannot be precisely represented in float32.

# Version 1.0.1

* Added support for Python versions 3.12, 3.13, 3.14

# Version 1.0.0

* Initial release
