import json
import mimetypes
import pickle
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

import numpy as np

BASE_DIR = Path(__file__).resolve().parent
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "static"


def load_model(path: str):
    with open(path, "rb") as model_file:
        return pickle.load(model_file)


model = load_model(str(BASE_DIR / "slr_tips_model11.pkl"))


def prediction_for_bill(bill_value: float):
    predicted_tip = float(model.predict(np.array([[bill_value]]))[0])
    tip_percent = (predicted_tip / bill_value * 100) if bill_value > 0 else 0.0
    return {
        "bill": round(bill_value, 2),
        "predicted_tip": round(predicted_tip, 2),
        "tip_percent": round(tip_percent, 2),
    }


def chart_data():
    bills = np.linspace(0, 5000, 30)
    tips = model.predict(bills.reshape(-1, 1))
    points = [
        {"bill": round(float(b), 2), "tip": round(float(t), 2)}
        for b, t in zip(bills, tips)
    ]

    equation = None
    if hasattr(model, "coef_") and hasattr(model, "intercept_"):
        slope = float(np.ravel(model.coef_)[0])
        intercept = float(np.ravel(model.intercept_)[0])
        equation = f"Tip = {slope:.4f} × Bill + {intercept:.4f}"

    return {"points": points, "equation": equation}


class AppHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload, status=200):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_file(self, file_path: Path, status=200):
        if not file_path.exists() or not file_path.is_file():
            self.send_error(404, "Not found")
            return

        content = file_path.read_bytes()
        content_type = mimetypes.guess_type(str(file_path))[0] or "application/octet-stream"

        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path == "/":
            self._send_file(TEMPLATES_DIR / "index.html")
            return

        if parsed.path == "/line-data":
            self._send_json(chart_data())
            return

        if parsed.path.startswith("/static/"):
            rel = parsed.path.replace("/static/", "", 1)
            self._send_file(STATIC_DIR / rel)
            return

        self.send_error(404, "Not found")

    def do_POST(self):
        parsed = urlparse(self.path)

        if parsed.path != "/predict":
            self.send_error(404, "Not found")
            return

        content_length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(content_length).decode("utf-8") if content_length else "{}"

        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON payload."}, status=400)
            return

        bill = payload.get("bill")
        if bill is None:
            self._send_json({"error": "Missing 'bill' value in request body."}, status=400)
            return

        try:
            bill_value = float(bill)
        except (TypeError, ValueError):
            self._send_json({"error": "Bill amount must be a valid number."}, status=400)
            return

        if bill_value < 0:
            self._send_json({"error": "Bill amount must be zero or greater."}, status=400)
            return

        self._send_json(prediction_for_bill(bill_value))


def run_server(host="0.0.0.0", port=8501):
    server = HTTPServer((host, port), AppHandler)
    print(f"Server running at http://{host}:{port}")
    server.serve_forever()


if __name__ == "__main__":
    run_server()
