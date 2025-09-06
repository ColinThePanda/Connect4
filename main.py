from rich.console import Console
import os
from ai import MinimaxAI, ColinAI, AI
from tile import Tile
from game import AIGame, TwoPlayerGame, TwoAIGame
import keyboard
import time
from typing import Callable

class GameOption:
    def __init__(self, name : str, number : int, start_function : Callable):
        self.name : str = name
        self.number : int = number
        self.start_function : Callable = start_function

def start_vs_ai(ai : AI, **kwargs):
    os.system("cls" if os.name == "nt" else "clear")
    console = Console()
    console.print("You are playing against an AI.", style="bold blue")
    console.print("[red bold]Red goes first[/], [yellow bold]Yellow goes second[/]")
    console.print("[bold blue]Choose your color[/] ([red bold]R for Red[/], [yellow bold]Y for Yellow[/]): ", end="")
    color_choice = input().strip().upper()
    game = AIGame(player_color=Tile.YELLOW if color_choice == "Y" else Tile.RED, ai=ai, **kwargs)
    game.start()

def start_menu():
    options : list[GameOption] = [
        GameOption("2-Player Game", 1, lambda : TwoPlayerGame().start()),
        GameOption("Play Against AI", 2, lambda : start_vs_ai(MinimaxAI)),
        GameOption("Watch 2 AI's Play", 3, lambda: TwoAIGame(MinimaxAI, MinimaxAI, depth=4).start()),
        GameOption("Colin AI", 4, lambda : start_vs_ai(ColinAI)),
        GameOption("Exit", 5, lambda : exit(0)),
    ]

    console = Console()
    option = 1
    selected = False
    while not selected:
        os.system("cls" if os.name == "nt" else "clear")

        console.print("[bold green]Welcome to Connect 4![/]")
        console.print("Select game mode:", style="bold blue")
        for opt in options:
            console.print(f"[{'bold yellow' if opt.number == option else 'white'}]{opt.number}. {opt.name}[/]")

        time.sleep(0.25)
 
        key = keyboard.read_event()

        if key.name == "up":
            option -= 1
            if option < 1:
                option = len(options)
            while keyboard.is_pressed("up"):
                pass
        elif key.name == "down":
            option += 1
            if option > len(options):
                option = 1
            while keyboard.is_pressed("down"):
                pass
        elif key.name == "enter" or key.name == "space":
            selected = True
    
    for opt in options:
        if opt.number == option:
            opt.start_function()
            break

def main():
    start_menu()

if __name__ == "__main__":
    main()
