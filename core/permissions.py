from rest_framework.permissions import BasePermission

class IsDoctor(BasePermission):
    """
    Allows access only to 'DOCTOR' role.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'DOCTOR'

class IsPatient(BasePermission):
    """ Allows acces only to 'Patients' role"""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'PATIENT'



class CanAccessMedicalRecord(BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user

        if user.role == 'PATIENT':
            return obj.patient == user.patient_profile

        elif user.role == 'DOCTOR':
            return obj.patient in user.doctor_profile.patients.all()          
        return False