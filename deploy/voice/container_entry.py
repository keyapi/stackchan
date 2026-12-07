"""Fixed image entrypoint, not a host preparation command or an isolation boundary."""
import os
from pathlib import Path
import sys

from p1_prepare import check_runtime, verify_models


if __name__ == "__main__":
    if sys.platform != "linux" or not Path("/.dockerenv").is_file():
        raise SystemExit("Use the documented Docker deployment; not a host startup command")
    app = "/opt/xiaozhi-esp32-server"
    try:
        check_runtime("/opt/p1-runtime", app, "/opt/p1-source.json")
        verify_models(app + "/models")
    except Exception:
        raise SystemExit("P1 image preflight rejected; server not started") from None
    os.chdir(app)
    os.execv(sys.executable, [sys.executable, "app.py"])
