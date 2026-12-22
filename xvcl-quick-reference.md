# xvcl Quick Reference

Quick reference for xvcl (the Extended VCL compiler). See [README.md](README.md) for full documentation.

## Basic Usage

```bash
# Compile an xvcl file
xvcl input.xvcl -o output.vcl

# With include paths
xvcl input.xvcl -o output.vcl -I ./includes

# Debug mode
xvcl input.xvcl --debug
```

## Syntax Reference

### Constants

```vcl
#const NAME TYPE = value
// Type inferred from value:
#const NAME = value

// Examples:
#const PORT INTEGER = 8080
#const HOST STRING = "example.com"
#const ENABLED BOOL = True
#const VERSION FLOAT = 1.5

// Type inference (a list, then an integer):
#const BACKENDS = ["web1", "web2"]
#const TTL = 300
#const HALF_TTL = TTL // 2           # integer division, then a comment
```

The values of `#const`, `#for`, `#if` and `#elif` are Python, so `//` there divides.
Use `#` for comments at the end of these lines.

### Template Expressions

```vcl
{{expression}}

// Examples:
set req.http.X-Port = "{{PORT}}";
backend F_{{REGION}}_{{ENV}} { ... }
set req.http.X-Value = "{{PORT * 2}}";
set req.http.X-Hex = "{{hex(PORT)}}";

// Ternary expressions:
"{{value if condition else other}}"
```

### For Loops

```vcl
#for variable in iterable
#for var1, var2 in iterable   # tuple unpacking

// Examples:
#for i in range(5)
  backend web{{i}} { ... }
#endfor

#for name, port in [("web", 80), ("api", 8080)]
  backend {{name}} { .port = "{{port}}"; }
#endfor

#for idx, name in enumerate(NAMES)
  set req.http.X-{{idx}} = "{{name}}";
#endfor
```

### Conditionals

```vcl
#if condition
  // code when true
#elif other_condition
  // code when this condition is true instead (optional, repeatable)
#else
  // code when nothing above is true (optional)
#endif

// Examples:
#if PRODUCTION
  set req.http.X-Env = "prod";
#elif STAGING
  set req.http.X-Env = "staging";
#else
  set req.http.X-Env = "dev";
#endif
```

Write `#elif`, not `#else if`.

### Variables

```vcl
#let name TYPE = expression;

// Example:
#let timestamp STRING = strftime({"%Y-%m-%dT%H:%M:%SZ"}, now);
// Expands to:
//   declare local var.timestamp STRING;
//   set var.timestamp = strftime({"%Y-%m-%dT%H:%M:%SZ"}, now);
```

### File Includes

```vcl
#include "path/to/file.xvcl"
#include <path/to/file.xvcl>   // Angle bracket syntax

// Examples:
#include "includes/backends.xvcl"
#include "shared/security.xvcl"
```

A path can't use `../` to leave the directory it's searched in.
Use `-I` instead.

### Inline Macros

```vcl
#inline macro_name(param1, param2, ...)
expression
#endinline

// Examples:
#inline add_prefix(s)
"prefix-" + s
#endinline

#inline cache_key(url, host)
digest.hash_md5(url + "|" + host)
#endinline

// Usage:
set req.http.X-Key = cache_key(req.url, req.http.Host);
```

### Functions

```vcl
// Single return value
#def function_name(param1 TYPE, param2 TYPE) -> RETURN_TYPE
  // function body
  return value;
#enddef

// Multiple return values (tuple)
#def function_name(param TYPE) -> (TYPE1, TYPE2)
  // function body
  return value1, value2;
#enddef

// Examples:
#def normalize(path STRING) -> STRING
  declare local var.result STRING;
  set var.result = std.tolower(path);
  return var.result;
#enddef

#def parse(input STRING) -> (STRING, STRING)
  return "part1", "part2";
#enddef

// Usage:
set var.clean = normalize("/PATH");
set var.a, var.b = parse("input");
set req.hash += normalize(req.url);   // compound assignment works too
```

A call has to be the whole right side of a `set`, a `#let`, or a `return` in another function.

Calls can't be nested.
Store the inner result in a variable first.

Parameters and return values can be `STRING`, `INTEGER` or `BOOL`.
`FLOAT` isn't supported, because it would be rounded to three decimals.

A function can't be named after a VCL keyword or builtin function, like `add`, `log`, `if` or `regsub`.

A function can't have parameters that only differ by case, like `a` and `A`.

## Supported Types

- `INTEGER` - Whole numbers
- `STRING` - Text strings
- `FLOAT` - Decimal numbers
- `BOOL` - `True`/`False` (or `true`/`false`)

## Built-in Functions (in expressions)

- `range(n)` - Number sequence 0 to n-1
- `len(list)` - List length
- `str(x)` - Convert to string
- `int(x)` - Convert to integer
- `hex(n)` - Hexadecimal
- `format(x, fmt)` - Format values
- `enumerate(iterable)` - Enumerate with indices
- `min(...)` - Minimum value
- `max(...)` - Maximum value
- `abs(n)` - Absolute value

## Command-Line Options

| Option               | Description                                         |
| -------------------- | --------------------------------------------------- |
| `input`              | Input xvcl file (required)                          |
| `-o, --output`       | Output VCL file (default: replaces .xvcl with .vcl) |
| `-I, --include`      | Add an include search path (repeatable)             |
| `--debug`            | Enable debug output with expansion traces           |
| `--source-maps`      | Add source map comments                             |
| `-v, --verbose`      | Verbose output (alias for --debug)                  |
| `--error-format`     | Error output format: `text` (default) or `json`     |

## Common Patterns

### Backend generation from a list

```vcl
#const BACKENDS = ["web1", "web2", "web3"]

#for backend in BACKENDS
backend F_{{backend}} {
  .host = "{{backend}}.example.com";
  .port = "443";
}
#endfor
```

### Environment-specific configuration

```vcl
#const PRODUCTION = True
#const CACHE_TTL = 3600 if PRODUCTION else 60
#const BACKEND_HOST = "prod.example.com" if PRODUCTION else "dev.example.com"

#if PRODUCTION
  set req.http.X-Environment = "production";
#else
  set req.http.X-Environment = "development";
#endif
```

### Reusable string manipulation

```vcl
#inline normalize_host(host)
std.tolower(regsub(host, "^www\.", ""))
#endinline

set req.http.X-Clean-Host = normalize_host(req.http.Host);
```

### Complex reusable logic

```vcl
#def should_cache(url STRING, method STRING) -> BOOL
  if (method != "GET" && method != "HEAD") {
    return false;
  }
  if (url ~ "^/api/") {
    return false;
  }
  return true;
#enddef

set var.cacheable = should_cache(req.url, req.method);
```

## Macros vs Functions

| Use Case               | Use This |
| ---------------------- | -------- |
| Simple expression      | Macro    |
| String concatenation   | Macro    |
| Complex logic          | Function |
| Multiple statements    | Function |
| Multiple return values | Function |
| Zero overhead needed   | Macro    |

## Error Messages

Common errors and solutions:

| Error                     | Solution                          |
| ------------------------- | --------------------------------- |
| Name 'X' is not defined   | Check constant/variable spelling  |
| Invalid #const syntax     | Use: `#const NAME TYPE = value`   |
| No matching #endfor       | Add the closing `#endfor`         |
| Circular include detected | Restructure the includes          |
| Cannot find included file | Check the path; use the `-I` flag |

## Workflow

```bash
# 1. Write xvcl file
vim main.xvcl

# 2. Compile
xvcl main.xvcl -o main.vcl

# 3. Validate with Falco
falco lint main.vcl

# 4. Test
falco test main.vcl

# 5. Deploy
# (upload main.vcl to Fastly)
```

## Tips

- Use the `.xvcl` extension for xvcl files
- Keep constants at the top of files
- Comment your macros and functions
- Use `--debug` when troubleshooting
- Validate generated VCL with Falco
- Use version control for both xvcl files and generated output (or just the xvcl files)
- Arrays and function calls can span multiple lines for readability

---

For detailed documentation with examples, see [README.md](README.md).
