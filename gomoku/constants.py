# constants.py - Configuration and scoring parameters for Gomoku

# Board Configurations
BOARD_SIZE = 15

# Game Modes
MODE_PVP = "PvP"  # Player vs Player (Local)
MODE_PVE = "PvE"  # Player vs AI

# AI Difficulty Levels
DIFFICULTY_EASY = "Easy"
DIFFICULTY_MEDIUM = "Medium"
DIFFICULTY_HARD = "Hard"

# UI Themes
THEME_DARK = "Dark Slate"
THEME_WOOD = "Vintage Wood"

THEMES = {
    THEME_DARK: {
        "bg_main": "#12151C",         # Deep dark blue-grey
        "bg_panel": "#1D212A",        # Premium dark slate panel
        "bg_board": "#242936",        # Carbon board style
        "grid_line": "#3A4356",       # Grid lines
        "accent": "#FFC93C",          # Rich warm gold
        "text_primary": "#FFFFFF",     # Bright white text
        "text_secondary": "#A0AABF",   # Muted blue-grey text
        "btn_normal": "#2D3446",       # Normal button background
        "btn_hover": "#3D4862",        # Hover button background
        "stone_black_base": "#000000", # Pure black stone base
        "stone_black_light": "#4F535C",# Shiny highlight for black stone
        "stone_white_base": "#E2E8F0", # Off-white stone base
        "stone_white_light": "#FFFFFF",# Shiny highlight for white stone
        "highlight_ring": "#FF5964"    # Red/coral for last move ring
    },
    THEME_WOOD: {
        "bg_main": "#1E1610",         # Dark wood ambient
        "bg_panel": "#2D2017",        # Mahogany-like card background
        "bg_board": "#DCB382",        # Warm high-quality light spruce wood
        "grid_line": "#6B4C35",       # Rich dark brown grid lines
        "accent": "#D4AF37",          # Classic gold
        "text_primary": "#F7EFE5",     # Warm cream text
        "text_secondary": "#B5A496",   # Soft beige text
        "btn_normal": "#463224",       # Muted brown button
        "btn_hover": "#5A4230",        # Hover brown button
        "stone_black_base": "#1A1A1A",
        "stone_black_light": "#555555",
        "stone_white_base": "#F0EFEB",
        "stone_white_light": "#FFFFFF",
        "highlight_ring": "#00ADB5"    # Cyan ring for a neat contrast on wood
    }
}

# Gomoku Pattern Scores for Heuristic Evaluation
# Positive scores for AI, negative for Player
SCORE_FIVE = 100000           # 5 in a row (Win)
SCORE_LIVE_FOUR = 10000       # .XXXX. (Unblocked 4)
SCORE_BLOCKED_FOUR = 1200     # oXXXX. or .X.XXX. or XX.XX (Blocked 4)
SCORE_LIVE_THREE = 1000       # .XXX. or .XX.X. (Unblocked 3)
SCORE_BLOCKED_THREE = 150     # oXXX. (Blocked 3)
SCORE_LIVE_TWO = 100          # .XX. (Unblocked 2)
SCORE_BLOCKED_TWO = 10        # oXX. (Blocked 2)
SCORE_ONE = 2                 # Single stone near others
