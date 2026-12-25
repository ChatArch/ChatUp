# Standalone CLI Tools (No Homebrew)

1. Run `chatup ffmpeg --dry-run`, `chatup git-lfs --dry-run`, `chatup tmux --dry-run`, `chatup ripgrep --dry-run`, on POSIX `chatup pwgen --dry-run`, and on Linux/Windows x64 `chatup aria2 --dry-run`; confirm zero network calls, zero file writes, and clear source/target paths.
2. On macOS, confirm `chatup aria2 --dry-run` fails closed with a clear explanation and `chatup all --list` omits `aria2`. On Windows, confirm `chatup pwgen --dry-run` fails closed and `chatup all --list` omits `pwgen`.
3. Install into an isolated `--install-dir`, confirm SHA-256 verification runs before extraction/build, confirm installed binaries pass version or smoke checks (`-version`, `--version`, `-V`, or non-echoing `pwgen -s -1 16 1`), and confirm re-running without `--force` reports `Already installed`.
4. Confirm `chatup git-lfs` does not modify `~/.gitconfig`.
5. Confirm `chatup --tree` and `chatup --tree-brief` list all six commands.
