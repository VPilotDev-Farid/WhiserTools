<div align="center">
  <img src="docs/assets/whiser-logo.jpg" alt="WHISER logo" width="720">
  <h1>WHISER</h1>
  <p><strong>Find the mistake. Understand it. Keep your code yours.</strong></p>
</div>

---

A small terminal tool for the moment when a script refuses to run and the error message refuses to explain itself.

Whiser checks Python, JavaScript, and Rust source files. It points to the reported location, translates compiler output into a plain-language explanation, and keeps the original source intact unless you explicitly request a safe formatting fix.

## A quick look

```bash
whiser -path ./project/index.js
```

Choose the output language:

```bash
whiser -id -path ./project/index.js
whiser -e -path ./project/index.js
whiser --e -path ./project/index.js
```

| Option | Language |
| --- | --- |
| *(none)* | English |
| `-id` | Indonesian |
| `-e` | English |
| `--e` | Spanish |

## What it checks

- **Python** — parses the source with Python's built-in syntax parser.
- **JavaScript** — checks syntax with Node.js.
- **Rust** — asks `rustc` to validate the source without producing a program.

Whiser explains the location and gives a short description of what the parser found. The original compiler message is also shown, so the explanation does not hide useful technical detail.

## About automatic fixes

Whiser is deliberately conservative. It does not rewrite functions, rename variables, change program flow, or guess what your code was meant to do.

The optional `--fix` flag only removes trailing spaces and ensures the file ends with a newline:

```bash
whiser -path ./project/index.js --fix
```

Syntax errors that require a programming decision are explained, not silently rewritten. Review your file and run the scan again after making a change.

## Requirements

- Rust toolchain (`cargo`) to build the command.
- Python 3 to run the scanner engine.
- Node.js for JavaScript syntax checks.
- `rustc` for Rust syntax checks.

Python checks work without Node.js or `rustc`. Missing language tools are reported rather than guessed.

## Install

### Windows

Install Rust and Python 3, then open PowerShell in the cloned repository:

```powershell
git clone https://github.com/VPilotDev-Farid/WhiserTools.git
cd WhiserTools
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\install.ps1
```

Close and reopen the terminal. Then:

```powershell
whiser -path .\project\index.js
```

### Termux (Android)

Install the required packages:

```bash
pkg update
pkg install git rust python nodejs
```

Clone and install:

```bash
git clone https://github.com/VPilotDev-Farid/WhiserTools.git
cd WhiserTools
chmod +x scripts/install.sh
./scripts/install.sh
```

If the command is not found, add the local bin directory to your shell path:

```bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
source ~/.bashrc
```

Example using Android shared storage:

```bash
termux-setup-storage
whiser -id -path /storage/emulated/0/project/index.js
```

### Linux

Install Git, Rust, and Python 3 using your distribution's package manager. Install Node.js too if you want JavaScript checks. Then:

```bash
git clone https://github.com/VPilotDev-Farid/WhiserTools.git
cd WhiserTools
chmod +x scripts/install.sh
./scripts/install.sh
```

Make sure `~/.local/bin` is in your `PATH`.

### macOS

Install the command-line tools you need. Homebrew users can run:

```bash
brew install git rust python node
```

Then install Whiser:

```bash
git clone https://github.com/VPilotDev-Farid/WhiserTools.git
cd WhiserTools
chmod +x scripts/install.sh
./scripts/install.sh
```

Make sure `~/.local/bin` is in your `PATH`.

## Usage

```text
whiser -path <file> [ -id | -e | --e ] [--fix]
```

Supported extensions: `.py`, `.js`, `.mjs`, `.cjs`, `.rs`.

## Current limits

Whiser is a syntax scanner, not a full debugger or security auditor. It cannot know whether an algorithm produces the result you intended, and it does not execute the target script. Runtime errors, API failures, dependency problems, and logic bugs may need separate investigation.

The first release focuses on readable syntax diagnostics and safe file formatting. It does not send source code to an AI service or upload your files anywhere.

---

<div align="center">
  <sub>WHISER · VPilotDev-Farid</sub>
</div>
