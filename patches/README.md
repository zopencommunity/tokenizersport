# tokenizersport patches

## zos.patch
Applied to the tokenizers 0.23.3 source for z/OS cross-compilation:

1. `bindings/python/Cargo.toml` — adds `[patch.crates-io]` overlay entries (pyo3
   0.29.2, target-lexicon, libc, getrandom); removes `pyo3-async-runtimes` and
   `tokio` (async support disabled — z/OS has no tokio/mio).

2. `bindings/python/src/lib.rs` — `tokio` import and `TOKIO_RUNTIME` cfg-gated
   for non-z/OS.

3. `bindings/python/src/tokenizer.rs` — all async methods (`async_encode`,
   `async_encode_batch`, `async_encode_batch_fast`, `async_decode`,
   `async_decode_batch`) replaced with `PyNotImplementedError` fallbacks.
   Users use the sync `encode`/`decode` methods.

## pyproject.patch
Creates a minimal `pyproject.toml` at the repo root (the upstream one is in
`bindings/python/`) so zopen-build recognizes the source as a Python project.

## esaxx/ (vendored)
The SA-IS suffix array C++ implementation (esaxx-rs 0.1.10's bundled source)
compiled natively on z/OS with clang++ instead of being cross-compiled (build
scripts compile C code as ELF, not GOFF).

## wheel_builder.py / smoke_test.py
Python scripts used by the buildenv (kept outside the buildenv heredoc to avoid
tag/encoding issues with buildenv embedding).

## Build notes

- **oniguruma C library is linked from the zopen oniguruma port** (GOFF), not
  cross-compiled from the build script (which produces ELF on LoP). This is
  the standard zopen pattern: use pre-built zopen libraries for C deps.
- The Python bindings' codegen objects (`tokenizers.tokenizers.*.rcgu.o`) must
  be collected separately from the rlib objects — they're standalone files in
  the deps dir, not inside any rlib.
- The check phase uses the **system Python** (`/usr/lpp/IBM/cyp/v3r12/pyz/bin/python3.12`)
  not the venv Python — the venv triggers a pyo3 TLS crash
  (PyThread_release_lock 0C4) that doesn't happen with the system Python.

## Known limitations
- Async methods return NotImplementedError (sync methods fully functional).
- The check phase must use system Python, not venv Python (pyo3 TLS issue).
