import json
import requests
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

FHIR_BASE = "http://hapi.fhir.org/baseR4/Patient"
FHIR_HEADERS = {"Content-Type": "application/fhir+json"}


def build_fhir_patient(data, pid=None):
    patient = {
        "resourceType": "Patient",
        "active": True,
        "name": [{
            "use": "official",
            "family": data.get("lastName", ""),
            "given": [data.get("firstName", "")]
        }]
    }

    if pid:
        patient["id"] = pid
    if data.get("gender"):
        patient["gender"] = data["gender"]
    if data.get("birthDate"):
        patient["birthDate"] = data["birthDate"]

    return patient


@csrf_exempt
def patients_collection(request):

    # ---------- CREATE PATIENT ----------
    if request.method == "POST":

        if not request.body:
            return JsonResponse(
                {"error": "Request body is empty"},
                status=400
            )

        data = json.loads(request.body)

        if not data.get("firstName") or not data.get("lastName"):
            return JsonResponse(
                {"error": "firstName and lastName are required"},
                status=400
            )

        patient = build_fhir_patient(data)

        resp = requests.post(
            FHIR_BASE,
            json=patient,
            headers=FHIR_HEADERS
        )

        return JsonResponse(resp.json(), safe=False, status=201)

    # ---------- LIST PATIENTS ----------
    if request.method == "GET":
        resp = requests.get(FHIR_BASE, params=request.GET)
        return JsonResponse(resp.json(), safe=False)

    return JsonResponse(
        {"error": "Method not allowed"},
        status=405
    )


@csrf_exempt
def patient_resource(request, pid):

    # ---------- CHECK IF PATIENT EXISTS ----------
    check = requests.get(f"{FHIR_BASE}/{pid}")
    if check.status_code == 404:
        return JsonResponse(
            {"error": "Patient not found"},
            status=404
        )

    # ---------- GET BY ID ----------
    if request.method == "GET":
        return JsonResponse(check.json(), safe=False)

    # ---------- UPDATE ----------
    if request.method == "PUT":
        if not request.body:
            return JsonResponse(
                {"error": "Request body is empty"},
                status=400
            )

        data = json.loads(request.body)

        patient = build_fhir_patient(data, pid)

        resp = requests.put(
            f"{FHIR_BASE}/{pid}",
            json=patient,
            headers=FHIR_HEADERS
        )

        return JsonResponse(resp.json(), safe=False)

    # ---------- DELETE ----------
    if request.method == "DELETE":
        requests.delete(f"{FHIR_BASE}/{pid}")
        return JsonResponse(
            {"message": "Patient deleted successfully"},
            status=200
        )

    return JsonResponse(
        {"error": "Method not allowed"},
        status=405
    )
