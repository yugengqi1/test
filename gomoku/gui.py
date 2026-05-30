# gui.py - Elegant custom-drawn Tkinter GUI for Gomoku

import time
import tkinter as tk
from tkinter import messagebox, ttk
from gomoku.constants import (
    BOARD_SIZE, MODE_PVP, MODE_PVE, THEMES, THEME_DARK, THEME_WOOD,
    DIFFICULTY_EASY, DIFFICULTY_MEDIUM, DIFFICULTY_HARD
)
from gomoku.game import GomokuGame
from gomoku.ai import GomokuAI

class GomokuGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Gomoku - Premium Goban")
        self.root.minsize(1024, 720)
        
        # Initialize Game and AI engines
        self.game = GomokuGame()
        self.ai = GomokuAI()
        
        # GUI state
        self.current_theme_name = THEME_DARK
        self.game_mode = MODE_PVE
        self.difficulty = DIFFICULTY_MEDIUM
        self.stats = {"PvP": {"Black": 0, "White": 0, "Draw": 0}, "PvE": {"Player": 0, "AI": 0, "Draw": 0}}
        
        # Hover coordinate tracking
        self.hover_x = -1
        self.hover_y = -1
        
        # Timers
        self.turn_start_time = None
        self.game_start_time = None
        self.total_match_seconds = 0
        self.timer_active = False
        
        # Load theme colors
        self.colors = THEMES[self.current_theme_name]
        
        # Apply premium global window styles
        self.root.configure(bg=self.colors["bg_main"])
        
        # Setup modern grid layout
        self.setup_ui()
        
        # Start game timers
        self.restart_game()
        self.update_clock()

    def setup_ui(self):
        """Builds a premium resizable grid split into Board and Sidebar."""
        self.root.columnconfigure(0, weight=3) # Board area
        self.root.columnconfigure(1, weight=1) # Controls area
        self.root.rowconfigure(0, weight=1)
        
        # Left Panel: Board Container
        self.board_container = tk.Frame(self.root, bg=self.colors["bg_main"], padx=20, pady=20)
        self.board_container.grid(row=0, column=0, sticky="nsew")
        self.board_container.rowconfigure(0, weight=1)
        self.board_container.columnconfigure(0, weight=1)
        
        # Board Canvas
        self.canvas_size = 640
        self.canvas = tk.Canvas(
            self.board_container,
            width=self.canvas_size,
            height=self.canvas_size,
            bg=self.colors["bg_board"],
            highlightthickness=0,
            cursor="crosshair"
        )
        self.canvas.grid(row=0, column=0)
        
        # Canvas Event bindings for smooth controls
        self.canvas.bind("<Motion>", self.on_canvas_hover)
        self.canvas.bind("<Leave>", self.on_canvas_leave)
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        
        # Right Panel: Sidebar Control Panel
        self.sidebar = tk.Frame(self.root, bg=self.colors["bg_panel"], padx=20, pady=20, width=320)
        self.sidebar.grid(row=0, column=1, sticky="nsew")
        self.sidebar.grid_propagate(False)
        
        self.setup_sidebar_widgets()

    def setup_sidebar_widgets(self):
        """Generates modern cards, widgets, and buttons in the sidebar."""
        # Clear sidebar if switching themes
        for widget in self.sidebar.winfo_children():
            widget.destroy()
            
        self.sidebar.columnconfigure(0, weight=1)
        
        # Header / Title Block
        header_frame = tk.Frame(self.sidebar, bg=self.colors["bg_panel"])
        header_frame.pack(fill="x", pady=(0, 15))
        
        lbl_title = tk.Label(
            header_frame,
            text="五 子 棋",
            font=("Microsoft YaHei", 24, "bold"),
            fg=self.colors["accent"],
            bg=self.colors["bg_panel"]
        )
        lbl_title.pack(anchor="w")
        
        lbl_subtitle = tk.Label(
            header_frame,
            text="PREMIUM GOMOKU",
            font=("Helvetica", 10, "bold"),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg_panel"]
        )
        lbl_subtitle.pack(anchor="w")
        
        # Divider Line
        self.draw_divider()
        
        # Game Settings Card (Mode, Difficulty, Theme)
        settings_card = tk.LabelFrame(
            self.sidebar,
            text=" 游戏设置 ",
            font=("Microsoft YaHei", 10, "bold"),
            fg=self.colors["accent"],
            bg=self.colors["bg_panel"],
            padx=10,
            pady=10,
            bd=1,
            relief="flat",
            highlightbackground=self.colors["grid_line"],
            highlightthickness=1
        )
        settings_card.pack(fill="x", pady=10)
        
        # Game Mode Selector
        tk.Label(settings_card, text="游戏模式", font=("Microsoft YaHei", 9), fg=self.colors["text_secondary"], bg=self.colors["bg_panel"]).grid(row=0, column=0, sticky="w", pady=4)
        self.mode_var = tk.StringVar(value=self.game_mode)
        mode_cb = ttk.Combobox(settings_card, textvariable=self.mode_var, values=[MODE_PVE, MODE_PVP], state="readonly", width=12)
        mode_cb.grid(row=0, column=1, sticky="e", pady=4)
        mode_cb.bind("<<ComboboxSelected>>", self.on_mode_change)
        
        # AI Difficulty Selector
        tk.Label(settings_card, text="AI 难度", font=("Microsoft YaHei", 9), fg=self.colors["text_secondary"], bg=self.colors["bg_panel"]).grid(row=1, column=0, sticky="w", pady=4)
        self.diff_var = tk.StringVar(value=self.difficulty)
        self.diff_cb = ttk.Combobox(settings_card, textvariable=self.diff_var, values=[DIFFICULTY_EASY, DIFFICULTY_MEDIUM, DIFFICULTY_HARD], state="readonly", width=12)
        self.diff_cb.grid(row=1, column=1, sticky="e", pady=4)
        self.diff_cb.bind("<<ComboboxSelected>>", self.on_difficulty_change)
        
        # Theme Selector
        tk.Label(settings_card, text="棋盘主题", font=("Microsoft YaHei", 9), fg=self.colors["text_secondary"], bg=self.colors["bg_panel"]).grid(row=2, column=0, sticky="w", pady=4)
        self.theme_var = tk.StringVar(value=self.current_theme_name)
        theme_cb = ttk.Combobox(settings_card, textvariable=self.theme_var, values=[THEME_DARK, THEME_WOOD], state="readonly", width=12)
        theme_cb.grid(row=2, column=1, sticky="e", pady=4)
        theme_cb.bind("<<ComboboxSelected>>", self.on_theme_change)
        
        # Game Info Panel (Turn, Timer, Scoreboard)
        info_card = tk.LabelFrame(
            self.sidebar,
            text=" 局势面板 ",
            font=("Microsoft YaHei", 10, "bold"),
            fg=self.colors["accent"],
            bg=self.colors["bg_panel"],
            padx=10,
            pady=10,
            bd=1,
            relief="flat",
            highlightbackground=self.colors["grid_line"],
            highlightthickness=1
        )
        info_card.pack(fill="x", pady=10)
        
        # Turn Indicator
        self.lbl_turn = tk.Label(
            info_card,
            text="当前回合: 执黑 (玩家)",
            font=("Microsoft YaHei", 12, "bold"),
            fg=self.colors["text_primary"],
            bg=self.colors["bg_panel"]
        )
        self.lbl_turn.pack(fill="x", pady=5)
        
        # Timers Display
        self.lbl_timers = tk.Label(
            info_card,
            text="局时: 00:00  |  步时: 0.0s",
            font=("Consolas", 11),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg_panel"]
        )
        self.lbl_timers.pack(fill="x", pady=5)
        
        # Scoreboard Display
        self.lbl_score = tk.Label(
            info_card,
            text="对局比分 | 玩家 0 : 0 AI",
            font=("Microsoft YaHei", 9, "bold"),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg_panel"]
        )
        self.lbl_score.pack(fill="x", pady=5)
        self.update_scoreboard_label()
        
        # Action Buttons Section
        btn_frame = tk.Frame(self.sidebar, bg=self.colors["bg_panel"])
        btn_frame.pack(fill="x", pady=10)
        
        # Styled helper for buttons
        def create_btn(text, cmd, color=None):
            bg_color = color if color else self.colors["btn_normal"]
            btn = tk.Button(
                btn_frame,
                text=text,
                command=cmd,
                font=("Microsoft YaHei", 10, "bold"),
                bg=bg_color,
                fg=self.colors["text_primary"],
                activebackground=self.colors["btn_hover"],
                activeforeground=self.colors["text_primary"],
                bd=0,
                cursor="hand2",
                pady=8
            )
            btn.pack(fill="x", pady=4)
            # Add micro hover-glow animation
            btn.bind("<Enter>", lambda e: btn.configure(bg=self.colors["btn_hover"]))
            btn.bind("<Leave>", lambda e: btn.configure(bg=bg_color))
            return btn
            
        create_btn("新对局", self.restart_game, self.colors["accent"])
        self.btn_undo = create_btn("悔 棋", self.undo_move)
        self.btn_redo = create_btn("撤 销", self.redo_move)
        create_btn("AI 提示", self.show_hint)
        create_btn("重置战绩", self.reset_stats)
        
        # Move history scroll pane
        history_title = tk.Label(
            self.sidebar,
            text="对局记谱",
            font=("Microsoft YaHei", 10, "bold"),
            fg=self.colors["text_secondary"],
            bg=self.colors["bg_panel"]
        )
        history_title.pack(anchor="w", pady=(10, 2))
        
        hist_frame = tk.Frame(self.sidebar, bg=self.colors["bg_panel"])
        hist_frame.pack(fill="both", expand=True)
        
        self.hist_scroll = tk.Scrollbar(hist_frame, orient="vertical")
        self.hist_scroll.pack(side="right", fill="y")
        
        self.hist_list = tk.Listbox(
            hist_frame,
            font=("Consolas", 10),
            bg=self.colors["bg_main"],
            fg=self.colors["text_secondary"],
            bd=0,
            highlightthickness=1,
            highlightbackground=self.colors["grid_line"],
            selectbackground=self.colors["accent"],
            selectforeground=self.colors["bg_main"],
            yscrollcommand=self.hist_scroll.set
        )
        self.hist_list.pack(side="left", fill="both", expand=True)
        self.hist_scroll.config(command=self.hist_list.yview)

    def draw_divider(self):
        divider = tk.Frame(self.sidebar, height=1, bg=self.colors["grid_line"])
        divider.pack(fill="x", pady=(0, 10))

    def on_mode_change(self, event=None):
        self.game_mode = self.mode_var.get()
        if self.game_mode == MODE_PVP:
            self.diff_cb.configure(state="disabled")
        else:
            self.diff_cb.configure(state="readonly")
        self.restart_game()

    def on_difficulty_change(self, event=None):
        self.difficulty = self.diff_var.get()

    def on_theme_change(self, event=None):
        self.current_theme_name = self.theme_var.get()
        self.colors = THEMES[self.current_theme_name]
        
        # Update styling colors for window, canvas, and sidebar
        self.root.configure(bg=self.colors["bg_main"])
        self.board_container.configure(bg=self.colors["bg_main"])
        self.canvas.configure(bg=self.colors["bg_board"])
        self.sidebar.configure(bg=self.colors["bg_panel"])
        
        # Re-initialize controls to apply the new color schema
        self.setup_sidebar_widgets()
        self.draw_board()

    def restart_game(self):
        """Restarts the board state, timers, and overlays."""
        self.game.reset()
        self.timer_active = True
        self.game_start_time = time.time()
        self.turn_start_time = time.time()
        self.total_match_seconds = 0
        
        # Clear overlays
        self.canvas.delete("victory_overlay")
        
        # Update sidebar
        self.hist_list.delete(0, "end")
        self.lbl_turn.configure(text="当前回合: 执黑 (玩家)", fg=self.colors["accent"])
        self.update_scoreboard_label()
        
        self.draw_board()
        self.update_undo_redo_buttons()

    def draw_board(self):
        """Renders the standard 15x15 Goban grid and starry points."""
        self.canvas.delete("all")
        
        # Draw wooden board texture if Vintage Wood is selected
        w = self.canvas_size
        self.margin = 40
        self.cell_size = (w - 2 * self.margin) / (BOARD_SIZE - 1)
        
        # 1. Border Coordinates (A-O, 1-15)
        cols_label = "ABCDEFGHJKLMNOP"
        for i in range(BOARD_SIZE):
            pos = self.margin + i * self.cell_size
            # Draw Col Labels (Top & Bottom)
            self.canvas.create_text(
                pos, self.margin - 20,
                text=cols_label[i],
                font=("Consolas", 10, "bold"),
                fill=self.colors["text_secondary"]
            )
            self.canvas.create_text(
                pos, w - self.margin + 20,
                text=cols_label[i],
                font=("Consolas", 10, "bold"),
                fill=self.colors["text_secondary"]
            )
            # Draw Row Labels (Left & Right)
            row_num = BOARD_SIZE - i
            self.canvas.create_text(
                self.margin - 20, pos,
                text=str(row_num),
                font=("Consolas", 10, "bold"),
                fill=self.colors["text_secondary"]
            )
            self.canvas.create_text(
                w - self.margin + 20, pos,
                text=str(row_num),
                font=("Consolas", 10, "bold"),
                fill=self.colors["text_secondary"]
            )
            
        # 2. Draw Grid Lines
        for i in range(BOARD_SIZE):
            pos = self.margin + i * self.cell_size
            # Horizontal lines
            self.canvas.create_line(
                self.margin, pos,
                w - self.margin, pos,
                fill=self.colors["grid_line"],
                width=1.5
            )
            # Vertical lines
            self.canvas.create_line(
                pos, self.margin,
                pos, w - self.margin,
                fill=self.colors["grid_line"],
                width=1.5
            )
            
        # 3. Draw Traditional Star Points (星位)
        # In a 15x15 board, star points are placed at coordinates (3,3), (3,11), (11,3), (11,11), and center (7,7)
        star_indices = [3, 11]
        center_index = 7
        star_points = []
        for r in star_indices:
            for c in star_indices:
                star_points.append((r, c))
        star_points.append((center_index, center_index))
        
        for r, c in star_points:
            cx = self.margin + c * self.cell_size
            cy = self.margin + r * self.cell_size
            self.canvas.create_oval(
                cx - 4, cy - 4, cx + 4, cy + 4,
                fill=self.colors["grid_line"],
                outline=""
            )
            
        # 4. Redraw Existing Stones
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                stone = self.game.get_stone(x, y)
                if stone != 0:
                    self.draw_stone(x, y, stone)
                    
        # 5. Highlight the last placed stone
        if self.game.history:
            last_move = self.game.history[-1]
            lx = self.margin + last_move["x"] * self.cell_size
            ly = self.margin + last_move["y"] * self.cell_size
            r = self.cell_size * 0.4
            
            # Glow pulsing ring
            self.canvas.create_oval(
                lx - r - 2, ly - r - 2, lx + r + 2, ly + r + 2,
                outline=self.colors["highlight_ring"],
                width=2.5,
                tags="active_ring"
            )
            
        # 6. Draw Winning Line if any
        if self.game.winner is not None and self.game.winning_line:
            self.draw_winning_line()

    def draw_stone(self, x, y, stone_type, is_ghost=False):
        """Draws a beautiful 3D spherical gradient stone on the Canvas."""
        cx = self.margin + x * self.cell_size
        cy = self.margin + y * self.cell_size
        r = self.cell_size * 0.43 # Optimal radius
        
        opacity_tag = "ghost" if is_ghost else "stone"
        
        if is_ghost:
            # Simple transparent outline for ghost stone
            color = self.colors["stone_black_base"] if stone_type == 1 else self.colors["stone_white_base"]
            self.canvas.create_oval(
                cx - r, cy - r, cx + r, cy + r,
                outline=color,
                fill="",
                width=2,
                dash=(4, 4),
                tags=opacity_tag
            )
            return

        # Regular Stone with 3D shadow and specular gloss reflections
        # A. Radial Drop Shadow (Dark circle shifted slightly down-right)
        shadow_offset = 2.5
        self.canvas.create_oval(
            cx - r + shadow_offset, cy - r + shadow_offset + 1,
            cx + r + shadow_offset, cy + r + shadow_offset + 1,
            fill="#090B0E" if self.current_theme_name == THEME_DARK else "#4A3B30",
            outline="",
            tags=opacity_tag
        )
        
        # B. Base body
        base_color = self.colors["stone_black_base"] if stone_type == 1 else self.colors["stone_white_base"]
        self.canvas.create_oval(
            cx - r, cy - r, cx + r, cy + r,
            fill=base_color,
            outline="#2D323F" if stone_type == 2 else "", # Subtle outline for white stone
            width=1 if stone_type == 2 else 0,
            tags=opacity_tag
        )
        
        # C. 3D Specular Highlight layer (concentric shifting layers to look glass-like)
        # Shift highlight towards upper-left (light source representation)
        hx = cx - r * 0.25
        hy = cy - r * 0.25
        
        if stone_type == 1: # Black stone gradient
            # Draw deep grey glossy reflection
            self.canvas.create_oval(
                hx - r * 0.45, hy - r * 0.45,
                hx + r * 0.45, hy + r * 0.45,
                fill=self.colors["stone_black_light"],
                outline="",
                tags=opacity_tag
            )
            # Specular light dot
            dot_r = r * 0.15
            self.canvas.create_oval(
                cx - r * 0.45 - dot_r, cy - r * 0.45 - dot_r,
                cx - r * 0.45 + dot_r, cy - r * 0.45 + dot_r,
                fill="#FFFFFF",
                outline="",
                tags=opacity_tag
            )
        else: # White stone gradient
            # Pure white soft glow reflection
            self.canvas.create_oval(
                hx - r * 0.4, hy - r * 0.4,
                hx + r * 0.4, hy + r * 0.4,
                fill=self.colors["stone_white_light"],
                outline="",
                tags=opacity_tag
            )
            # Secondary minor glow
            self.canvas.create_oval(
                cx + r * 0.2, cy + r * 0.2,
                cx + r * 0.5, cy + r * 0.5,
                fill="#D4DBE5",
                outline="",
                tags=opacity_tag
            )

    def draw_winning_line(self):
        """Draws a premium shining laser line through the five winning stones."""
        if not self.game.winning_line:
            return
            
        coords = []
        for x, y in self.game.winning_line:
            cx = self.margin + x * self.cell_size
            cy = self.margin + y * self.cell_size
            coords.append((cx, cy))
            
        # Draw dynamic gold winning line
        start_x, start_y = coords[0]
        end_x, end_y = coords[-1]
        
        # Laser Shadow / Glow
        self.canvas.create_line(
            start_x, start_y, end_x, end_y,
            fill=self.colors["accent"],
            width=6,
            capstyle="round",
            tags="victory_line"
        )
        self.canvas.create_line(
            start_x, start_y, end_x, end_y,
            fill="#FFFFFF",
            width=2,
            capstyle="round",
            tags="victory_line"
        )

    def on_canvas_hover(self, event):
        """Monitors cursor coordinates to place transparent preview 'ghost stone'."""
        if self.game.winner is not None:
            return
            
        # Calculate closest intersection
        col = round((event.x - self.margin) / self.cell_size)
        row = round((event.y - self.margin) / self.cell_size)
        
        # Check bounds
        if 0 <= col < BOARD_SIZE and 0 <= row < BOARD_SIZE:
            # Only update if hovered coordinate has changed
            if col != self.hover_x or row != self.hover_y:
                self.hover_x = col
                self.hover_y = row
                
                # Clear existing ghost previews
                self.canvas.delete("ghost")
                
                # Render new ghost preview only on empty cell
                if self.game.get_stone(col, row) == 0:
                    self.draw_stone(col, row, self.game.current_player, is_ghost=True)
        else:
            self.on_canvas_leave()

    def on_canvas_leave(self, event=None):
        """Removes preview when mouse leaves board."""
        self.hover_x = -1
        self.hover_y = -1
        self.canvas.delete("ghost")

    def on_canvas_click(self, event):
        """Triggered when player clicks the canvas to place a stone."""
        if self.game.winner is not None:
            return
            
        col = round((event.x - self.margin) / self.cell_size)
        row = round((event.y - self.margin) / self.cell_size)
        
        if 0 <= col < BOARD_SIZE and 0 <= row < BOARD_SIZE:
            if self.game.get_stone(col, row) == 0:
                # In PvE mode, prevent player from clicking during AI turn
                if self.game_mode == MODE_PVE and self.game.current_player == 2:
                    return
                
                self.execute_turn(col, row)

    def execute_turn(self, x, y):
        """Executes a move, updates list logs, checks for win, triggers AI."""
        # Record time taken
        seconds_spent = time.time() - self.turn_start_time
        
        # Make the move
        success, info = self.game.make_move(x, y)
        if not success:
            return
            
        # Draw updated board
        self.draw_board()
        self.canvas.delete("ghost")
        
        # Append move info to scroll log
        player_label = "黑棋" if info["player"] == 1 else "白棋"
        coord_label = self.game.get_coordinate_label(x, y)
        log_entry = f"{len(self.game.history)}. {player_label}: {coord_label} ({seconds_spent:.1f}s)"
        self.hist_list.insert("end", log_entry)
        self.hist_list.see("end")
        
        # Set new turn timer
        self.turn_start_time = time.time()
        self.update_undo_redo_buttons()
        
        # Verify Win Status
        if self.game.winner is not None:
            self.end_game()
            return
            
        # Swap Turn label
        self.update_turn_indicators()

        # If PvE and it is AI's turn (White), queue the AI computation
        if self.game_mode == MODE_PVE and self.game.current_player == 2:
            self.root.after(100, self.trigger_ai_move)

    def trigger_ai_move(self):
        """Invokes the minimax AI engine in the background and places its stone."""
        if self.game.winner is not None:
            return
            
        # Show computing status in GUI
        self.lbl_turn.configure(text="AI 思考中...", fg=self.colors["accent"])
        self.root.update_idletasks()
        
        # Ensure AI color is aligned
        self.ai.ai_player = 2
        
        # Compute best move
        start = time.time()
        ai_move = self.ai.get_best_move(self.game, self.difficulty)
        duration = time.time() - start
        
        if ai_move:
            x, y = ai_move
            self.execute_turn(x, y)
        else:
            # Draw if no moves available
            self.game.winner = 3
            self.end_game()

    def undo_move(self):
        """Undoes the last move (or last two moves in PvE mode to keep it AI-to-Player)."""
        if not self.game.history:
            return
            
        # In PvE mode, undoing 1 move would revert to the AI's turn, which triggers another AI move immediately.
        # Thus, in PvE mode, we undo 2 moves (AI's move + Player's move), unless only 1 move has been made.
        if self.game_mode == MODE_PVE and len(self.game.history) >= 2:
            self.game.undo()
            self.game.undo()
            # Remove from listbox
            self.hist_list.delete(self.hist_list.size() - 1)
            self.hist_list.delete(self.hist_list.size() - 1)
        else:
            self.game.undo()
            self.hist_list.delete(self.hist_list.size() - 1)
            
        self.canvas.delete("victory_overlay")
        self.draw_board()
        self.update_turn_indicators()
        self.update_undo_redo_buttons()
        self.turn_start_time = time.time()

    def redo_move(self):
        """Redoes the last undone move (or last two moves in PvE mode)."""
        if not self.game.redo_stack:
            return
            
        if self.game_mode == MODE_PVE and len(self.game.redo_stack) >= 2:
            # Redo player move
            p_move = self.game.redo()
            player_label = "黑棋" if p_move["player"] == 1 else "白棋"
            coord_label = self.game.get_coordinate_label(p_move["x"], p_move["y"])
            self.hist_list.insert("end", f"{len(self.game.history)}. {player_label}: {coord_label} (redo)")
            
            # Redo AI move
            ai_move = self.game.redo()
            ai_label = "黑棋" if ai_move["player"] == 1 else "白棋"
            ai_coord = self.game.get_coordinate_label(ai_move["x"], ai_move["y"])
            self.hist_list.insert("end", f"{len(self.game.history)}. {ai_label}: {ai_coord} (redo)")
        else:
            move = self.game.redo()
            if move:
                player_label = "黑棋" if move["player"] == 1 else "白棋"
                coord_label = self.game.get_coordinate_label(move["x"], move["y"])
                self.hist_list.insert("end", f"{len(self.game.history)}. {player_label}: {coord_label} (redo)")
                
        self.draw_board()
        self.update_turn_indicators()
        self.update_undo_redo_buttons()
        self.turn_start_time = time.time()
        
        # Verify Win Status after Redo
        if self.game.winner is not None:
            self.end_game()

    def show_hint(self):
        """Highlights the AI recommended best move as an overlay hint."""
        if self.game.winner is not None:
            return
            
        # Call AI for current player
        self.ai.ai_player = self.game.current_player
        self.ai.player = 3 - self.game.current_player
        
        hint_move = self.ai.get_best_move(self.game, DIFFICULTY_HARD)
        if hint_move:
            hx, hy = hint_move
            cx = self.margin + hx * self.cell_size
            cy = self.margin + hy * self.cell_size
            r = self.cell_size * 0.4
            
            # Clean old hints
            self.canvas.delete("hint")
            
            # Draw hint glow ring
            self.canvas.create_oval(
                cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4,
                outline=self.colors["accent"],
                width=3.5,
                dash=(5, 3),
                tags="hint"
            )
            # Remove hint ring after 2.5 seconds
            self.root.after(2500, lambda: self.canvas.delete("hint"))

    def update_turn_indicators(self):
        """Swaps text displaying whose turn it is."""
        if self.game.current_player == 1:
            self.lbl_turn.configure(text="当前回合: 执黑 (玩家)", fg=self.colors["text_primary"])
        else:
            if self.game_mode == MODE_PVE:
                self.lbl_turn.configure(text="当前回合: AI (执白)", fg=self.colors["accent"])
            else:
                self.lbl_turn.configure(text="当前回合: 执白 (玩家)", fg=self.colors["text_primary"])

    def update_undo_redo_buttons(self):
        """Toggles buttons depending on whether undo/redo stack contains elements."""
        if self.game.history:
            self.btn_undo.configure(state="normal")
        else:
            self.btn_undo.configure(state="disabled")
            
        if self.game.redo_stack:
            self.btn_redo.configure(state="normal")
        else:
            self.btn_redo.configure(state="disabled")

    def update_clock(self):
        """Recursive loop that updates turn and game clocks in real-time."""
        if self.timer_active and self.game.winner is None:
            # Update Match Clock
            self.total_match_seconds = int(time.time() - self.game_start_time)
            m, s = divmod(self.total_match_seconds, 60)
            match_time_str = f"{m:02d}:{s:02d}"
            
            # Update Turn Clock
            turn_elapsed = time.time() - self.turn_start_time
            
            # Draw to UI
            self.lbl_timers.configure(
                text=f"局时: {match_time_str}  |  步时: {turn_elapsed:.1f}s"
            )
            
        self.root.after(100, self.update_clock)

    def update_scoreboard_label(self):
        """Displays historical score counter."""
        if self.game_mode == MODE_PVE:
            p_score = self.stats["PvE"]["Player"]
            ai_score = self.stats["PvE"]["AI"]
            self.lbl_score.configure(text=f"战绩比分 | 玩家 {p_score} : {ai_score} AI")
        else:
            b_score = self.stats["PvP"]["Black"]
            w_score = self.stats["PvP"]["White"]
            self.lbl_score.configure(text=f"对局比分 | 黑棋 {b_score} : {w_score} 白棋")

    def reset_stats(self):
        self.stats = {"PvP": {"Black": 0, "White": 0, "Draw": 0}, "PvE": {"Player": 0, "AI": 0, "Draw": 0}}
        self.update_scoreboard_label()

    def end_game(self):
        """Triggers overlay banner on canvas for a premium, styled match-end notification."""
        self.timer_active = False
        winner = self.game.winner
        
        # A. Record statistics
        if self.game_mode == MODE_PVE:
            if winner == 1:
                self.stats["PvE"]["Player"] += 1
                title = "🎉 恭喜！你击败了 AI！"
                sub = "执黑胜出"
            elif winner == 2:
                self.stats["PvE"]["AI"] += 1
                title = "🤖 遗憾！AI 赢得了本局对决！"
                sub = "执白胜出"
            else:
                self.stats["PvE"]["Draw"] += 1
                title = "🤝 棋逢对手！双方握手言和！"
                sub = "平局"
        else:
            if winner == 1:
                self.stats["PvP"]["Black"] += 1
                title = "⚫ 黑棋胜利！"
                sub = "执黑取得胜利"
            elif winner == 2:
                self.stats["PvP"]["White"] += 1
                title = "⚪ 白棋胜利！"
                sub = "执白取得胜利"
            else:
                self.stats["PvP"]["Draw"] += 1
                title = "🤝 双方平局！"
                sub = "棋盘已满"

        self.update_scoreboard_label()
        
        # B. Draw beautiful glassmorphism popup banner directly on canvas
        w = self.canvas_size
        self.canvas.create_rectangle(
            self.margin + 40, w // 2 - 80,
            w - self.margin - 40, w // 2 + 80,
            fill=self.colors["bg_panel"],
            outline=self.colors["accent"],
            width=2,
            tags="victory_overlay"
        )
        
        # Draw winner heading text
        self.canvas.create_text(
            w // 2, w // 2 - 30,
            text=title,
            font=("Microsoft YaHei", 18, "bold"),
            fill=self.colors["accent"],
            tags="victory_overlay"
        )
        
        # Draw subtitle detail text
        self.canvas.create_text(
            w // 2, w // 2 + 10,
            text=f"{sub} | 共 {len(self.game.history)} 步 | 用时 {self.total_match_seconds // 60:02d}:{self.total_match_seconds % 60:02d}",
            font=("Microsoft YaHei", 10),
            fill=self.colors["text_secondary"],
            tags="victory_overlay"
        )
        
        # Draw an integrated Play Again button inside the banner
        # We can implement a clickable text box in tkinter canvas
        btn_bg = self.canvas.create_rectangle(
            w // 2 - 60, w // 2 + 30,
            w // 2 + 60, w // 2 + 60,
            fill=self.colors["btn_normal"],
            outline=self.colors["grid_line"],
            width=1,
            tags="victory_overlay"
        )
        btn_txt = self.canvas.create_text(
            w // 2, w // 2 + 45,
            text="再来一局",
            font=("Microsoft YaHei", 10, "bold"),
            fill=self.colors["text_primary"],
            tags="victory_overlay"
        )
        
        # Bind click triggers to elements
        self.canvas.tag_bind(btn_bg, "<Button-1>", lambda e: self.restart_game())
        self.canvas.tag_bind(btn_txt, "<Button-1>", lambda e: self.restart_game())
        
        # Hover reactions for custom canvas button
        def on_btn_enter(e):
            self.canvas.itemconfig(btn_bg, fill=self.colors["btn_hover"])
        def on_btn_leave(e):
            self.canvas.itemconfig(btn_bg, fill=self.colors["btn_normal"])
            
        self.canvas.tag_bind(btn_bg, "<Enter>", on_btn_enter)
        self.canvas.tag_bind(btn_bg, "<Leave>", on_btn_leave)
        self.canvas.tag_bind(btn_txt, "<Enter>", on_btn_enter)
        self.canvas.tag_bind(btn_txt, "<Leave>", on_btn_leave)
        
        # Display Turn as Over
        self.lbl_turn.configure(text="对局已结束", fg=self.colors["text_secondary"])
