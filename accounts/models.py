import uuid
from django.db import models
from django.contrib.auth.models import AbstractUser
from django_cryptography.fields import encrypt

class User(AbstractUser):
    class Role(models.TextChoices):
            PATIENT = 'PATIENT', 'Patient'
            DOCTOR = 'DOCTOR', 'Doctor'
            HOSPITAL_ADMIN = 'HOSPITAL_ADMIN', 'Hospital Admin'

    email = encrypt(models.EmailField(unique=True))
    first_name = encrypt(models.CharField(max_length=150, blank=True))
    last_name = encrypt(models.CharField(max_length=150, blank=True))
    role = models.CharField(max_length=50, choices=Role.choices, default=Role.PATIENT)