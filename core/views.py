from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Hospital, Patient, Doctor
from .serializers import HospitalSerializer, PatientSerializer, DoctorSerializer
from accounts.models import User
from .permissions import CanAccessMedicalRecord, IsDoctor, IsPatient


class HospitalListCreateView(generics.ListCreateAPIView):
    queryset = Hospital.objects.all()
    serializer_class = HospitalSerializer
    # permission_classes = []
    def get_permissions(self):

        if self.request.method == 'POST':
            return [IsAuthenticated(), IsDoctor()]
        return []

class HospitalDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Hospital.objects.all()
    serializer_class = HospitalSerializer
    permission_classes = [IsAuthenticated]

class PatientListCreateView(generics.ListCreateAPIView):
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    permission_classes = [IsDoctor]

    def perform_create(self, serializer):
        user_id = self.request.data.get('user_id')
        user = get_object_or_404(User, id=user_id, role='PATIENT')
        serializer.save(user=user)

class PatientDetailView(generics.RetrieveUpdateDestroyAPIView):
    
    queryset = Patient.objects.all()
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated, IsDoctor]

class DoctorListCreateView(generics.ListCreateAPIView):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        user_id = self.request.data.get('user_id')
        hospital_id = self.request.data.get('hospital_id')
        user = get_object_or_404(User, id=user_id, role='DOCTOR')
        hospital = get_object_or_404(Hospital, id=hospital_id) if hospital_id else None
        serializer.save(user=user, hospital=hospital)

class DoctorDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def assign_patient_to_doctor(request):
    doctor_id = request.data.get('doctor_id')
    patient_id = request.data.get('patient_id')
    
    doctor = get_object_or_404(Doctor, user_id=doctor_id)
    patient = get_object_or_404(Patient, user_id=patient_id)
    
    doctor.patients.add(patient)
    
    return Response({
        'message': 'Patient assigned to doctor successfully',
        'doctor': DoctorSerializer(doctor).data
    })

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def remove_patient_from_doctor(request):
    doctor_id = request.data.get('doctor_id')
    patient_id = request.data.get('patient_id')
    
    doctor = get_object_or_404(Doctor, user_id=doctor_id)
    patient = get_object_or_404(Patient, user_id=patient_id)
    
    doctor.patients.remove(patient)
    
    return Response({
        'message': 'Patient removed from doctor successfully',
        'doctor': DoctorSerializer(doctor).data
    })

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def doctor_patients(request, doctor_id):
    doctor = get_object_or_404(Doctor, user_id=doctor_id)
    patients = doctor.patients.all()
    serializer = PatientSerializer(patients, many=True)
    return Response(serializer.data)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def patient_doctors(request, patient_id):
    patient = get_object_or_404(Patient, user_id=patient_id)
    doctors = patient.doctors.all()
    serializer = DoctorSerializer(doctors, many=True)
    return Response(serializer.data)