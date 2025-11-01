from django.contrib import admin

from django.contrib import admin
from .models import MedicalRecord, MedicalFile

admin.site.register(MedicalRecord)
admin.site.register(MedicalFile)

