# ChatUp environment setup

1. Inspect `chatup --tree` and `chatup setup --help`. The top-level command accepts
   the same environment options as `chatuv setup`. Existing commands such as
   `chatup uv` and `chatup nodejs` stay at the root.
2. Run `chatup setup --dry-run` with an isolated `CHATARCH_HOME`. Expect a plan
   for Python 3.12 with pip under its `venv` subdirectory. No installer, Python
   probe, shell edit, or directory creation should occur.
3. Try `chatup setup --venv-path ./example --python-version 3.11 --uv-path uv --no-shell-activate --dry-run`.
   Expect the requested executable and Python version, with no activation changes.
   A missing explicit executable must fail even in preview.
4. For an installation test, use a disposable home and a dedicated environment.
   Run setup twice. The second invocation should reuse the environment, maintain
   a single activation block in each existing Bash/Zsh rc file, and leave missing
   files absent. Windows skips shell edits.
5. Verify that `--force` refuses the active interpreter environment and directories
   containing unrelated files. Never test removal against a working environment.
