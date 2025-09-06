from rich.console import Console
import os
from ai import MinimaxAI
from tile import Tile
from game import AIGame

def main():
    os.system("cls" if os.name == "nt" else "clear")
    console = Console()
    console.print("[bold green]Welcome to Connect 4![/]")
    console.print("You are playing against an AI.", style="bold blue")
    console.print("[red bold]Red goes first[/], [yellow bold]Yellow goes second[/]")
    console.print("[bold blue]Choose your color[/] ([red bold]R for Red[/], [yellow bold]Y for Yellow[/]): ", end="")
    color_choice = input().strip().upper()
    game = AIGame(player_color=Tile.RED if color_choice == "R" else Tile.YELLOW, ai=MinimaxAI)
    game.start()


if __name__ == "__main__":
    main()
