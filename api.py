from flask import Flask, request, jsonify
import json
import os
from simulation import run_simulation

app = Flask(__name__)
DATA_FILE = "data/projects.json"

def load_projects():
    if not os.path.exists(DATA_FILE):
        return {"projects": [], "next_id": 1}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_projects(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@app.route("/api/projects", methods=["GET"])
def get_projects():
    return jsonify(load_projects()["projects"])

@app.route("/api/simulate", methods=["POST"])
def simulate():
    req = request.json
    params = req["params"]
    df = run_simulation(
        N=params["population"],
        I0=params.get("I0", 1),
        R0=params.get("R0", 0),
        beta=params["beta"],
        gamma=params["gamma"],
        days=params.get("days", 160)
    )
    # حفظ النتيجة
    proj_id = req.get("project_id", 1)
    csv_name = f"sir_result_{proj_id}.csv"
    df.to_csv(f"data/{csv_name}", index=False)

    # تحديث المشروع
    data = load_projects()
    for p in data["projects"]:
        if p["id"] == proj_id:
            p["status"] = "completed"
            p["result_csv"] = csv_name
            break
    save_projects(data)

    return jsonify({"status": "completed", "csv": csv_name})

if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)
    app.run(port=5000)