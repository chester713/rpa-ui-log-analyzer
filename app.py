"""Flask web application for RPA UI Interaction Design Discovery."""

import logging
import os
import json
import secrets
import threading
import time
import uuid
import csv
import warnings
from datetime import datetime
from urllib.parse import quote
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from werkzeug.utils import secure_filename

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Keep the root logger at INFO so third-party libraries (urllib3, matplotlib,
# graphviz, pm4py) don't flood the console, but keep this app's own loggers
# verbose for debugging the pipeline.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logging.getLogger("src").setLevel(logging.DEBUG)
logging.getLogger(__name__).setLevel(logging.DEBUG)
_logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "data/uploads"
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024
app.config["JSON_SORT_KEYS"] = False
app.json.sort_keys = False

_secret_key = os.environ.get("SECRET_KEY")
if not _secret_key:
    _secret_key = secrets.token_hex(32)
    warnings.warn(
        "SECRET_KEY environment variable is not set. Sessions will not persist across "
        "server restarts. Set SECRET_KEY for production deployments.",
        RuntimeWarning,
        stacklevel=1,
    )
app.config["SECRET_KEY"] = _secret_key

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
os.makedirs("config", exist_ok=True)
os.makedirs("data", exist_ok=True)
os.makedirs(os.path.join("data", "progressive"), exist_ok=True)

from src.web.progressive import bp as _progressive_bp
app.register_blueprint(_progressive_bp)

MAX_PREVIEW_ROWS = 100
MAX_HISTORY_ENTRIES = 200
MAX_UPLOAD_MB = 16
LLM_DETECT_SAMPLE_ROWS = 100

def _read_csv_dedup(filepath: str, max_rows: int | None = None) -> tuple:
    """Open a CSV and return (unique_fieldnames, rows_as_dicts).

    Uses utf-8-sig to strip an optional BOM and CSVLoader._dedup_headers so that
    files with duplicate column names are read correctly.
    """
    from src.parser.csv_loader import CSVLoader
    with open(filepath, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        raw_headers = next(reader, [])
        headers = CSVLoader._dedup_headers(raw_headers)
        rows = []
        for i, values in enumerate(reader):
            if max_rows is not None and i >= max_rows:
                break
            rows.append({h: (values[j] if j < len(values) else "") for j, h in enumerate(headers)})
    return headers, rows


def get_history():
    history_path = "data/history.json"
    if os.path.exists(history_path):
        try:
            with open(history_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                return loaded if isinstance(loaded, list) else []
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_history(history):
    history_path = "data/history.json"
    with open(history_path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


@app.route("/")
def index():
    return render_template("welcome.html")


def _remember_llm_choice(llm_client) -> None:
    """Record which model this analysis uses.

    The first task (selecting the event column) may have switched to the backup model.
    Later requests build their own client, so they read this to stay on the same model.
    """
    model = getattr(llm_client, "model", None)
    if model:
        session["llm_model"] = model
        session["llm_backup_used"] = bool(getattr(llm_client, "used_backup", False))


def _upload_error(message: str, llm: bool = False):
    """Send the user back to the upload page, which shows ``message`` in its red box.

    Model problems use ``llm_error`` (shown as "LLM error: …"); anything else ``error``.
    """
    return redirect(f"/upload?{'llm_error' if llm else 'error'}={quote(message)}")


@app.route("/upload")
def upload():
    return render_template("index.html")


@app.route("/select-column", methods=["GET", "POST"])
def select_column():
    """Show page for selecting event column after file upload."""
    if request.method == "POST":
        if "file" not in request.files:
            return jsonify({"error": "No file uploaded"}), 400

        file = request.files["file"]
        if file.filename == "":
            return jsonify({"error": "No file selected"}), 400

        if not file.filename.endswith(".csv"):
            return jsonify({"error": "Only CSV files are allowed"}), 400

        filename = secure_filename(file.filename)
        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"], f"{uuid.uuid4()}_{filename}"
        )
        file.save(filepath)

        from src.llm.client import LLMError, get_llm_client
        from src.parser.csv_loader import CSVLoader

        try:
            columns, rows = _read_csv_dedup(filepath, max_rows=MAX_PREVIEW_ROWS)

            llm_client = get_llm_client()
            loader = CSVLoader(llm_client)
            detected = loader._detect_event_column_with_llm(
                columns, sample_rows=rows
            )

            session["uploaded_file"] = filepath
            session["filename"] = filename
            _remember_llm_choice(llm_client)

            return render_template(
                "columns.html",
                columns=columns,
                detected_column=detected,
                llm_recommended=loader.llm_recommended,
                rows=rows,
                filename=filename,
            )

        except LLMError as exc:
            # A model problem (missing key, provider overloaded, quota, ...): say what it is.
            _logger.warning("LLM error during column detection in /select-column: %s", exc)
            return _upload_error(str(exc), llm=True)
        except UnicodeDecodeError:
            _logger.warning("Uploaded file is not valid UTF-8", exc_info=True)
            return _upload_error(
                "The file could not be read as UTF-8 text. Save it as \"CSV UTF-8\" "
                "(in Excel: Save As > CSV UTF-8) and upload it again."
            )
        except Exception:
            _logger.exception("Error during column detection in /select-column")
            return _upload_error("An internal error occurred while reading the file. Please try again.")

    return redirect("/upload")


@app.route("/detect-column", methods=["POST"])
def detect_column():
    """Detect event column using LLM and return columns for user selection."""
    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    if not file.filename.endswith(".csv"):
        return jsonify({"error": "Only CSV files are allowed"}), 400

    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config["UPLOAD_FOLDER"], f"{uuid.uuid4()}_{filename}")
    file.save(filepath)

    from src.llm.client import LLMError, get_llm_client
    from src.parser.csv_loader import CSVLoader

    try:
        columns, preview_rows = _read_csv_dedup(filepath, max_rows=LLM_DETECT_SAMPLE_ROWS)

        llm_client = get_llm_client()
        loader = CSVLoader(llm_client)
        detected = loader._detect_event_column_with_llm(
            columns, sample_rows=preview_rows
        )

        session["uploaded_file"] = filepath
        session["filename"] = filename
        _remember_llm_choice(llm_client)

        return jsonify(
            {
                "columns": columns,
                "detected_column": detected,
                "llm_recommended": loader.llm_recommended,
                "upload_id": str(uuid.uuid4()),
            }
        )

    except LLMError as exc:
        _logger.warning("LLM error during column detection in /detect-column: %s", exc)
        return jsonify({"error": str(exc), "llm_error": True}), 502
    except Exception:
        _logger.exception("Error during column detection in /detect-column")
        return jsonify({"error": "An internal error occurred. Please try again."}), 500


def _find_entry(history_id):
    return next((h for h in get_history() if h.get("id") == history_id), None)


def _view_for(entry):
    """The stored analysis of a history entry, as shown by the workspace and results pages."""
    from src.web.progressive import build_view
    from src.web.step_store import StepStore

    aid = entry.get("progressive_aid")
    if not aid or not StepStore.exists(aid):
        return None
    return build_view(StepStore(aid))


@app.route("/results/<history_id>")
def results(history_id):
    entry = _find_entry(history_id)
    if entry is None:
        return "Analysis not found", 404
    return render_template("results.html", entry=entry, view=_view_for(entry))


@app.route("/workspace/<history_id>")
def workspace(history_id):
    from src.web.progressive import STAGES, STAGE_GROUPS, STAGE_LOGIC

    entry = _find_entry(history_id)
    if entry is None:
        return "Analysis not found", 404
    return render_template(
        "workspace.html", entry=entry, view=_view_for(entry),
        stages=STAGES, stage_groups=STAGE_GROUPS, logic=STAGE_LOGIC,
    )


@app.route("/visualisation")
def visualisation_home():
    """The layered map without an analysis: open an exported CSV file to draw one."""
    return render_template("visualisation.html", entry=None, model=None, notice=None)


@app.route("/visualisation/<history_id>")
def visualisation(history_id):
    """The layered map of a stored analysis."""
    from src.web.visualisation import build_model, rows_from_view

    entry = _find_entry(history_id)
    if entry is None:
        return "Analysis not found", 404
    view = _view_for(entry)
    if not view or not view.get("activities"):
        notice = ("The UI activities have not been normalised yet. Open step 3 of the guided analysis "
                  "to run it, or open an exported CSV file.")
        return render_template("visualisation.html", entry=entry, model=None, notice=notice)
    model = build_model(rows_from_view(view), title=entry.get("filename") or "", aid=entry.get("progressive_aid"))
    return render_template("visualisation.html", entry=entry, model=model, notice=None)


@app.route("/visualisation/open-export", methods=["POST"])
def visualisation_open_export():
    """The layered map of an exported CSV file, as JSON for the page."""
    from src.web.visualisation import build_model, rows_from_export

    file = request.files.get("file")
    if file is None or not file.filename:
        return jsonify({"error": "No file selected."}), 400
    try:
        text = file.read().decode("utf-8-sig")
        model = build_model(rows_from_export(text), title=secure_filename(file.filename))
    except UnicodeDecodeError:
        return jsonify({"error": "The file could not be read as UTF-8 text. "
                                 "Save it as \"CSV UTF-8\" and open it again."}), 400
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    return jsonify(model)


@app.route("/history")
def history():
    return render_template("history.html", history=get_history())


@app.route("/history/<history_id>")
def history_detail(history_id):
    return redirect(url_for("results", history_id=history_id))


if __name__ == "__main__":
    app.run(debug=True, port=5001)
