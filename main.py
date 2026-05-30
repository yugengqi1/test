# main.py - Application entry point for Gomoku

import tkinter as tk
from tkinter import ttk
from gomoku.gui import GomokuGUI

def main():
    root = tk.Tk()
    
    # Configure global application icon/styling if available
    # Set window title and configure scaling for high-DPI displays
    try:
        # Enable sharp fonts on Windows (High DPI awareness)
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass # Fallback if not on Windows or unsupported
        
    # Configure global modern TTK style theme (Flat and Clean)
    style = ttk.Style()
    
    # We use a clean 'clam' theme as the base for customizing
    if 'clam' in style.theme_names():
        style.theme_use('clam')
        
    # Custom styling for comboboxes to match premium dark/wood aesthetic
    style.configure(
        "TCombobox",
        fieldbackground="#2D3446",
        background="#1D212A",
        foreground="#FFFFFF",
        bordercolor="#3A4356",
        darkcolor="#12151C",
        lightcolor="#3A4356",
        arrowcolor="#FFC93C"
    )
    
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", "#2D3446"), ("active", "#3D4862")],
        background=[("readonly", "#1D212A"), ("active", "#2D3446")],
        foreground=[("readonly", "#FFFFFF"), ("active", "#FFFFFF")]
    )
    
    # Launch GUI
    app = GomokuGUI(root)
    
    # Start the event loop
    root.mainloop()

if __name__ == "__main__":
    main()
