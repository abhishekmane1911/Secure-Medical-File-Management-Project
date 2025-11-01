from .models import MedicalRecord, MedicalFile
from rest_framework import serializers
from core.serializers import PatientSerializer, DoctorSerializer
from accounts.serializers import UserSerializer

class MedicalRecordSerializer(serializers.ModelSerializer):
    patient = PatientSerializer(read_only=True)
    doctor = DoctorSerializer(read_only=True)
    patient_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = MedicalRecord
        fields = ('id', 'patient', 'doctor', 'patient_id', 'visit_date', 'diagnosis', 'notes', 'prescription', 'created_at', 'updated_at')

class MedicalFileSerializer(serializers.ModelSerializer):
    patient = PatientSerializer(read_only=True)
    uploaded_by = UserSerializer(read_only=True)
    patient_id = serializers.IntegerField(write_only=True, required=False)
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = MedicalFile
        fields = ('id', 'patient', 'uploaded_by', 'patient_id', 'description', 'uploaded_at', 'file', 'file_url', 'file_size', 'file_type')
    
    def get_file_url(self, obj):
        if obj.file:
            return obj.file.url
        return None