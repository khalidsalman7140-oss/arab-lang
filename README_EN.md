# ARAB — An Arabic Programming Language

A real programming language with fully Arabic syntax, keywords, libraries, and error messages.

Owner: Eng. Khaled Salman (khalidsalman7140@gmail.com) — Copyright 2027, MIT License.

## Quick start
Requires Python 3.8+.
```
python arab.py شغل examples/مرحبا.arab
```
The CLI, docs, installer messages, and standard library interfaces are in Arabic by design.

## Architecture for developers
- `arab/lexer.py` — tokenizer (Arabic keywords, Arabic-Indic digits, RTL-friendly, UTF-8)
- `arab/parser.py` — recursive-descent parser producing an Arabic-labelled AST
- `arab/interpreter.py` — tree-walking interpreter, environments, classes, exceptions
- `arab/pkm.py` — package manager with Arabic commands; Arabic interface modules over NumPy/Pandas/Matplotlib/Pillow/Scikit-learn
- `vscode-extension/` — VS Code extension (syntax highlight, completion, diagnostics, run button)

## Roadmap
- Standalone runtime (no Python dependency)
- More Arabic interface libraries (PyTorch, OpenCV, FastAPI...)
- Self-hosting compiler
