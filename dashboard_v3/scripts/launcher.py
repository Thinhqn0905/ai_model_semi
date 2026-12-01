"""ReGenATE Dashboard launcher (built into ReGenATE_Dashboard.exe with PyInstaller).
Starts `python -m streamlit run app.py` in the dashboard folder with the installed Python, waits for the server,
opens the browser, and stops the server when this window is closed.
shortcut: uses the system Python and the dashboard folder next to the exe or in DASHBOARD_DIR; it is not a
self-contained bundle (Streamlit + the research backend are too large and fragile to freeze).
"""
import os, shutil, subprocess, sys, time, urllib.request, webbrowser
from pathlib import Path

PORT = 8501
HERE = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
CANDIDATES = [os.environ.get("DASHBOARD_DIR", ""), HERE, HERE.parent, Path(r"D:\Subject_ProjectClass\semipox\dashboard_v3")]


def main():
    app = next((Path(c) for c in CANDIDATES if c and (Path(c) / "app.py").is_file()), None)
    py = shutil.which("python") or shutil.which("py")
    if app is None or py is None:
        input(f"Cannot find {'app.py' if app is None else 'Python on PATH'}. Press Enter to exit."); return
    print(f"ReGenATE Dashboard V3 - OFFLINE SIMULATION / REPLAY\nFolder: {app}\nStarting at http://localhost:{PORT} ... (close this window to stop)")
    srv = subprocess.Popen([py, "-m", "streamlit", "run", "app.py", "--server.headless", "true", "--server.port", str(PORT),
                            "--browser.gatherUsageStats", "false"], cwd=app)
    for _ in range(120):
        try:
            urllib.request.urlopen(f"http://localhost:{PORT}/_stcore/health", timeout=1); break
        except Exception:
            if srv.poll() is not None:
                input("Server exited with an error (see messages above). Press Enter to exit."); return
            time.sleep(1)
    webbrowser.open(f"http://localhost:{PORT}")
    try:
        srv.wait()
    except KeyboardInterrupt:
        srv.terminate()


if __name__ == "__main__":
    main()
