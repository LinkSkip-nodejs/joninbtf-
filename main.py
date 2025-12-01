import json
import os
import sys
import webbrowser
import pathlib
import http.server
import socketserver
import threading
import tkinter as tk
import tkinter.font as tkfont
import logging

from tkinter import messagebox

# Suppress HTTP server logging
logging.getLogger('http.server').setLevel(logging.CRITICAL)

# Global web server reference to keep it alive
_web_server = None
_web_server_thread = None
_serve_dir = None

CONFIG_NAME = "config.json"

DEFAULTS = {
    "message": "Hello, World!",
    "font_family": "Segoe UI", 
    "font_size": 96,
    "bg_color": "#111111",
    "fg_color": "#FFFFFF",
    "width": 900,
    "height": 300
}


def load_config(path):
    cfg = DEFAULTS.copy()
    try:
        with open(path, "r", encoding="utf-8") as f:
            user = json.load(f)
            if not isinstance(user, dict):
                return cfg
            cfg.update(user)
    except Exception:
        # If config missing or invalid, use defaults
        pass
    return cfg


def center_window(root, w, h):
    root.update_idletasks()
    ws = root.winfo_screenwidth()
    hs = root.winfo_screenheight()
    x = (ws // 2) - (w // 2)
    y = (hs // 2) - (h // 2)
    root.geometry(f"{w}x{h}+{x}+{y}")


def main():
    # Prefer an editable `config.json` next to the exe when frozen. This
    # allows users to change the message after the one-file exe is created.
    if getattr(sys, "frozen", False):
        # Running as a bundled exe created by PyInstaller
        exe_dir = os.path.dirname(sys.executable)
        cfg_path_external = os.path.join(exe_dir, CONFIG_NAME)
        if os.path.exists(cfg_path_external):
            cfg = load_config(cfg_path_external)
        else:
            # Fall back to the bundled data inside _MEIPASS
            base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
            cfg_path = os.path.join(base_dir, CONFIG_NAME)
            cfg = load_config(cfg_path)
    else:
        # Running from source: load config from project folder
        cfg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), CONFIG_NAME)
        cfg = load_config(cfg_path)

    # Build a modern, canvas-based UI with gradient background, gradient text
    root = tk.Tk()
    root.title("Hello — Modern")
    # Remove native decorations for a custom title bar
    root.overrideredirect(True)

    w = int(cfg.get("width", DEFAULTS["width"]))
    h = int(cfg.get("height", DEFAULTS["height"]))
    center_window(root, w, h)

    font_family = cfg.get("font_family", DEFAULTS["font_family"])
    font_size = int(cfg.get("font_size", DEFAULTS["font_size"]))

    f = tkfont.Font(family=font_family, size=font_size, weight="bold")

    label = tk.Label(root,
                     text=cfg.get("message", DEFAULTS["message"]),
                     font=f,
                     fg=cfg.get("fg_color"),
                     bg=cfg.get("bg_color"))
    label.pack(expand=True, fill="both")

    # Controls frame with an Exit button and a Web Version button
    ctrl_font = tkfont.Font(size=12)
    controls = tk.Frame(root, bg=cfg.get("bg_color"))
    controls.pack(side="bottom", fill="x", pady=8)

    # Make a proper close handler that shuts down any local HTTP servers
    def close_app():
        global _web_server
        try:
            if _web_server is not None:
                try:
                    _web_server.shutdown()
                    _web_server.server_close()
                except Exception:
                    pass
                _web_server = None
        finally:
            root.destroy()

    exit_btn = tk.Button(controls,
                         text="Exit",
                         command=close_app,
                         font=ctrl_font,
                         fg=cfg.get("fg_color"),
                         bg="#c0392b",
                         activebackground="#e74c3c",
                         bd=0,
                         padx=12,
                         pady=6)
    exit_btn.pack(side="right", padx=10)

    def open_web_version():
        # Serve the HTML file over a persistent local HTTP server.
        global _web_server, _web_server_thread, _serve_dir
        
        fname = "joninbtfweb.html"
        if getattr(sys, "frozen", False):
            exe_dir = os.path.dirname(sys.executable)
            external = os.path.join(exe_dir, fname)
            if os.path.exists(external):
                path = external
            else:
                base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
                path = os.path.join(base_dir, fname)
        else:
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), fname)

        if not os.path.exists(path):
            messagebox.showerror("Not found", f"{fname} not found: {path}")
            return

        serve_dir = os.path.dirname(path)
        _serve_dir = serve_dir

        # Only start server once
        if _web_server is None:
            # Custom handler that serves from a specific directory
            class DirectoryHandler(http.server.SimpleHTTPRequestHandler):
                def log_message(self, format, *args):
                    pass  # Suppress logging
                
                def do_GET(self):
                    # Map requests to the serve directory
                    if self.path == "/" or self.path == "":
                        self.path = f"/{os.path.basename(path)}"
                    
                    # Get the file path
                    file_path = os.path.join(serve_dir, self.path.lstrip("/"))
                    
                    # Security: prevent directory traversal
                    file_path = os.path.abspath(file_path)
                    if not file_path.startswith(os.path.abspath(serve_dir)):
                        self.send_error(403, "Forbidden")
                        return
                    
                    # Serve the file
                    if os.path.isfile(file_path):
                        try:
                            with open(file_path, 'rb') as f:
                                self.send_response(200)
                                self.send_header('Content-type', 'text/html')
                                self.end_headers()
                                self.wfile.write(f.read())
                        except Exception as e:
                            self.send_error(500, str(e))
                    else:
                        self.send_error(404, "File not found")
            
            try:
                socketserver.TCPServer.allow_reuse_address = True
                _web_server = socketserver.TCPServer(("127.0.0.1", 0), DirectoryHandler)
                port = _web_server.server_address[1]
                
                _web_server_thread = threading.Thread(target=_web_server.serve_forever, daemon=False)
                _web_server_thread.start()
            except Exception as e:
                messagebox.showerror("Server Error", f"Could not start web server: {e}")
                _web_server = None
                return
        else:
            port = _web_server.server_address[1]

        url = f"http://127.0.0.1:{port}/{os.path.basename(path)}"
        webbrowser.open_new_tab(url)

    web_btn = tk.Button(controls,
                        text="Open Web Version",
                        command=open_web_version,
                        font=ctrl_font,
                        fg=cfg.get("fg_color"),
                        bg="#2980b9",
                        activebackground="#3498db",
                        bd=0,
                        padx=12,
                        pady=6)
    web_btn.pack(side="right", padx=10)

    # Ensure local servers are shut down on window close or Escape
    root.protocol("WM_DELETE_WINDOW", close_app)
    root.bind("<Escape>", lambda e: close_app())

    # Close on Escape
    root.bind("<Escape>", lambda e: root.destroy())

    # Resize label when window size changes (adjust font size proportionally)
    def on_resize(event):
        try:
            # scale font by height
            new_size = max(8, int(event.height * 0.5))
            f.configure(size=new_size)
        except Exception:
            pass

    root.bind("<Configure>", on_resize)

    root.mainloop()


if __name__ == "__main__":
    main()
