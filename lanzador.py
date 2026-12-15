import os
import sys
import time
import threading
import webbrowser
import traceback

def resolver_ruta(ruta_relativa):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, ruta_relativa)
    return os.path.join(os.path.abspath("."), ruta_relativa)

def abrir_navegador_seguro():
    time.sleep(2.5)
    webbrowser.open("http://127.0.0.1:8501")

if __name__ == "__main__":
    carpeta_exe = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.abspath(".")
    ruta_log = os.path.join(carpeta_exe, "error_arranque.txt")

    try:
        # 1. Evita fallos de consola nula en otras PCs
        if sys.stdout is None:
            sys.stdout = open(os.devnull, "w", encoding="utf-8")
        if sys.stderr is None:
            sys.stderr = open(os.devnull, "w", encoding="utf-8")

        # 2. Evita bloqueos de firewall/red corporativa
        os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"] = "false"
        os.environ["STREAMLIT_SERVER_HEADLESS"] = "true"
        os.environ["STREAMLIT_SERVER_ADDRESS"] = "127.0.0.1"
        os.environ["STREAMLIT_SERVER_PORT"] = "8501"

        import streamlit.web.cli as stcli

        os.chdir(resolver_ruta("."))
        ruta_app = resolver_ruta("app.py")

        # 3. Abre el navegador automáticamente
        threading.Thread(target=abrir_navegador_seguro, daemon=True).start()

        sys.argv = [
            "streamlit",
            "run",
            ruta_app,
            "--global.developmentMode=false",
            "--server.headless=true",
            "--server.address=127.0.0.1",
            "--server.port=8501"
        ]
        sys.exit(stcli.main())

    except Exception:
        with open(ruta_log, "w", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        sys.exit(1)
