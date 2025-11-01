from django.urls import path
from . import views

urlpatterns = [
    path('hospitals/', views.HospitalListCreateView.as_view(), name='hospital-list-create'),
    path('hospitals/<int:pk>/', views.HospitalDetailView.as_view(), name='hospital-detail'),
    
    path('patients/', views.PatientListCreateView.as_view(), name='patient-list-create'),
    path('patients/<int:pk>/', views.PatientDetailView.as_view(), name='patient-detail'),
    
    path('doctors/', views.DoctorListCreateView.as_view(), name='doctor-list-create'),
    path('doctors/<int:pk>/', views.DoctorDetailView.as_view(), name='doctor-detail'),
    
    path('assign-patient/', views.assign_patient_to_doctor, name='assign-patient'),
    path('remove-patient/', views.remove_patient_from_doctor, name='remove-patient'),
    
    path('doctor/<int:doctor_id>/patients/', views.doctor_patients, name='doctor-patients'),
    path('patient/<int:patient_id>/doctors/', views.patient_doctors, name='patient-doctors'),
]