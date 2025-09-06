from tile import Tile
import random

class AI:
    def __init__(self, game):
        self.game = game

    def best_move(self):
        raise NotImplementedError("This method should be overridden by subclasses.")

class MinimaxAI(AI):
    def __init__(self, game, depth=5):
        super().__init__(game)
        self.depth = depth

    def valid_moves(self, board):
        return [c for c in range(7) if board[0][c] == Tile.EMPTY]

    def simulate_move(self, board, col, color):
        temp = [row[:] for row in board]
        for row in reversed(temp):
            if row[col] == Tile.EMPTY:
                row[col] = color
                break
        return temp

    def evaluate_window(self, window, color):
        opp = Tile.RED if color == Tile.YELLOW else Tile.YELLOW
        score = 0
        if window.count(color) == 4:
            score += 100000  # huge win
        elif window.count(color) == 3 and window.count(Tile.EMPTY) == 1:
            score += 100
        elif window.count(color) == 2 and window.count(Tile.EMPTY) == 2:
            score += 10
        if window.count(opp) == 3 and window.count(Tile.EMPTY) == 1:
            score -= 120
        return score

    def score_position(self, board, color):
        score = 0
        rows, cols = 6, 7
        opp = Tile.RED if color == Tile.YELLOW else Tile.YELLOW

        # Center preference
        center_col = [board[r][3] for r in range(rows)]
        score += center_col.count(color) * 6

        # Horizontal
        for r in range(rows):
            row = board[r]
            for c in range(cols - 3):
                score += self.evaluate_window(row[c:c+4], color)

        # Vertical
        for c in range(cols):
            col = [board[r][c] for r in range(rows)]
            for r in range(rows - 3):
                score += self.evaluate_window(col[r:r+4], color)

        # Diagonal down-right
        for r in range(rows - 3):
            for c in range(cols - 3):
                diag = [board[r+i][c+i] for i in range(4)]
                score += self.evaluate_window(diag, color)

        # Diagonal up-right
        for r in range(3, rows):
            for c in range(cols - 3):
                diag = [board[r-i][c+i] for i in range(4)]
                score += self.evaluate_window(diag, color)

        return score

    def check_win_board(self, board):
        rows, cols = 6, 7
        def four(cells):
            return cells[0] != Tile.EMPTY and all(x == cells[0] for x in cells)

        # Horizontal
        for r in range(rows):
            for c in range(cols - 3):
                if four([board[r][c+i] for i in range(4)]):
                    return board[r][c]
        # Vertical
        for r in range(rows - 3):
            for c in range(cols):
                if four([board[r+i][c] for i in range(4)]):
                    return board[r][c]
        # Diag down-right
        for r in range(rows - 3):
            for c in range(cols - 3):
                if four([board[r+i][c+i] for i in range(4)]):
                    return board[r][c]
        # Diag up-right
        for r in range(3, rows):
            for c in range(cols - 3):
                if four([board[r-i][c+i] for i in range(4)]):
                    return board[r][c]
        return None

    def minimax(self, board, depth, alpha, beta, maximizing, color):
        valid_cols = self.valid_moves(board)
        winner = self.check_win_board(board)

        if winner == color:
            return None, 1e9  # huge positive score
        elif winner is not None:
            return None, -1e9  # huge negative score
        elif depth == 0 or not valid_cols:
            return None, self.score_position(board, color)

        # Order moves: center first
        ordered_cols = sorted(valid_cols, key=lambda c: abs(3-c))

        if maximizing:
            max_eval = float("-inf")
            best_col = random.choice(valid_cols)
            for col in ordered_cols:
                new_board = self.simulate_move(board, col, color)
                _, eval = self.minimax(new_board, depth-1, alpha, beta, False, color)
                if eval > max_eval:
                    max_eval = eval
                    best_col = col
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            return best_col, max_eval
        else:
            min_eval = float("inf")
            best_col = random.choice(valid_cols)
            opp = Tile.RED if color == Tile.YELLOW else Tile.YELLOW
            for col in ordered_cols:
                new_board = self.simulate_move(board, col, opp)
                _, eval = self.minimax(new_board, depth-1, alpha, beta, True, color)
                if eval < min_eval:
                    min_eval = eval
                    best_col = col
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            return best_col, min_eval

    def best_move(self):
        valid_cols = self.valid_moves(self.game.board)
        color = self.game.current_turn
        opp = Tile.RED if color == Tile.YELLOW else Tile.YELLOW

        # 1️ If AI can win immediately, do it
        for col in valid_cols:
            new_board = self.simulate_move(self.game.board, col, color)
            if self.check_win_board(new_board) == color:
                return col

        # 2️ If opponent can win next move, block it
        for col in valid_cols:
            new_board = self.simulate_move(self.game.board, col, opp)
            if self.check_win_board(new_board) == opp:
                return col

        # 3️ Otherwise, use minimax
        col, _ = self.minimax(
            self.game.board,
            self.depth,
            float("-inf"),
            float("inf"),
            True,
            color
        )
        return col

class ColinAI(AI):
    def __init__(self, game):
        super().__init__(game)
    
    def best_move(self):
        valid_moves = [c for c in range(7) if self.game.board[0][c] == Tile.EMPTY]
        if not valid_moves:
            return None
        return random.choice(valid_moves)