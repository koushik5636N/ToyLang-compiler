# End-to-End Compiler Design

This document outlines the plan for designing and implementing an end-to-end compiler for a custom Domain-Specific Language (DSL) called `ToyLang`. The compiler will be written in Python and will target LLVM (using the `llvmlite` library) to generate a native executable.

## Goal Description

Build a complete compilation pipeline from source code to native executable. The stages of the pipeline will include:
1. **Lexical Analysis (Lexer)**: Convert the raw source code string into a stream of tokens.
2. **Syntax Analysis (Parser)**: Process the tokens into an Abstract Syntax Tree (AST) using a custom Recursive Descent parser (building it from scratch to demonstrate compiler core principles).
3. **Code Generation (Backend)**: Traverse the AST and emit LLVM Intermediate Representation (IR) using the `llvmlite` Python bindings.
4. **Compilation & Linking**: Compile the generated LLVM IR to a native object file and link it using a system linker (or execute it using LLVM's Just-In-Time (JIT) compiler).

## The Custom DSL (`ToyLang`)

We will design `ToyLang` as a simple, statically typed imperative language. 

**Features:**
- Numeric types: `int`, `float`.
- Arithmetic expressions (`+`, `-`, `*`, `/`).
- Variable declarations and assignments.
- Control Flow (`if` expressions/statements).
- Ability to call external C functions (e.g., `printf`) to produce output.

**Example `ToyLang` Source Code:**
```
extern printf(format: i8*, val: int) -> int;

def main() -> int {
    let a: int = 10;
    let b: int = 20;
    let result: int = a + b * 2;
    
    printf("Result is: %d\n", result);
    return 0;
}
```

## Proposed Changes

### 1. Requirements & Setup
#### [NEW] `requirements.txt`
Will include `llvmlite` for LLVM bindings binding.

### 2. Lexer and AST
#### [NEW] `lexer.py`
A regular-expression-based tokenizer to break down `ToyLang` code into a list of tokens (`IDENTIFIER`, `NUMBER`, `OPERATOR`, `KEYWORD`).
#### [NEW] `ast_nodes.py`
Data classes representing the Abstract Syntax Tree (e.g., `NumberNode`, `BinaryOpNode`, `VarDeclNode`, `FunctionDefNode`).

### 3. Parser
#### [NEW] `parser.py`
A recursive descent parser that reads the token stream and constructs the AST.

### 4. LLVM Code Generation
#### [NEW] `codegen.py`
An AST visitor that leverages `llvmlite.ir` to translate AST nodes into LLVM IR building blocks (modules, functions, blocks, instructions).

### 5. Compiler Driver
#### [NEW] `compiler.py`
The main entry point. It orchestrates reading the source, lexing, parsing, and code generation. It will then pass the LLVM IR to `llvmlite.binding` to output an object file or object code, and finally generate the native executable.
#### [NEW] `example.tl`
The example source file written in `ToyLang` to be tested.

## User Review Required

> [!IMPORTANT]
> - Since we are targeting Windows and generating native executables usually requires a system C compiler (like `gcc`, `clang`, or MSVC) to link the final object file, do you have a C compiler installed and available in your system `PATH`? If not, we can either write the compiler to utilize LLVM's JIT (Just-In-Time) execution engine so the code can execute without creating an `.exe`, OR we can compile the DSL to C code, which is highly portable.
> - Please approve if `ToyLang` (described above) covers enough aspects of a custom DSL that you want to see.

## Verification Plan
### Automated Tests
- Parse and compile `example.tl` using `python compiler.py example.tl`.
- Run the compiled binary (or JIT execute it) and verify that it outputs the correct mathematical result to the console.
