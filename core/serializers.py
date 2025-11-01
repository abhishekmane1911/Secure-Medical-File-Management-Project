from .models import Hospital, Patient, Doctor
from rest_framework import serializers
from accounts.serializers import UserSerializer

class HospitalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Hospital
        fields = ('id', 'name', 'address', 'contact_phone', 'email')

class PatientSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    
    class Meta:
        model = Patient
        fields = ('user', 'date_of_birth', 'address', 'phone_number', 'blood_group')

class DoctorSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    hospital = HospitalSerializer(read_only=True)
    patients = PatientSerializer(many=True, read_only=True)
    
    class Meta:
        model = Doctor
        fields = ('user', 'hospital', 'specialty', 'license_number', 'patients')
        extra_kwargs = {
            'license_number': {'validators': []}
        }
    
    def validate_license_number(self, value):
        for doctor in Doctor.objects.all():
            if doctor.license_number == value:
                if self.instance is None or doctor.pk != self.instance.pk:
                    raise serializers.ValidationError("A doctor with this license number already exists.")
        return value