from tile import Tile
import os
from rich.table import Table
from rich.console import Console
import keyboard
import time
from ai import AI

class Game:
    def __init__(self):
        self.board = [[Tile.EMPTY for _ in range(7)] for _ in range(6)]
        self.current_turn = Tile.RED

    def switch_turn(self):
        self.current_turn = Tile.YELLOW if self.current_turn == Tile.RED else Tile.RED

    def drop_piece(self, column):
        for row in reversed(self.board):
            if row[column] == Tile.EMPTY:
                row[column] = self.current_turn
                self.switch_turn()
                return True
        return False

    def check_win(self) -> Tile | None:
        rows = len(self.board)
        cols = len(self.board[0])

        def four_in_a_row(cells):
            return cells[0] != Tile.EMPTY and all(cell == cells[0] for cell in cells)

        # Horizontal
        for r in range(rows):
            for c in range(cols - 3):
                if four_in_a_row([self.board[r][c + i] for i in range(4)]):
                    return self.board[r][c]

        # Vertical
        for r in range(rows - 3):
            for c in range(cols):
                if four_in_a_row([self.board[r + i][c] for i in range(4)]):
                    return self.board[r][c]

        # Diagonal (down-right)
        for r in range(rows - 3):
            for c in range(cols - 3):
                if four_in_a_row([self.board[r + i][c + i] for i in range(4)]):
                    return self.board[r][c]

        # Diagonal (up-right)
        for r in range(3, rows):
            for c in range(cols - 3):
                if four_in_a_row([self.board[r - i][c + i] for i in range(4)]):
                    return self.board[r][c]

        return None

    def get_move(self, starting_column: int = 1):
        raise NotImplementedError("This method should be implemented by subclasses.")

    def display_board(self, highlight_column: int | None = None, clear: bool = False):
        if clear:
            os.system("cls" if os.name == "nt" else "clear")
        console = Console()
        table = Table(show_header=True, show_lines=True)

        for i in range(1, 8):
            if highlight_column is not None and i == highlight_column:
                table.add_column(str(i), header_style="black on green")
            else:
                table.add_column(str(i))

        for row in self.board:
            color = lambda tile: "red" if tile == Tile.RED else "yellow" if tile == Tile.YELLOW else "white"
            symbol = lambda tile: "●" if tile != Tile.EMPTY else "O"
            table.add_row(*[f"[{color(tile)}]{symbol(tile)}" for tile in row])

        console.print(table)

    def start(self):
        console=Console()
        color = lambda tile: "red" if tile == Tile.RED else "yellow"
        column = 1
        running = True
        while running:
            column = self.get_move(column)
            self.display_board(clear=True)
            winner = self.check_win()
            if winner:
                self.display_board(clear=True)
                console.print(f"{winner.name} wins!", style=f"bold {color(winner)}")
                running = False
            if len([c for c in range(7) if self.board[0][c] == Tile.EMPTY]) == 0:
                self.display_board(clear=True)
                console.print("It's a draw!", style="bold blue")
                running = False

class TwoPlayerGame(Game):
    def __init__(self):
        super().__init__()
    
    def get_move(self, starting_column : int = 1):
        selecting = True
        selecting_column = starting_column
        while selecting:
            os.system('cls' if os.name == 'nt' else 'clear')
            self.display_board(selecting_column)
            time.sleep(0.15)
            key = keyboard.read_event()
            if key.name == "left":
                selecting_column = selecting_column - 1
                if selecting_column < 1:
                    selecting_column += 7
            elif key.name == "right":
                selecting_column = selecting_column + 1
                if selecting_column > 7:
                    selecting_column -= 7
            elif key.name == "enter" or key.name == "space":
                selecting = False
        self.drop_piece(selecting_column - 1)
        return selecting_column

class AIGame(Game):
    def __init__(self, ai: AI, player_color: Tile = Tile.RED, **kwargs):
        super().__init__()
        self.player_color = player_color
        self.ai: AI = ai(self, **kwargs)

    def get_move(self, starting_column: int = 1):
        if self.current_turn == self.player_color:
            selecting = True
            selecting_column = starting_column
            while selecting:
                os.system("cls" if os.name == "nt" else "clear")
                self.display_board(selecting_column)
                time.sleep(0.15)
                key = keyboard.read_event()
                if key.name == "left":
                    selecting_column -= 1
                    if selecting_column < 1:
                        selecting_column += 7
                elif key.name == "right":
                    selecting_column += 1
                    if selecting_column > 7:
                        selecting_column -= 7
                elif key.name == "enter" or key.name == "space":
                    selecting = False
            self.drop_piece(selecting_column - 1)
            return selecting_column
        else:
            ai_move = self.ai.best_move()
            self.drop_piece(ai_move)
            return starting_column

class TwoAIGame(Game):
    def __init__(self, ai1: AI, ai2: AI, **kwargs):
        super().__init__()
        self.ai1: AI = ai1(self, **kwargs)
        self.ai2: AI = ai2(self, **kwargs)
        self.ai_map = {
            Tile.RED: self.ai1,
            Tile.YELLOW: self.ai2
        }
    
    def get_move(self, starting_column: int = 1):
        current_ai = self.ai_map[self.current_turn]
        ai_move = current_ai.best_move()
        self.drop_piece(ai_move)
        return starting_column

    def start(self):
        console=Console()
        color = lambda tile: "red" if tile == Tile.RED else "yellow"
        running = True
        while running:
            self.get_move()
            self.display_board(clear=True)
            winner = self.check_win()
            if winner:
                self.display_board(clear=True)
                console.print(f"{winner.name} wins!", style=f"bold {color(winner)}")
                running = False
            if len([c for c in range(7) if self.board[0][c] == Tile.EMPTY]) == 0:
                self.display_board(clear=True)
                console.print("It's a draw!", style="bold blue")
                running = False
            time.sleep(0.5)

    