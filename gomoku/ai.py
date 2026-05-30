# ai.py - Optimized Gomoku AI engine using Minimax with Alpha-Beta pruning and Heuristics

import random
from gomoku.constants import BOARD_SIZE, DIFFICULTY_EASY, DIFFICULTY_MEDIUM, DIFFICULTY_HARD

class GomokuAI:
    def __init__(self, ai_player=2):
        """
        ai_player: 1 for Black, 2 for White. Defaults to 2 (White, since player goes first).
        """
        self.ai_player = ai_player
        self.player = 3 - ai_player

    def get_best_move(self, game, difficulty):
        """
        Calculates the best next move (x, y) based on the difficulty setting.
        """
        board = game.board
        
        # If board is empty, play in the center (H8 / (7,7))
        if len(game.history) == 0:
            center = BOARD_SIZE // 2
            return center, center

        # Get all candidate moves
        candidates = self.get_candidates(board)
        if not candidates:
            return None

        if difficulty == DIFFICULTY_EASY:
            # Easy mode: Evaluate points statically, add random noise, and choose the highest
            scored_moves = []
            for x, y in candidates:
                # 1-ply evaluation (how good is this point for both offensive and defensive)
                score = self.evaluate_point(board, x, y)
                scored_moves.append((score + random.uniform(-10, 10), (x, y)))
            scored_moves.sort(reverse=True, key=lambda item: item[0])
            return scored_moves[0][1]

        elif difficulty == DIFFICULTY_MEDIUM:
            # Medium mode: Depth 2 Minimax search (looks 2 moves ahead)
            val, best_move = self.minimax(board, depth=2, alpha=-float('inf'), beta=float('inf'), maximizing=True)
            if best_move:
                return best_move
            return random.choice(candidates)

        else: # DIFFICULTY_HARD
            # Hard mode: Depth 3 Minimax search with move ordering
            val, best_move = self.minimax(board, depth=3, alpha=-float('inf'), beta=float('inf'), maximizing=True)
            if best_move:
                return best_move
            return random.choice(candidates)

    def get_candidates(self, board):
        """
        Retrieves empty cells that are adjacent to existing stones (distance <= 2).
        This dramatically reduces branching factor from 225 to ~20.
        """
        candidates = set()
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE):
                if board[r][c] != 0:
                    # Scan neighbors within distance 2
                    for dr in range(-2, 3):
                        for dc in range(-2, 3):
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < BOARD_SIZE and 0 <= nc < BOARD_SIZE:
                                if board[nr][nc] == 0:
                                    candidates.add((nc, nr))
        return list(candidates)

    def evaluate_point(self, board, x, y):
        """
        Heuristic evaluation of a single empty point (x, y) on the board.
        Calculates how valuable this point is for both offensive (AI) and defensive (Player) play.
        """
        score = 0
        
        # Directions to scan: (dx, dy)
        directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
        
        for dx, dy in directions:
            # Score for AI (offensive)
            score += self.score_direction(board, x, y, dx, dy, self.ai_player) * 1.0
            # Score for Player (defensive - block player moves)
            score += self.score_direction(board, x, y, dx, dy, self.player) * 1.1  # Slight defensive bias
            
        # Give extra small bonus to center-ward points to guide early play
        center = BOARD_SIZE / 2.0
        dist_to_center = ((x - center) ** 2 + (y - center) ** 2) ** 0.5
        score += (BOARD_SIZE - dist_to_center) * 0.1
        
        return score

    def score_direction(self, board, x, y, dx, dy, player):
        """
        Scores a specific line direction around (x, y) assuming 'player' places a stone there.
        """
        opponent = 3 - player
        
        # Gather line of length 9 centered at (x, y)
        line = []
        for i in range(-4, 5):
            if i == 0:
                line.append(player) # Imagine player places stone here
            else:
                nx, ny = x + i * dx, y + i * dy
                if 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE:
                    line.append(board[ny][nx])
                else:
                    line.append(opponent) # Count wall as opponent stone (blocks expansion)
                    
        # Check patterns in this line
        line_str = "".join(str(v) for v in line)
        
        # Target representation: '1' is self, '0' is empty, '2' is opponent/wall
        # Replace player value with '1' and opponent/wall with '2' for string matching
        mapped = []
        for v in line:
            if v == player:
                mapped.append("1")
            elif v == 0:
                mapped.append("0")
            else:
                mapped.append("2")
        mapped_str = "".join(mapped)
        
        # Score based on pattern matching (centered at index 4)
        # Note: Index 4 MUST be '1' because we just placed a stone there.
        score = 0
        
        # 1. Five in a row: '11111'
        if "11111" in mapped_str:
            return 100000

        # 2. Live Four: '011110'
        if "011110" in mapped_str:
            return 8000
            
        # 3. Blocked Four / Jump Four:
        # e.g., '211110', '011112', '10111', '11011'
        if ("211110" in mapped_str or "011112" in mapped_str or 
            "10111" in mapped_str or "11011" in mapped_str or "11101" in mapped_str):
            score += 1500

        # 4. Live Three: '01110' (with an empty space on either side, e.g., '011100' or '001110' or '010110' or '011010')
        if "01110" in mapped_str or "010110" in mapped_str or "011010" in mapped_str:
            score += 1000
            
        # 5. Blocked Three: e.g. '21110', '01112', '211010', '010112'
        if ("21110" in mapped_str or "01112" in mapped_str or 
            "210110" in mapped_str or "011012" in mapped_str or "21101" in mapped_str or "10112" in mapped_str):
            score += 150

        # 6. Live Two: '0110' or '01010'
        if "0110" in mapped_str or "01010" in mapped_str:
            score += 100

        # 7. Blocked Two: '2110', '0112', '21010'
        if "2110" in mapped_str or "0112" in mapped_str:
            score += 10

        return score

    def evaluate_board(self, board):
        """
        Static board evaluator. Returns a numerical score.
        Positive is good for AI, negative is good for player.
        Scans horizontal, vertical, and both diagonal directions.
        """
        ai_total = 0
        player_total = 0
        
        # Fast evaluation helper
        def get_score_from_counts(self_count, opp_count):
            if self_count > 0 and opp_count > 0:
                return 0
            if self_count == 5: return 100000
            if self_count == 4: return 10000
            if self_count == 3: return 1000
            if self_count == 2: return 100
            if self_count == 1: return 10
            return 0

        # Run direct scans of all windows to compute static score
        for r in range(BOARD_SIZE):
            for c in range(BOARD_SIZE - 4):
                w = board[r][c:c+5]
                ai_total += get_score_from_counts(w.count(self.ai_player), w.count(self.player))
                player_total += get_score_from_counts(w.count(self.player), w.count(self.ai_player))
                
        for c in range(BOARD_SIZE):
            for r in range(BOARD_SIZE - 4):
                w = [board[r+i][c] for i in range(5)]
                ai_total += get_score_from_counts(w.count(self.ai_player), w.count(self.player))
                player_total += get_score_from_counts(w.count(self.player), w.count(self.ai_player))
                
        for r in range(BOARD_SIZE - 4):
            for c in range(BOARD_SIZE - 4):
                w = [board[r+i][c+i] for i in range(5)]
                ai_total += get_score_from_counts(w.count(self.ai_player), w.count(self.player))
                player_total += get_score_from_counts(w.count(self.player), w.count(self.ai_player))
                
        for r in range(4, BOARD_SIZE):
            for c in range(BOARD_SIZE - 4):
                w = [board[r-i][c+i] for i in range(5)]
                ai_total += get_score_from_counts(w.count(self.ai_player), w.count(self.player))
                player_total += get_score_from_counts(w.count(self.player), w.count(self.ai_player))

        # White is usually ai_player, Black is player.
        # Defensive bias: Opponent scores are slightly more dangerous.
        return ai_total - int(player_total * 1.2)

    def minimax(self, board, depth, alpha, beta, maximizing):
        """
        Recursive Minimax search algorithm with Alpha-Beta pruning.
        Returns (evaluation_score, best_move)
        """
        # Base case: depth limit reached or terminal node
        # We check terminal node using a simple heuristic check (e.g. any player won)
        # However, to be fast, we evaluate candidate moves
        candidates = self.get_candidates(board)
        
        # Check if someone already won by checking patterns
        # For performance, we can estimate winning by looking if any candidate gives huge score.
        # Or we can statically evaluate
        if depth == 0 or not candidates:
            return self.evaluate_board(board), None

        # Check immediate wins to prune early
        # If AI can win in this turn, take it immediately!
        # If player can win in this turn, we MUST block it!
        if maximizing:
            for x, y in candidates:
                board[y][x] = self.ai_player
                # Quick winning check
                if self.quick_check_five(board, x, y, self.ai_player):
                    board[y][x] = 0
                    return 999999 + depth, (x, y) # AI Wins!
                board[y][x] = 0
        else:
            for x, y in candidates:
                board[y][x] = self.player
                if self.quick_check_five(board, x, y, self.player):
                    board[y][x] = 0
                    return -999999 - depth, (x, y) # Player Wins!
                board[y][x] = 0

        # Move ordering: Sort candidate moves by their 1-ply evaluation score to maximize Alpha-Beta cutoffs!
        scored_candidates = []
        for x, y in candidates:
            score = self.evaluate_point(board, x, y)
            scored_candidates.append((score, (x, y)))
            
        # Sort in descending order (highest score evaluated first)
        scored_candidates.sort(reverse=True, key=lambda item: item[0])
        candidates = [move for _, move in scored_candidates]

        # Limit branching factor at deeper levels to maintain instant response
        if depth >= 3:
            candidates = candidates[:12] # Only search top 12 moves
        elif depth >= 2:
            candidates = candidates[:20] # Only search top 20 moves

        best_move = None

        if maximizing:
            max_eval = -float('inf')
            for x, y in candidates:
                board[y][x] = self.ai_player
                val, _ = self.minimax(board, depth - 1, alpha, beta, False)
                board[y][x] = 0
                
                if val > max_eval:
                    max_eval = val
                    best_move = (x, y)
                alpha = max(alpha, val)
                if beta <= alpha:
                    break  # Beta cutoff
            return max_eval, best_move
        else:
            min_eval = float('inf')
            for x, y in candidates:
                board[y][x] = self.player
                val, _ = self.minimax(board, depth - 1, alpha, beta, True)
                board[y][x] = 0
                
                if val < min_eval:
                    min_eval = val
                    best_move = (x, y)
                beta = min(beta, val)
                if beta <= alpha:
                    break  # Alpha cutoff
            return min_eval, best_move

    def quick_check_five(self, board, x, y, player):
        """A highly optimized 5-in-a-row checker used to speed up search depth pruning."""
        directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
        for dx, dy in directions:
            count = 1
            # Positive
            px, py = x + dx, y + dy
            while 0 <= px < BOARD_SIZE and 0 <= py < BOARD_SIZE and board[py][px] == player:
                count += 1
                px += dx
                py += dy
            # Negative
            nx, ny = x - dx, y - dy
            while 0 <= nx < BOARD_SIZE and 0 <= ny < BOARD_SIZE and board[ny][nx] == player:
                count += 1
                nx -= dx
                ny -= dy
            if count >= 5:
                return True
        return False
