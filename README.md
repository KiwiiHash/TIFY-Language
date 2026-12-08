# tinyF Documentation
### (Now Part of ORBIT Development)

**tinyF is finished.** The language is complete and will not receive any more updates. Development effort has moved on so that focus can go to another programming language called **ORBIT**. tinyF will remain available and stable as-is.

In its final version, the interpreter has been **ported to Rust via AI**. The original first version, which was written in Python before the port, will be added to this repository soon.

tinyF is a tiny interpreted language. This documentation describes the final version of the language.

Why name it tinyF? 
Well because most popular programming languages uses a singular letter or symbol, so why not go with the flow. And for the "tiny" part well, because this programming language is small, and in all honestly not recommended for actual development. The first interpreter was written in Python and later ported to Rust using AI.

## Contents

1. [Getting started](#1-getting-started)
2. [Program structure](#2-program-structure)
3. [Output: `show`](#3-output-show)
4. [Variables](#4-variables)
5. [Math](#5-math)
6. [Input: `handle`](#6-input-handle)
7. [Conditionals](#7-conditionals)
8. [Loops](#8-loops)
9. [How a program runs](#9-how-a-program-runs)
10. [Error reference](#10-error-reference)
11. [Complete example](#11-complete-example)
12. [Known limitations](#12-known-limitations)
13. [Quick reference](#13-quick-reference)

## 1. Getting started

To run tinyF you need either the Rust interpreter (the final version) or Python 3.8 or later for the original Python interpreter.

Save this as `hello.tify`:

```TinyF
show[12]("Hello, tinyF")
```

Run it with the Rust interpreter:

```
tinyf hello.tify
```

Or with the original Python interpreter:

```
python tinyf.py hello.tify
```

Output:

```
Hello, tinyF
```

Programs should use the `.tify` extension. Other extensions still run, but print a warning.

| Exit code | Meaning |
|---|---|
| `0` | The program finished successfully |
| `1` | A tinyF error occurred |
| `2` | Wrong command usage, or the file could not be opened |

## 2. Program structure

- Write one statement per line.
- Blank lines are ignored.
- Keywords are case-sensitive. All keywords are lowercase, including `[math ...]` and `[math.modify(...)]`. A capital letter in a keyword is a syntax error.

### Comments

A comment is a whole line starting with `#`. Comments after a statement on the same line are not supported.

```TinyF
# This is a comment
show[2]("ok")
```

### Indentation

Indentation defines the body of a conditional block or a loop.

- Use 4 spaces or 1 tab per level. Spaces and tabs must not be mixed on one line, and a tab counts as 4 spaces.
- All lines in the same block must have the same indentation.
- The first statement of a program must not be indented.

## 3. Output: `show`

```
show[N]("text")
```

Prints the text followed by a new line. `N` is the number of characters you reserve for it.

```TinyF
show[5]("Hello")
show[22]('Single quotes work too')
```

Rules:

- `N` is required. `show("Hi")` gives `reserved space not specified`.
- The text must fit within `N`.
- `show` prints quoted text only, not variables. To print a number variable, use `[math a]`.

### The 1,000,000-character budget

The `N` values of **all** `show` statements in a program may add up to at most 1,000,000. Otherwise the error is `Data too heavy`.

- The reserved sizes are counted, not the actual text lengths.
- Every `show` counts once, including those in branches that never run.
- A `show` inside a loop counts once for the line in the source, however many times the loop repeats.
- Output from `[math]` and `[handle]` does not count.

## 4. Variables

A variable must be declared before it is used. All variables are global.

**Variables cannot be created inside `if`, `but_if` or `else_try` blocks.** Any declaration there gives `malformed syntax`, even if the branch would never run. Declare the variable before the conditional, then change it inside with `[math.modify]` or `[handle]`:

```TinyF
type.variable a (unite : 1)
if a (equal) 1:
    [math.modify(a + 1) a]
[math a]
```

Output: `2`

Loop bodies are different: a variable may be declared directly in a loop body and it stays available after the loop ends (see [Loops](#8-loops)).

Use names made of letters, digits and underscores, starting with a letter or underscore. Avoid Python keywords such as `and`, `or`, `not`, `if` and `in`.

### Numbers

```
type.variable <name> (unite : <expression>)
```

```TinyF
type.variable age (unite : 20)
type.variable price (unite : 9.5)
type.variable total (unite : price * 2)
[math total]
```

Output: `19`

### Math declarations

```
type.math <name> (unite : <expression>)
```

Declares a number from the result of a math expression.

```TinyF
type.math a (unite : 5 + 5)
[math a]
```

Output: `10`

`type.math` and `type.variable` behave the same. In fact, any `type.<word> <name>` other than `type.reg` declares a number.

### Strings

```
type.reg <name> (unite : "text")
```

```TinyF
type.reg city (unite : "Manila")
if city (equal) "Manila":
    show[5]("Match")
```

Output: `Match`

The value must be a quoted string. A number here gives `type mismatch`. Strings cannot be used in math.

### Declarations without a name

If the name is left out, the word after `type.` becomes the name.

```TinyF
type.score (unite : 3)
[math score]
```

Output: `3`

`type.reg (unite : "x")` creates a string named `reg`.

### Changing a value

There is no `a = 5` syntax. A line like that gives `variable doesn't exist`. To change a value:

- use `[math.modify(...)]` for numbers,
- use `[handle]` to read a new value from input, or
- declare the variable again (outside conditional blocks).

## 5. Math

### Operators

| Operator | Meaning | Example | Result |
|---|---|---|---|
| `+` | Add | `7 + 2` | `9` |
| `-` | Subtract or negate | `7 - 2` | `5` |
| `*` | Multiply | `7 * 2` | `14` |
| `/` | Divide | `7 / 2` | `3.5` |
| `//` | Floor divide | `7 // 2` | `3` |
| `%` | Remainder | `7 % 2` | `1` |
| `**` | Power | `7 ** 2` | `49` |

Parentheses are supported, and operator precedence follows Python.

Expressions may contain only numbers, number variables, these operators and parentheses. Function calls, comparisons and strings are not allowed. Python builtins are not available.

### Print a result: `[math]`

```
[math <expression>]
```

```TinyF
[math (2 + 3) * 4]
[math 8 / 2]
```

Output:

```
20
4
```

A decimal result with no fractional part prints as a whole number.

### Update a variable: `[math.modify]`

```
[math.modify(<expression>) <variable>]
```

Evaluates the expression and stores the result in the variable. It prints nothing.

```TinyF
type.variable a (unite : 5)
[math.modify(a + 5) a]
# a is now 10
[math a]
```

Output: `10`

The expression may use the target variable and other variables:

```TinyF
type.variable a (unite : 4)
type.variable b (unite : 3)
[math.modify(a * b + 1) a]
[math a]
```

Output: `13`

| Situation | Error |
|---|---|
| Target variable does not exist | `variable doesn't exist` |
| Target is a string | `type mismatch: cannot modify string with math` |
| Expression uses an undeclared variable | `variable doesn't exist` |
| Expression uses a string variable | `type mismatch` |
| Division by zero | `division by zero` |

## 6. Input: `handle`

```
[handle[N](<variable>)]
[handle[N]()]
```

Reads one line of input, keeping at most `N` characters. Longer input is cut off without an error.

- With a variable, the input is stored in it. The variable must already be declared.
- With empty parentheses, the input is printed back.

```TinyF
type.reg name (unite : "")
show[10]("Your name?")
[handle[20](name)]
if name (equal) "Ana":
    show[8]("Hi, Ana!")
```

For a number variable, the input must be a number, otherwise the error is `type mismatch`. For a string variable, the input is stored as typed.

If there is no more input, an empty value is read. `handle` shows no prompt, so use `show` first if you want one.

## 7. Conditionals

```
if <left> (<comparator>) <right>:
    ...
but_if <left> (<comparator>) <right>:
    ...
else_try:
    ...
```

`but_if` and `else_try` are optional. You can have several `but_if` blocks. Only the first matching branch runs.

| Comparator | Meaning |
|---|---|
| `equal` | equal to |
| `not_equal` | not equal to |
| `greater` | greater than |
| `less` | less than |
| `greater_equal` | greater than or equal to |
| `less_equal` | less than or equal to |

Each side may be a variable, a whole number, a decimal or a quoted string. Expressions such as `a + 1` are not allowed in a condition. Calculate the value first:

```TinyF
type.variable a (unite : 4)
type.math next (unite : a + 1)
if next (greater) 5:
    show[3]("big")
but_if next (equal) 5:
    show[4]("five")
else_try:
    show[5]("small")
```

Output: `five`

Blocks can be nested. A number and a string are never `equal`. Comparing them with `greater`, `less`, `greater_equal` or `less_equal` gives `type mismatch`.

## 8. Loops

A loop repeats an indented block. All loops start with `type.argument loop`. The body is indented by 4 spaces or 1 tab, like an `if` block. There are three forms.

### 8.1 Infinite loop

```
type.argument loop():
    ...
```

```TinyF
type.argument loop():
    show[3]("Hii")
```

The block repeats forever and prints `Hii` again and again. Press **Ctrl+C** to stop it. tinyF catches the interrupt, so there is no error message or traceback. The program carries on after the loop (see [8.4](#84-continue-after-the-loop)) and exits with code `0`.

### 8.2 Loop with a header condition

```
type.argument loop([if <left> (<comparator>) <right>]):
    ...
```

The body runs only while the condition is true. The condition is checked again **before every pass**, so a loop whose condition is false at the start never runs its body. The comparators and the left and right values are the same as for `if` (see [Conditionals](#7-conditionals)).

```TinyF
type.variable a (unite : 13)
type.variable b (unite : 10)
type.argument loop([if a (greater) b]):
    show[5]("Hello")
    [math.modify(a - 1) a]
show[30]("Must continue here")
```

Output:

```
Hello
Hello
Hello
Must continue here
```

The body must change something the condition depends on, otherwise the loop never ends. Variables named in the header must be declared before the loop.

### 8.3 Ending a loop: `loop(end)`

```
type.argument loop(end)
```

When `loop(end)` runs inside a loop body, the loop stops at once and the rest of the body is skipped. It is usually placed inside an `if` or `else_try` block:

```TinyF
type.variable n (unite : 0)
type.argument loop():
    [math.modify(n + 1) n]
    if n (greater) 4:
        type.argument loop(end)
    else_try:
        [math n]
show[4]("done")
```

Output:

```
1
2
3
4
done
```

`loop(end)` only ends the **innermost** loop it is inside. Using it outside any loop gives `loop(end) used outside a loop`.

### 8.4 Continue after the loop

A loop can finish in three ways:

- `loop(end)` runs,
- the header condition becomes false, or
- you press Ctrl+C.

In every case the program resumes at the **first statement after the loop block**, which is the next line that is not indented under the loop. Whatever was left of the loop body is skipped. In the example in 8.2, `Must continue here` prints after the third `Hello`.

With nested loops, `loop(end)` and a false header condition end only the loop they belong to. Ctrl+C ends the whole outermost loop, so the program continues after the outermost loop.

### 8.5 Rules for loops

- **Budget:** `show` statements in a loop count once toward the 1,000,000-character budget, not once per repeat.
- **Variables:** a variable declared directly in a loop body stays after the loop ends. If the loop never ran, because its header was false from the start, the variable was never created and using it gives `variable doesn't exist`. Declarations inside an `if` inside a loop are still not allowed.
- **Nesting:** loops can be placed inside loops, and inside `if` blocks. A loop inside an `if` block must not declare variables, because the `if` rule applies.
- **Errors:** errors inside a loop behave the same as anywhere else. They stop the program.

| Error | Cause |
|---|---|
| `loop(end) used outside a loop` | `loop(end)` is not inside any loop |
| `malformed loop header` | A `type.argument loop...` line that does not match one of the forms above, for example a missing `]`, `)` or `:` |
| `variable doesn't exist` | The header condition names an undeclared variable |

### 8.6 Example programs

- `example_infinite_loop.tify`: an infinite loop to stop with Ctrl+C, with notes in its comments.
- `example_conditional_loop.tify`: the header form, `loop(end)`, and nested loops.

```
tinyf example_infinite_loop.tify
tinyf example_conditional_loop.tify
```

## 9. How a program runs

The interpreter works in stages:

1. **Parse:** read the whole file and check its syntax.
2. **Check:** verify reserved sizes, the 1,000,000-character budget, and variable references.
3. **Run:** execute the statements in order.

An error in stage 1 or 2 stops the program before anything is printed. An error during stage 3 stops it at that point, and earlier output remains.

## 10. Error reference

Errors are printed to standard error, and the exit code is `1`. Messages do not include line numbers.

| Message | Cause | When |
|---|---|---|
| `malformed syntax` | Unrecognized line, bad indentation, declaration inside a conditional block, invalid expression, or a calculation that cannot be completed | Before running, or while running for failed calculations |
| `reserved space not specified` | `show` without `[N]` | Before running |
| `reserved space too small` | Text is longer than `N` | Before running |
| `Data too heavy` | Reserved sizes total more than 1,000,000 | Before running |
| `variable doesn't exist` | Undeclared variable, a loop header naming an undeclared variable, or `a = 5` style assignment | Before running, or while running if the variable's declaration was inside a loop that never ran |
| `loop(end) used outside a loop` | `loop(end)` is not inside any loop | Before running |
| `malformed loop header` | A `type.argument loop...` line that does not match any loop form | Before running |
| `type mismatch` | String used in math, non-string given to `type.reg`, non-numeric input for a number, or ordering a string against a number | Before or while running |
| `type mismatch: cannot modify string with math` | `[math.modify]` targets a string | Before running |
| `division by zero` | `/`, `//` or `%` by zero | While running |

## 11. Complete example

```TinyF
# Score checker
show[17]("Enter your score:")
type.variable score (unite : 0)
[handle[3](score)]

type.math bonus (unite : 5 * 2)
[math.modify(score + bonus) score]
[math score]

if score (greater_equal) 90:
    show[9]("Excellent")
but_if score (greater_equal) 60:
    show[6]("Passed")
else_try:
    show[9]("Try again")
```

With the input `85`, the output is:

```
Enter your score:
95
Excellent
```

## 12. Known limitations

- The language is **finished** and will not receive any more updates, as development focus has moved to ORBIT.
- There are no functions.
- A loop without a header condition and without a reachable `loop(end)` never stops by itself. Stop it with Ctrl+C.
- Strings cannot be joined, and there is no statement that prints a string variable.
- Very large powers, such as `9 ** 9 ** 9`, can make the interpreter appear to freeze.

## 13. Quick reference

| Statement | Purpose |
|---|---|
| `# comment` | Comment line |
| `show[N]("text")` | Print text |
| `type.variable a (unite : 5)` | Declare a number |
| `type.math a (unite : 5 + 5)` | Declare a number from an expression |
| `type.reg s (unite : "hi")` | Declare a string |
| `[math a + 1]` | Print a result |
| `[math.modify(a + 1) a]` | Update a number |
| `[handle[N](a)]` | Read input into a variable |
| `[handle[N]()]` | Read input and print it |
| `if a (equal) 1:` | Start a conditional |
| `but_if a (less) 1:` | Additional condition |
| `else_try:` | Fallback branch |
| `type.argument loop():` | Infinite loop (Ctrl+C to stop) |
| `type.argument loop([if a (less) 5]):` | Loop while the condition is true |
| `type.argument loop(end)` | End the innermost loop |
