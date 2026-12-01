use std::env;
use std::path::{Path, PathBuf};
use std::process::{Command, ExitCode};

fn find_engine() -> Option<PathBuf> {
    if let Ok(home) = env::var("WHISER_HOME") {
        let candidate = Path::new(&home).join("whiser.py");
        if candidate.is_file() {
            return Some(candidate);
        }
    }
    let exe = env::current_exe().ok()?;
    let parent = exe.parent()?;
    let candidates = [
        parent.join("whiser.py"),
        parent.join("../share/whiser/whiser.py"),
        parent.join("../Whiser/whiser.py"),
    ];
    candidates.into_iter().find(|p| p.is_file())
}

fn main() -> ExitCode {
    let args: Vec<String> = env::args().skip(1).collect();
    if args.iter().any(|a| a == "-h" || a == "--help") {
        println!("WHISER — script error scanner\n\nUsage: whiser -path <file> [ -id | -e | --e ] [--fix]\n\nLanguages: Python, JavaScript, Rust\n-id  Indonesian\n-e   English (default)\n--e  Spanish\n--fix  Apply only safe whitespace fixes");
        return ExitCode::SUCCESS;
    }
    let engine = match find_engine() {
        Some(p) => p,
        None => {
            eprintln!("Whiser engine not found. Set WHISER_HOME to the folder containing whiser.py.");
            return ExitCode::from(2);
        }
    };
    let python = if cfg!(windows) { "python" } else { "python3" };
    match Command::new(python).arg(engine).args(args).status() {
        Ok(status) => ExitCode::from(status.code().unwrap_or(1) as u8),
        Err(_) => {
            eprintln!("Python 3 is required to run the Whiser engine.");
            ExitCode::from(2)
        }
    }
}
