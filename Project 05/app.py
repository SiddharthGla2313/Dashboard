from flask import Flask, render_template, request, send_file
import pandas as pd
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

pending_file_path = None

@app.route("/", methods=["GET", "POST"])
def index():
    global pending_file_path

    summary = None
    pending_data = []

    if request.method == "POST":

        incoming_file = request.files["incoming"]
        testing_file = request.files["testing"]

        incoming_path = os.path.join(
            UPLOAD_FOLDER,
            incoming_file.filename
        )

        testing_path = os.path.join(
            UPLOAD_FOLDER,
            testing_file.filename
        )

        incoming_file.save(incoming_path)
        testing_file.save(testing_path)

        incoming_df = pd.read_excel(incoming_path)
        testing_df = pd.read_excel(testing_path)

        incoming_df.columns = incoming_df.columns.str.strip()
        testing_df.columns = testing_df.columns.str.strip()

        incoming_df["Heat Code"] = (
            incoming_df["Heat Code"]
            .astype(str)
            .str.strip()
        )

        testing_df["Heat Code"] = (
            testing_df["Heat Code"]
            .astype(str)
            .str.strip()
        )

        tested = incoming_df[
            incoming_df["Heat Code"].isin(
                testing_df["Heat Code"]
            )
        ]

        pending = incoming_df[
            ~incoming_df["Heat Code"].isin(
                testing_df["Heat Code"]
            )
        ]

        pending_file_path = os.path.join(
            UPLOAD_FOLDER,
            "pending_report.xlsx"
        )

        pending.to_excel(
            pending_file_path,
            index=False
        )

        summary = {
            "incoming": len(incoming_df),
            "tested": len(tested),
            "pending": len(pending)
        }

        pending_data = (
            pending.head(100)
            .to_dict(orient="records")
        )

    return render_template(
        "index.html",
        summary=summary,
        pending_data=pending_data
    )


@app.route("/download")
def download():

    global pending_file_path

    if pending_file_path:
        return send_file(
            pending_file_path,
            as_attachment=True
        )

    return "No file generated"


if __name__ == "__main__":
    app.run(debug=True)