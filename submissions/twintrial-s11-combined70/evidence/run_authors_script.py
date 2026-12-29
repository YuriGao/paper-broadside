"""Run the authors' own reproduce_tables.py and report per-table match counts.

Shows (a) the default 1e-8 gradient tolerance makes the script abort on this
machine, and (b) with the tolerance relaxed to 1e-6 the script reports
closed loop / Ctrl-World / combined 70 as paper=53.7 recomputed=54.1.

Usage: python3 run_authors_script.py PATH_TO_TwinTrial_REPO PATH_TO_results
"""
import re
import subprocess
import sys
from pathlib import Path


def main():
    repo, results = Path(sys.argv[1]), Path(sys.argv[2])
    source = repo / "scripts" / "reproduce_tables.py"
    text = source.read_text()
    loosened = text.replace(
        "if np.max(np.abs(grad)) < 1e-08:",
        "if np.max(np.abs(grad)) < 1e-06:",
    )
    assert loosened != text, "tolerance line not found"
    patched = Path("/tmp/reproduce_tables_tol1e-06.py")
    patched.write_text(loosened)

    for label, path in (("default 1e-08", source), ("relaxed 1e-06", patched)):
        print(f"=== authors' script, gradient tolerance {label} ===")
        run = subprocess.run(
            [sys.executable, str(path), str(results), "--output", "/tmp/out.csv"],
            cwd=repo,
            env={"PYTHONPATH": str(repo), "PATH": "/usr/bin:/bin"},
            capture_output=True,
            text=True,
        )
        print(run.stdout.strip() or "(no stdout)")
        if run.returncode != 0:
            tail = run.stderr.strip().splitlines()[-1:]
            print("FAILED:", tail[0] if tail else "unknown")
        print()


if __name__ == "__main__":
    main()