# Changelog

All notable changes to xvcl will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.10.0] - 2026-12-22

### Added

- `return` values can span several lines or be in parentheses, and a function can return the tuple of another function
- `#elif(CONDITION)` works without a space
- A call can be on the line after `set x =`

### Changed

- `#else if`, empty arguments, empty return values, a `return` without `;`, and calls to functions whose name comes from a template are now errors
- Function parameters can't differ only by case
- Files are always read and written as UTF-8

### Fixed

- `#let` could swallow or drop the code after it, depending on the strings and comments it contained
- Nested dictionaries over several lines were refused
- Constants made with `enumerate()` were empty after their first use
- Function and macro parameters weren't replaced after a minus sign
- A comment at the end of a macro or of an argument hid the rest of the line
- Macros used inside `{{ }}` didn't support `//`, `-` or lists
- `#def` refused tabs before types, and some comments after the return type
- Large files took much longer than needed to compile
- A build failed when the terminal couldn't print the check mark
- Python warnings were mixed with the JSON errors
- A directory could hide an included file

## [2.9.0] - 2026-11-18

### Added

- `#elif`
- Compound assignments with function calls, such as `set x += f();`

### Changed

- FLOAT function parameters and results are refused, since they would be rounded
- Function names that Fastly or Falco reserve, such as `add`, are refused
- Calls that can't compile to valid VCL, stray closing directives and risky repeated includes are errors
- Constants and includes are read in source order

### Fixed

- Function headers are removed once read, so they never reach the origin
- Errors point to the right file and line
- Colors are only printed on a terminal

## [2.8.3] - 2026-07-11

### Fixed

- Constants can be used inside comprehensions

## [2.8.2] - 2026-07-10

### Security

- `#include` paths can't leave the include directories

## [2.8.1] - 2026-03-24

### Added

- Example: ipcrypt-nd

## [2.8.0] - 2026-03-19

### Added

- Structured errors with rule names, help, and the include chain
- JSON errors with `--error-format json`

### Fixed

- Booleans are written as `true` and `false`, as VCL requires

## [2.7.0] - 2026-02-02

### Added

- Multiline support for arrays and function calls - expressions can now span multiple lines for better readability
- Comprehensive test suite with 39 tests covering features, error handling, and Falco validation

### Changed

- Improved quick reference documentation with better descriptions and multiline tip
- Updated command-line option descriptions for clarity

### Fixed

- String-aware parenthesis matching in macro expansion - parentheses inside string literals are now correctly ignored
- Iterator consumption bug in for loop debug logging
- Word boundary checking in block matching to prevent `#ifdef` matching `#if`

## [2.6.0] - 2026-01-06

### Added

- Tuple unpacking in for loops: `#for name, port in BACKENDS`
- Support for `enumerate()` in for loops: `#for idx, item in enumerate(LIST)`

### Fixed

- String-aware argument parsing in macros - commas and parentheses inside strings no longer break parsing

## [2.5.0] - 2025-11-26

### Added

- Inline macros with `#inline`/`#endinline` for zero-overhead text substitution
- Functions with single and tuple return values using `#def`/`#enddef`
- `#let` directive for combined variable declaration and initialization
- Debug mode (`--debug`) with expansion traces
- Source maps (`--source-maps`) for tracking generated code origin

### Changed

- Multi-pass compilation for proper forward references and scoping

## [2.4.0] - 2025-11-01

### Added

- File includes with `#include` directive
- Include-once semantics and circular dependency detection
- Include path configuration with `-I` flag

## [2.3.0] - 2025-10-15

### Added

- Conditional compilation with `#if`/`#else`/`#endif`
- Boolean constants and expressions

## [2.2.0] - 2025-10-01

### Added

- For loops with `#for`/`#endfor`
- `range()` function for numeric iteration
- List iteration support

## [2.1.0] - 2025-09-15

### Added

- Template expressions with `{{expression}}` syntax
- Built-in functions: `len()`, `str()`, `int()`, `hex()`, `format()`, `min()`, `max()`, `abs()`

## [2.0.0] - 2025-09-01

### Added

- Constants with `#const` directive
- Type checking for INTEGER, STRING, FLOAT, BOOL
- Type inference when type is omitted

### Changed

- Complete rewrite as single-file compiler
- Zero external dependencies (Python standard library only)

## [1.0.0] - 2025-08-01

### Added

- Initial release
- Basic VCL preprocessing
