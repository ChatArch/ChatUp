from __future__ import annotations

import click
from chatstyle import add_tree_option

from chatup import __version__
from chatup.commands.antigravity import antigravity_cli
from chatup.commands.gemini import gemini_cli
from chatup.commands.chrome_for_testing import cli as chrome_for_testing_cli
from chatup.commands.chromedriver import cli as chromedriver_cli
from chatup.commands.cli_tools import (
    aria2_cli,
    ffmpeg_cli,
    git_lfs_cli,
    pwgen_cli,
    ripgrep_cli,
    tmux_cli,
)
from chatup.commands.computer_use import cli as computer_use_cli
from chatup.commands.all import all_cli
from chatup.commands.desktop import cc_switch_cli, chrome_cli, doubao_cli, iterm_cli, snipaste_cli, uuremote_cli, wetype_cli
from chatup.commands.linux import linux_cli
from chatup.commands.macos import macos_cli
from chatup.commands.playwright import cli as playwright_cli
from chatup.commands.remotion import remotion_cli
from chatup.commands.t3code import t3code_cli
from chatup.commands.windows import windows_cli
from chatup.setup.cli import register_setup_commands
from chatup.utils.platforming import is_windows


class ChatUpGroup(click.Group):
    def get_command(self, ctx, cmd_name):
        # Only fold command names. Click's token normalization would merge -i and -I.
        return super().get_command(ctx, cmd_name.lower() if is_windows() else cmd_name)


@click.group(
    name="chatup",
    cls=ChatUpGroup,
    context_settings={"help_option_names": ["-h", "--help"]},
    invoke_without_command=True,
    no_args_is_help=True,
)
@click.version_option(__version__, prog_name="chatup")
@add_tree_option(renderer_options={"root_name": "chatup"})
def main() -> None:
    """ChatUp CLI for ChatArch bootstrap workflows."""


@main.command(name="doctor")
def doctor() -> None:
    """Check that ChatUp is installed and callable."""
    click.echo(f"chatup {__version__} ok")


register_setup_commands(main)
main.add_command(antigravity_cli)
main.add_command(gemini_cli)
main.add_command(t3code_cli)
main.add_command(chrome_for_testing_cli)
main.add_command(computer_use_cli)
main.add_command(chromedriver_cli)
main.add_command(playwright_cli)
main.add_command(chrome_cli)
main.add_command(snipaste_cli)
main.add_command(iterm_cli)
main.add_command(wetype_cli)
main.add_command(doubao_cli)
main.add_command(uuremote_cli)
main.add_command(cc_switch_cli)
main.add_command(all_cli)
main.add_command(ffmpeg_cli)
main.add_command(git_lfs_cli)
main.add_command(tmux_cli)
main.add_command(ripgrep_cli)
main.add_command(aria2_cli)
main.add_command(pwgen_cli)
main.add_command(linux_cli)
main.add_command(macos_cli)
main.add_command(windows_cli)
main.add_command(remotion_cli)


if __name__ == "__main__":
    main()
