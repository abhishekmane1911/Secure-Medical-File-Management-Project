from .models import MedicalRecord, MedicalFile, FileCategory, FileTag
from rest_framework import serializers
from core.serializers import PatientSerializer, DoctorSerializer
from accounts.serializers import UserSerializer

class FileCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FileCategory
        fields = ('id', 'name', 'description')

class FileTagSerializer(serializers.ModelSerializer):
    class Meta:
        model = FileTag
        fields = ('id', 'name', 'color')

class MedicalRecordSerializer(serializers.ModelSerializer):
    patient = PatientSerializer(read_only=True)
    doctor = DoctorSerializer(read_only=True)
    patient_id = serializers.IntegerField(write_only=True, required=False)
    attached_files = serializers.SerializerMethodField()
    
    class Meta:
        model = MedicalRecord
        fields = ('id', 'patient', 'doctor', 'patient_id', 'visit_date', 'diagnosis', 'notes', 'prescription', 'created_at', 'updated_at', 'attached_files')
    
    def get_attached_files(self, obj):
        files = obj.attached_files.all()
        return MedicalFileSerializer(files, many=True, context=self.context).data

class MedicalFileSerializer(serializers.ModelSerializer):
    patient = PatientSerializer(read_only=True)
    uploaded_by = UserSerializer(read_only=True)
    category = FileCategorySerializer(read_only=True)
    tags = FileTagSerializer(many=True, read_only=True)
    patient_id = serializers.IntegerField(write_only=True, required=False)
    medical_record_id = serializers.IntegerField(write_only=True, required=False)
    category_id = serializers.IntegerField(write_only=True, required=False)
    tag_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)
    file_url = serializers.SerializerMethodField()
    
    class Meta:
        model = MedicalFile
        fields = ('id', 'patient', 'uploaded_by', 'medical_record', 'category', 'tags', 'patient_id', 'medical_record_id', 'category_id', 'tag_ids', 'description', 'uploaded_at', 'file', 'file_url', 'file_size', 'file_type')
    
    def get_file_url(self, obj):
        if obj.file:
            return obj.file.url
        return None