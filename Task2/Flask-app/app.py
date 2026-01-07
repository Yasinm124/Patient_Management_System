from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import requests
import os
from dotenv import load_dotenv

# -----------------------------
# App & Config
# -----------------------------
load_dotenv()

FHIR_SERVER_URL = os.getenv("FHIR_BASE_URL", "http://hapi.fhir.org/baseR4")

app = Flask(__name__)
CORS(app)  # Enable CORS for React frontend

FHIR_HEADERS = {
    "Content-Type": "application/fhir+json"
}

# -----------------------------
# Helper: Create FHIR Patient
# -----------------------------
def map_to_fhir_patient(payload):
    """
    Converts frontend JSON into FHIR R4 Patient format
    """
    patient = {
        "resourceType": "Patient",
        "active": True,
        "name": [{
            "use": "official",
            "family": payload.get("lastName", ""),
            "given": [payload.get("firstName", "")]
        }]
    }

    if payload.get("gender"):
        patient["gender"] = payload["gender"]

    if payload.get("birthDate"):
        patient["birthDate"] = payload["birthDate"]

    if payload.get("telecom"):
        patient["telecom"] = payload["telecom"]

    if payload.get("address"):
        patient["address"] = [payload["address"]]

    return patient


def forward_response(resp):
    """
    Standardizes response sent back to frontend
    """
    return Response(
        resp.text,
        status=resp.status_code,
        content_type="application/fhir+json"
    )

# -----------------------------
# CREATE Patient
# -----------------------------
@app.route("/api/patients", methods=["POST"])
def create_patient():
    payload = request.json or {}
    patient_resource = map_to_fhir_patient(payload)

    resp = requests.post(
        f"{FHIR_SERVER_URL}/Patient",
        json=patient_resource,
        headers=FHIR_HEADERS
    )

    return forward_response(resp)

# -----------------------------
# READ / SEARCH Patients
# -----------------------------
@app.route("/api/patients", methods=["GET"])
def fetch_patients():
    params = {}

    if request.args.get("name"):
        params["name"] = request.args.get("name")

    params["_count"] = request.args.get("_count", 20)

    resp = requests.get(
        f"{FHIR_SERVER_URL}/Patient",
        params=params
    )

    return forward_response(resp)

# -----------------------------
# READ Patient by ID
# -----------------------------
@app.route("/api/patients/<string:patient_id>", methods=["GET"])
def fetch_patient_by_id(patient_id):
    resp = requests.get(f"{FHIR_SERVER_URL}/Patient/{patient_id}")
    return forward_response(resp)

# -----------------------------
# UPDATE Patient
# -----------------------------
@app.route("/api/patients/<string:patient_id>", methods=["PUT"])
def update_patient(patient_id):
    payload = request.json or {}
    patient_resource = map_to_fhir_patient(payload)

    patient_resource["id"] = patient_id

    resp = requests.put(
        f"{FHIR_SERVER_URL}/Patient/{patient_id}",
        json=patient_resource,
        headers=FHIR_HEADERS
    )

    return forward_response(resp)

# -----------------------------
# DELETE Patient
# -----------------------------
@app.route("/api/patients/<string:patient_id>", methods=["DELETE"])
def remove_patient(patient_id):
    resp = requests.delete(f"{FHIR_SERVER_URL}/Patient/{patient_id}")
    return forward_response(resp)

# -----------------------------
# Health Check
# -----------------------------
@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "application": "FHIR Patient Service",
        "status": "Running"
    })

# -----------------------------
# Start Server
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True, port=5000)