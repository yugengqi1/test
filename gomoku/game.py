# game.py - Core Gomoku board logic and rules

from gomoku.constants import BOARD_SIZE

class GomokuGame:
    def __init__(self):
        self.reset()

    def reset(self):
        """Reset the game state to start a new match."""
        # Board grid initialized with 0 (empty)
        # 1 = Black stone, 2 = White stone
        self.board = [[0] * BOARD_SIZE for _ in range(BOARD_SIZE)]
        self.current_player = 1  # Black goes first
        self.history = []        # Stack of moves made: [{"x": x, "y": y, "player": player}]
        self.redo_stack = []     # Stack of undone moves for redo
        self.winner = None       # None, 1 (Black), 2 (White), or 3 (Draw)
        self.winning_line = []   # List of (x, y) coordinates for the winning line
        
        # Turn-level game statistics
        self.start_time = None   # Can be tracked by GUI

    def get_stone(self, x, y):
        """Get stone at coordinates (x, y). Returns 0 if empty, 1 if Black, 2 if White."""
        if 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE:
            return self.board[y][x]
        return None

    def make_move(self, x, y):
        """
        Attempts to place a stone at (x, y) for the current player.
        Returns (success, info_dict) where success is a boolean.
        """
        if self.winner is not None:
            return False, {"error": "Game is already over"}

        if not (0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE):
            return False, {"error": "Coordinates out of bounds"}

        if self.board[y][x] != 0:
            return False, {"error": "Cell already occupied"}

        # Place the stone
        self.board[y][x] = self.current_player
        move_info = {"x": x, "y": y, "player": self.current_player}
        self.history.append(move_info)
        
        # Clear redo stack since new move occurred
        self.redo_stack.clear()

        # Check win condition
        win_coords = self.check_win(x, y)
        if win_coords:
            self.winner = self.current_player
            self.winning_line = win_coords
        elif self.is_board_full():
            self.winner = 3  # Draw
            self.winning_line = []
        else:
            # Switch turn
            self.current_player = 3 - self.current_player  # 1 -> 2 or 2 -> 1

        return True, move_info

    def undo(self):
        """
        Undoes the last move.
        Returns the undone move info dict, or None if no moves to undo.
        """
        if not self.history:
            return None

        # Pop last move and clear it from the board
        last_move = self.history.pop()
        x, y = last_move["x"], last_move["y"]
        self.board[y][x] = 0
        
        # Push to redo stack
        self.redo_stack.append(last_move)

        # Reset victory status
        self.winner = None
        self.winning_line = []

        # Revert player turn
        self.current_player = last_move["player"]
        
        return last_move

    def redo(self):
        """
        Redoes the last undone move.
        Returns the redone move info dict, or None if no moves to redo.
        """
        if not self.redo_stack:
            return None

        # Pop from redo and place on board
        next_move = self.redo_stack.pop()
        x, y = next_move["x"], next_move["y"]
        player = next_move["player"]

        self.board[y][x] = player
        self.history.append(next_move)

        # Check win condition
        win_coords = self.check_win(x, y)
        if win_coords:
            self.winner = player
            self.winning_line = win_coords
        elif self.is_board_full():
            self.winner = 3  # Draw
            self.winning_line = []
        else:
            # Switch player turn
            self.current_player = 3 - player

        return next_move

    def check_win(self, x, y):
        """
        Checks if the move at (x, y) triggered a win (5 or more in a row).
        Returns a list of 5 winning coordinates if won, else empty list [].
        """
        player = self.board[y][x]
        if player == 0:
            return []

        # 4 Directions: Horizontal, Vertical, Diagonal (down-right), Anti-Diagonal (up-right)
        directions = [
            (1, 0),   # Horizontal
            (0, 1),   # Vertical
            (1, 1),   # Diagonal (Down-Right)
            (1, -1)   # Anti-Diagonal (Up-Right)
        ]

        for dx, dy in directions:
            line_coords = [(x, y)]
            
            # Search positive direction
            px, py = x + dx, y + dy
            while 0 <= px < BOARD_SIZE and 0 <= py < BOARD_SIZE and self.board[py][px] == player:
                line_coords.append((px, py))
                px += dx
                py += dy

            # Search negative direction
            nx, ny = x - dx, y - dy
            while 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE and self.board[ny][nx] == player:
                line_coords.insert(0, (nx, ny))
                nx -= dx
                ny -= dy

            # If we have 5 or more in a row, it's a win!
            if len(line_coords) >= 5:
                # Returns the segment of 5 stones centered near the last placed stone
                # We extract the 5 stones that include (x, y)
                idx = line_coords.index((x, y))
                start = max(0, idx - 4)
                end = min(len(line_coords) - 5, idx)
                # Just slice any 5 consecutive containing (x, y)
                start_slice = min(max(0, idx - 2), len(line_coords) - 5)
                return line_coords[start_slice : start_slice + 5]

        return []

    def is_board_full(self):
        """Checks if the board is completely filled (Draw)."""
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if self.board[r][c] == 0:
                    return False
        return True

    @staticmethod
    def get_coordinate_label(x, y):
        """Converts grid index (x, y) to chessboard notation like H8."""
        cols = "ABCDEFGHJKLMNOP"  # Skipping 'I' is traditional in Go/Gomoku, let's skip it to look professional!
        # Skipping 'I' avoids confusion with '1' or 'l'. If skipped: A,B,C,D,E,F,G,H,J,K,L,M,N,O,P
        # Let's check length: 15 columns. Perfect!
        col_char = cols[x]
        row_num = BOARD_SIZE - y
        return f"{col_char}{row_num}"
