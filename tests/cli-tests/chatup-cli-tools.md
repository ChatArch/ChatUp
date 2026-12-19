# Standalone CLI Tools (No Homebrew)

1. Run `chatup ffmpeg --dry-run`, `chatup git-lfs --dry-run`, `chatup tmux --dry-run`, `chatup ripgrep --dry-run`, and on Linux/Windows x64 `chatup aria2 --dry-run`; confirm zero network calls, zero file writes, and clear source/target paths.
2. On macOS, confirm `chatup aria2 --dry-run` fails closed with a clear explanation and `chatup all --list` omits `aria2`.
3. Install into an isolated `--install-dir`, confirm SHA-256 verification runs before extraction, confirm installed binaries pass version checks (`-version`, `--version`, `-V`), and confirm re-running without `--force` reports `Already installed`.
4. Confirm `chatup git-lfs` does not modify `~/.gitconfig`.
5. Confirm `chatup --tree` and `chatup --tree-brief` list all five commands.
