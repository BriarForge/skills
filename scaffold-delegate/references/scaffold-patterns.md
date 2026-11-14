# Scaffold patterns

The scaffold must compile, be wired into its callers, and fail at runtime only inside the
stubs, with the string `WORKER-TODO` in the failure. Put interfaces in files the worker may
not edit wherever the language allows it, and bodies in files it may.

## Contract docstring (any language)

```text
<One line: what it does, in domain terms.>

Args:      each parameter, its unit or format, and what values are valid.
Returns:   what, in which order, and what an empty result looks like.
Errors:    each error raised or returned, and the exact condition.
Pre:       what the caller guarantees.
Post:      what is true afterwards (state changed, files written, nothing else touched).
Example:   one concrete input -> output.
Perf:      only if it matters ("called per frame; no allocation", "n up to 1e6, O(n log n)").
```

Weaker models follow examples more reliably than rules. A docstring example and a test
table do more than a paragraph.

## Python

```python
# api.py  (locked)
from typing import Protocol
from dataclasses import dataclass

class ParseError(ValueError): ...

@dataclass(frozen=True)
class Header:
    name: str
    value: str

class HeaderParser(Protocol):
    def parse(self, raw: bytes) -> list[Header]: ...

# impl.py  (worker edits)
from .api import Header, ParseError

def parse_headers(raw: bytes) -> list[Header]:
    """Parse an HTTP/1.1 header block. ... (contract docstring)"""
    raise NotImplementedError("WORKER-TODO: parse_headers")
```

Type check with `mypy --strict` or `pyright` in the verify command when the project uses it.

## TypeScript

```ts
// types.ts (locked)
export interface Invoice { id: string; totalCents: number; lines: Line[] }
export type ValidationError = { field: string; message: string };

// validate.ts (worker edits)
import type { Invoice, ValidationError } from "./types";
/** Validate an invoice before saving. ... */
export function validateInvoice(inv: Invoice): ValidationError[] {
  throw new Error("WORKER-TODO: validateInvoice");
}
```

Verify with `tsc --noEmit` plus the test runner. Forbid `any`, `@ts-ignore` and `as unknown as`.

## C# / .NET

Interface in a locked file; implementation class with
`throw new NotImplementedException("WORKER-TODO: Resize");`. Keep nullable reference types
on so the compiler enforces the contract.

## C++ / Qt

The header is the contract and is locked; the `.cpp` holds stubs:

```cpp
QImage Effects::dropShadow(const QImage& src, int radius) {
    Q_UNUSED(src); Q_UNUSED(radius);
    qFatal("WORKER-TODO: Effects::dropShadow");
}
```

Ownership, threading and signal/slot wiring stay with the coordinator. State in the
docstring which thread a function runs on and who owns returned pointers.

## Rust

Traits and types in a locked module; bodies as `todo!("WORKER-TODO: decode_frame")`.
`cargo clippy -- -D warnings` in the verify command catches a lot of weak-model sloppiness.

## Go

Interfaces and types in a locked file; `panic("WORKER-TODO: Normalize")` in bodies.
`go vet` plus `go test ./pkg/...`.

## Tests as specification

- Table-driven tests: one row per behaviour, including empty input, maximum size, invalid
  input and each error. The table *is* the spec the worker reads.
- Assert exact values and exact error types, not "is truthy".
- Holdout tests: same style, different values, kept outside the worker's working directory.
  Keeping them out of sight is by obscurity, not a sandbox; their job is to catch
  overfitting, not to resist an adversary.
- For UI: a screenshot or DOM snapshot test the coordinator owns, plus the coordinator's own
  look at the running app. Weaker models are especially prone to "it renders" being reported
  as "it works".

## Slicing rules

- One work order = one cohesive behaviour, 1-3 editable files, about 20-200 new lines.
- Leaf functions first; orchestration functions that call them later (or by the coordinator).
- A unit must be testable alone; if it needs a fake, the coordinator writes the fake.
- Two workers never share an editable file. Shared registration files (routes, DI
  containers, CMakeLists, module indexes) are edited by the coordinator during scaffolding.
