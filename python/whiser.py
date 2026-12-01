import argparse
import ast
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

TEXT = {
    "en": {
        "title": "WHISER SCRIPT SCAN",
        "missing": "The file does not exist or cannot be read.",
        "unsupported": "Whiser does not recognize this file type yet.",
        "clean": "No syntax errors were detected by the available checker.",
        "issue": "Issue",
        "line": "Line",
        "column": "Column",
        "hint": "What it means",
        "fixable": "Safe formatting changes were applied.",
        "nothing": "No safe automatic changes were needed.",
        "fixed": "Safe formatting changes are available. Run again with --fix to apply them.",
        "node": "Node.js is unavailable, so JavaScript syntax could not be checked.",
        "rustc": "rustc is unavailable, so Rust syntax could not be checked.",
        "python": "Python could not parse this file.",
        "js": "JavaScript could not parse this file.",
        "rs": "Rust compiler reported a problem.",
        "unknown": "The checker reported a problem. Review the nearby code and the original message.",
        "exit": "Scan completed with findings.",
    },
    "id": {
        "title": "PEMINDAIAN SCRIPT WHISER",
        "missing": "File tidak ditemukan atau tidak dapat dibaca.",
        "unsupported": "Whiser belum mengenali jenis file ini.",
        "clean": "Tidak ditemukan error sintaks oleh pemeriksa yang tersedia.",
        "issue": "Masalah",
        "line": "Baris",
        "column": "Kolom",
        "hint": "Artinya",
        "fixable": "Perubahan format yang aman telah diterapkan.",
        "nothing": "Tidak ada perubahan otomatis yang aman untuk diterapkan.",
        "fixed": "Perubahan format aman tersedia. Jalankan ulang dengan --fix untuk menerapkannya.",
        "node": "Node.js tidak tersedia, jadi sintaks JavaScript belum dapat diperiksa.",
        "rustc": "rustc tidak tersedia, jadi sintaks Rust belum dapat diperiksa.",
        "python": "Python tidak dapat membaca struktur sintaks file ini.",
        "js": "JavaScript tidak dapat membaca struktur sintaks file ini.",
        "rs": "Compiler Rust menemukan masalah.",
        "unknown": "Pemeriksa menemukan masalah. Periksa kode di sekitar lokasi dan pesan aslinya.",
        "exit": "Pemindaian selesai dengan temuan.",
    },
    "es": {
        "title": "ANÁLISIS DE CÓDIGO WHISER",
        "missing": "El archivo no existe o no se puede leer.",
        "unsupported": "Whiser todavía no reconoce este tipo de archivo.",
        "clean": "El verificador disponible no detectó errores de sintaxis.",
        "issue": "Problema",
        "line": "Línea",
        "column": "Columna",
        "hint": "Significado",
        "fixable": "Se aplicaron cambios de formato seguros.",
        "nothing": "No se necesitan cambios automáticos seguros.",
        "fixed": "Hay cambios de formato seguros. Ejecuta otra vez con --fix para aplicarlos.",
        "node": "Node.js no está disponible; no se pudo comprobar JavaScript.",
        "rustc": "rustc no está disponible; no se pudo comprobar Rust.",
        "python": "Python no pudo analizar la sintaxis de este archivo.",
        "js": "JavaScript no pudo analizar la sintaxis de este archivo.",
        "rs": "El compilador de Rust encontró un problema.",
        "unknown": "El verificador encontró un problema. Revisa el código cercano y el mensaje original.",
        "exit": "El análisis terminó con observaciones.",
    },
}

def safe_format(data):
    lines = data.splitlines()
    cleaned = [line.rstrip(" \t") for line in lines]
    result = "\n".join(cleaned)
    if data.endswith(("\n", "\r")):
        result += "\n"
    elif result:
        result += "\n"
    return result

def explain_python(exc, t):
    message = str(exc)
    if "was never closed" in message or "never closed" in message:
        return "A bracket, parenthesis, or quote was opened but not closed."
    if "expected ':'" in message:
        return "This statement needs a colon at the end, often after if, for, while, def, or class."
    if "unexpected indent" in message:
        return "This line is indented where Python does not expect indentation."
    if "unindent does not match" in message:
        return "The indentation level does not match the surrounding block."
    if "invalid syntax" in message:
        return "Python found a token or expression that does not fit the language grammar."
    if "unterminated string" in message:
        return "A text string starts but does not have its closing quote."
    return t["python"] + " " + message

def run_checker(command):
    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=30)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None

def main():
    parser = argparse.ArgumentParser(prog="whiser", description="Explain script syntax errors in plain language.")
    parser.add_argument("-path", required=True, help="Path to a .py, .js, .mjs, .cjs, or .rs file")
    parser.add_argument("-id", action="store_true", help="Indonesian output")
    parser.add_argument("-e", action="store_true", help="English output")
    parser.add_argument("--e", dest="spanish", action="store_true", help="Spanish output")
    parser.add_argument("--fix", action="store_true", help="Apply safe whitespace-only formatting")
    args = parser.parse_args()
    lang = "id" if args.id else "es" if args.spanish else "en"
    t = TEXT[lang]
    path = Path(args.path).expanduser()
    print("=" * 54)
    print(t["title"])
    print("=" * 54)
    if not path.is_file():
        print(t["missing"])
        return 2
    suffix = path.suffix.lower()
    if suffix not in {".py", ".js", ".mjs", ".cjs", ".rs"}:
        print(t["unsupported"])
        return 2
    try:
        original = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"{t['missing']} {exc}")
        return 2

    findings = []
    if suffix == ".py":
        try:
            ast.parse(original, filename=str(path))
        except SyntaxError as exc:
            findings.append((exc.lineno or 1, exc.offset or 1, t["python"], explain_python(exc, t), exc.msg))
    elif suffix in {".js", ".mjs", ".cjs"}:
        node = shutil.which("node")
        if not node:
            print(t["node"])
        else:
            checker = Path(__file__).resolve().parent / "check.js"
            if not checker.is_file():
                checker = Path(__file__).resolve().parents[1] / "js" / "check.js"
            result = run_checker([node, str(checker), str(path)])
            if result is None:
                print(t["node"])
            elif result.returncode:
                output = (result.stderr or result.stdout).strip()
                match = re.search(r":(\d+)\s*$", output, re.M)
                line = int(match.group(1)) if match else 1
                findings.append((line, 1, t["js"], "The JavaScript parser rejected this statement. Check the reported line and the token immediately before it.", output.splitlines()[-1] if output else t["js"]))
    elif suffix == ".rs":
        rustc = shutil.which("rustc")
        if not rustc:
            print(t["rustc"])
        else:
            result = run_checker([rustc, "--edition=2021", "--crate-type=lib", "--emit=metadata", str(path), "-o", os.devnull])
            if result is None:
                print(t["rustc"])
            elif result.returncode:
                output = (result.stderr or result.stdout).strip()
                match = re.search(r":(\d+):(\d+)", output)
                line, col = (int(match.group(1)), int(match.group(2))) if match else (1, 1)
                first = next((x.strip() for x in output.splitlines() if "error" in x.lower()), t["rs"])
                findings.append((line, col, t["rs"], "The Rust compiler rejected part of this source. The compiler message below contains the exact reason.", first))

    if findings:
        for index, (line, col, label, explanation, raw) in enumerate(findings, 1):
            print(f"\n{t['issue']} {index}")
            print(f"{t['line']}: {line} | {t['column']}: {col}")
            print(f"{t['hint']}: {explanation}")
            print(f"Compiler: {raw}")
    else:
        print("\n" + t["clean"])

    formatted = safe_format(original)
    if formatted != original:
        if args.fix:
            try:
                path.write_text(formatted, encoding="utf-8", newline="")
                print("\n" + t["fixable"])
            except OSError as exc:
                print(f"Could not write changes: {exc}")
                return 2
        else:
            print("\n" + t["fixed"])
    elif args.fix:
        print("\n" + t["nothing"])

    print("\n" + t["exit"] if findings else "")
    return 1 if findings else 0

if __name__ == "__main__":
    raise SystemExit(main())
