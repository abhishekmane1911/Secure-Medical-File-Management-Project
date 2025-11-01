import uuid
from django.db import models
from django_cryptography.fields import encrypt
from accounts.models import User

class Hospital(models.Model):
    name = models.CharField(max_length=100)
    address = encrypt(models.TextField())
    contact_phone = encrypt(models.CharField(max_length=20))
    email = encrypt(models.EmailField())

    def __str__(self):
        return self.name

class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True, related_name='patient_profile')
    date_of_birth = encrypt(models.DateField())
    address = encrypt(models.TextField())
    phone_number = encrypt(models.CharField(max_length=20))
    blood_group = encrypt(models.CharField(max_length=5, blank=True))

    def __str__(self):

        return f"Patient: {self.user.username}"

class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True, related_name='doctor_profile')
    hospital = models.ForeignKey(Hospital, on_delete=models.SET_NULL, null=True, blank=True)
    specialty = models.CharField(max_length=100)
    license_number = encrypt(models.CharField(max_length=100))
    patients = models.ManyToManyField(Patient, blank=True, related_name='doctors')

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.license_number:
            for doctor in Doctor.objects.exclude(pk=self.pk):
                if doctor.license_number == self.license_number:
                    raise ValidationError({'license_number': 'A doctor with this license number already exists.'})

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Dr. {self.user.username} ({self.specialty})"