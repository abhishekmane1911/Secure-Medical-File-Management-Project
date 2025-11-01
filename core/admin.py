from django.contrib import admin
from .models import Hospital, Patient, Doctor

class DoctorAdmin(admin.ModelAdmin):
    list_display = ['user', 'hospital', 'specialty']
    search_fields = ['specialty']  
    list_filter = ['hospital', 'specialty']  #

class PatientAdmin(admin.ModelAdmin):
    list_display = ['user']
    search_fields = []  

class HospitalAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name'] 

admin.site.register(Hospital, HospitalAdmin)
admin.site.register(Patient, PatientAdmin)
admin.site.register(Doctor, DoctorAdmin)
