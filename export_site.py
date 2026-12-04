import json
import shutil

import joblib
from flask import render_template

from app import GROUPS, app, expected_columns, lr_heart_path, project_dir


def export_site():
    docs_dir = project_dir / "docs"
    static_dir = docs_dir / "static"
    static_dir.mkdir(parents=True, exist_ok=True)

    artifact = joblib.load(lr_heart_path)
    model = artifact["model"]
    model_data = {
        "weights": dict(zip(expected_columns, model.coef_[0].tolist(), strict=True)),
        "intercept": float(model.intercept_[0]),
        "zeroReplacements": artifact["zero_replacements"],
    }

    with app.test_request_context():
        html = render_template(
            "index.html",
            groups=GROUPS,
            browser_prediction=True,
            url_for=lambda endpoint, filename: f"./{endpoint}/{filename}",
        )
    html = "\n".join(line.rstrip() for line in html.splitlines() if line.strip())
    (docs_dir / "index.html").write_text(html + "\n", encoding="utf-8")
    (docs_dir / ".nojekyll").touch()
    (static_dir / "model.js").write_text(
        f"const browserModel = {json.dumps(model_data, indent=2, allow_nan=False)};\n",
        encoding="utf-8",
    )
    for filename in ("app.js", "style.css", "predict.js"):
        shutil.copyfile(project_dir / "static" / filename, static_dir / filename)


if __name__ == "__main__":
    export_site()
