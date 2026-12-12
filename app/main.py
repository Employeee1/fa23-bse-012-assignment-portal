import os
from datetime import datetime

from flask import Flask, redirect, render_template, request, url_for

from app.storage import SubmissionStore
from app.validation import REQUIRED_FIELDS, validate_submission


def create_app(data_file=None):
    app = Flask(__name__)
    store = SubmissionStore(data_file or os.path.join("data", "submissions.json"))
    app.config["STORE"] = store

    @app.route("/", methods=["GET", "POST"])
    def index():
        errors, form = [], {}
        if request.method == "POST":
            form = {f: request.form.get(f, "").strip() for f in REQUIRED_FIELDS}
            errors = validate_submission(form)
            if not errors:
                form["submitted_at"] = datetime.now().isoformat(timespec="seconds")
                store.save(form)
                return redirect(url_for("index", saved=1))
        status = 400 if errors else 200
        return render_template("index.html", errors=errors, form=form,
                               submissions=store.all(), saved=request.args.get("saved")), status

    return app


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000, debug=True)
