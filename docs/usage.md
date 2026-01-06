# Mynt language usage (current implementation)

This guide documents what **currently works** in the compiler and parser. Anything not covered here should be treated as out of scope or future work.

## File structure
- A file must include both `main { ... }` and `load { ... }` function blocks.
- Variable declarations appear at top-level, before or after functions.

## Declaring variables
- Numbers: `number #g10 = 10`
- Scores with inline scoreboard bindings: `score #magictest = 0 | minecraft.used:minecraft.carrot_on_a_stick`
- Loadable entities: `zombie #gruntzombie = './mobs/grunt.json'`
  - JSON objects can be embedded with `{ ... }` or referenced via a string path.
- Supported primitive types: `score`, `number`, `zombie`, `pig`, `chicken`, `enderman`.
- `important` prefix is kept on the variable entry for future semantics: `important number #critical = 1`

## Functions
- Define functions as `name { ... }`. The special names `main` and `load` are required.
- Bodies may contain:
  - Raw Minecraft command lines (any line not starting with a keyword/primitive). Example:
    - `$say @a Fire!`
    - `$summon creeper`
  - `run otherFunction [delay <number><t|s>]`
    - Emits a scheduled call string via `funchelper.schedule`.
  - `if <expression> { ... } [else { ... }]`
    - Conditions support `== != > < >= <=` and boolean `and/or/nor`.
    - Identifiers in conditions must refer to declared variables and numeric comparisons require numeric variables.

## Expressions
- Literals: numbers, identifiers (including `#`-prefixed), and nested expressions with the operators above.
- Expressions are used in `if` statements and for non-score assignments.

## Compilation output
- Variables are stored in `"<filename>-mynt.json"` under `variables` with `name`, `type`, optional `data`, and optional `important`.
- Functions are stored under `functions` mapping function names to ordered command strings (including pseudo-condition markers like `#if`).
- The compiler raises errors for:
  - Duplicate variable declarations.
  - Referencing undeclared variables.
  - Using non-numeric variables in numeric comparisons.
  - Missing `main` or `load` functions.

## Pseudo-code placeholders
Some features are scaffolded with pseudo markers (e.g., `#if`, `#else`) where future work will translate conditions to Minecraft `execute` syntax and handle event-driven branching.
