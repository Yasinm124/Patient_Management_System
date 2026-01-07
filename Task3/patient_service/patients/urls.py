from django.urls import path
from . import views

urlpatterns = [
    path("patients", views.patients_collection),        # NO slash
    path("patients/<str:pid>", views.patient_resource), # NO slash
]
