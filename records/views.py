from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotAcceptable, PermissionDenied
from django.shortcuts import get_object_or_404
from .models import MedicalRecord
from .serializers import MedicalRecordSerializer, MedicalFileSerializer, FileCategorySerializer, FileTagSerializer
from .models import MedicalFile, FileCategory, FileTag
from core.models import Patient
from core.permissions import IsDoctor, IsPatient, CanAccessMedicalRecord
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response



class MedicalRecordListCreateView(ListCreateAPIView):
    serializer_class = MedicalRecordSerializer
    
    def get_permissions(self):
        if self.request.method == 'POST':
            return [IsAuthenticated(), IsDoctor()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user

        if user.role == 'PATIENT':
            return MedicalRecord.objects.filter(patient=user.patient_profile)
        elif user.role == 'DOCTOR':
            assigned_patients = user.doctor_profile.patients.all()
            return MedicalRecord.objects.filter(patient__in=assigned_patients)
        return MedicalRecord.objects.none()

    def perform_create(self, serializer):
        user = self.request.user 
        patient_id = serializer.validated_data.get('patient_id')
        
        try:
            patient = Patient.objects.get(user_id=patient_id)
        except Patient.DoesNotExist:
            raise NotAcceptable("Patient not found.")
            
        if patient not in user.doctor_profile.patients.all():
            raise PermissionDenied("You do not have permission to create records for this patient.")
            
        serializer.validated_data.pop('patient_id')
        serializer.save(doctor=user.doctor_profile, patient=patient)

class MedicalRecordDetailView(RetrieveUpdateDestroyAPIView):
    queryset = MedicalRecord.objects.all()
    serializer_class = MedicalRecordSerializer
    permission_classes = [IsAuthenticated, CanAccessMedicalRecord]

class MedicalFileListCreateView(ListCreateAPIView):
    serializer_class = MedicalFileSerializer
    
    def get_permissions(self):
        return [IsAuthenticated()]
    
    def get_queryset(self):
        user = self.request.user

        if user.role == 'PATIENT':
            return MedicalFile.objects.filter(patient=user.patient_profile)
        elif user.role == 'DOCTOR':
            assigned_patients = user.doctor_profile.patients.all()
            return MedicalFile.objects.filter(patient__in=assigned_patients)
        return MedicalFile.objects.none()

    def create(self, request, *args, **kwargs):
        try:
            patient_id = request.data.get('patient_id')
            description = request.data.get('description', 'Medical file')
            medical_record_id = request.data.get('medical_record_id')
            category_id = request.data.get('category_id')
            tag_ids = request.data.getlist('tag_ids') or []
            
            if not patient_id:
                return Response({'error': 'Patient ID required'}, status=400)
            
            try:
                patient = Patient.objects.get(user_id=patient_id)
            except Patient.DoesNotExist:
                return Response({'error': 'Patient not found'}, status=404)
            
            user = request.user
            if user.role == 'PATIENT':
                if patient.user != user:
                    raise PermissionDenied("You can only upload files for yourself.")
            elif user.role == 'DOCTOR':
                if patient not in user.doctor_profile.patients.all():
                    raise PermissionDenied("You do not have permission to upload files for this patient.")
            else:
                raise PermissionDenied("Only patients and doctors can upload files.")
            
            medical_record = None
            if medical_record_id:
                try:
                    medical_record = MedicalRecord.objects.get(id=medical_record_id, patient=patient)
                except MedicalRecord.DoesNotExist:
                    return Response({'error': 'Medical record not found'}, status=404)
            
            category = None
            if category_id:
                try:
                    category = FileCategory.objects.get(id=category_id)
                except FileCategory.DoesNotExist:
                    return Response({'error': 'Category not found'}, status=404)
            
            single_file = request.FILES.get('file')
            multiple_files = request.FILES.getlist('files')
            
            if single_file:
                medical_file = MedicalFile.objects.create(
                    patient=patient,
                    uploaded_by=user,
                    medical_record=medical_record,
                    category=category,
                    description=description,
                    file=single_file
                )
                if tag_ids:
                    tags = FileTag.objects.filter(id__in=tag_ids)
                    medical_file.tags.set(tags)
                
                serializer = self.get_serializer(medical_file)
                return Response(serializer.data, status=201)
                
            elif multiple_files:
                import uuid
                batch_id = str(uuid.uuid4())
                
                from .models import MedicalFileUploadBatch
                batch = MedicalFileUploadBatch.objects.create(
                    patient=patient,
                    uploaded_by=user,
                    batch_description=description,
                    batch_id=batch_id
                )
                
                uploaded_files = []
                for i, file in enumerate(multiple_files):
                    medical_file = MedicalFile.objects.create(
                        patient=patient,
                        uploaded_by=user,
                        medical_record=medical_record,
                        category=category,
                        description=f"{description} - File {i+1}",
                        file=file,
                        upload_batch=batch_id
                    )
                    if tag_ids:
                        tags = FileTag.objects.filter(id__in=tag_ids)
                        medical_file.tags.set(tags)
                    
                    uploaded_files.append(self.get_serializer(medical_file).data)
                
                return Response({
                    'message': f'Successfully uploaded {len(multiple_files)} files',
                    'batch_id': batch_id,
                    'files': uploaded_files
                }, status=201)
            
            else:
                return Response({'error': 'No files provided'}, status=400)
                
        except Exception as e:
            return Response({'error': str(e)}, status=400)

class FileCategoryListCreateView(ListCreateAPIView):
    queryset = FileCategory.objects.all()
    serializer_class = FileCategorySerializer
    permission_classes = [IsAuthenticated]

class FileTagListCreateView(ListCreateAPIView):
    queryset = FileTag.objects.all()
    serializer_class = FileTagSerializer
    permission_classes = [IsAuthenticated]

class MedicalFileDetailView(RetrieveUpdateDestroyAPIView):
    queryset = MedicalFile.objects.all()
    serializer_class = MedicalFileSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        
        if user.role == 'PATIENT':
            return MedicalFile.objects.filter(patient=user.patient_profile)
        elif user.role == 'DOCTOR':
            assigned_patients = user.doctor_profile.patients.all()
            return MedicalFile.objects.filter(patient__in=assigned_patients)
        return MedicalFile.objects.none()

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def secure_file_download(request, file_path):
    """Secure file download with access control"""
    try:
        if file_path.startswith('encrypted_files/'):
            search_path = file_path
        else:
            search_path = f'encrypted_files/{file_path}'
            
        medical_file = get_object_or_404(MedicalFile, file=search_path)
        
        user = request.user
        has_access = False
        
        if user.role == 'PATIENT' and medical_file.patient.user == user:
            has_access = True
        elif user.role == 'DOCTOR' and medical_file.patient in user.doctor_profile.patients.all():
            has_access = True
        
        if not has_access:
            raise PermissionDenied("You don't have permission to access this file.")
        
        file_content = medical_file.file.read()
        
        import mimetypes
        content_type, _ = mimetypes.guess_type(medical_file.file.name)
        if not content_type:
            content_type = 'application/octet-stream'
        
        from django.http import HttpResponse
        response = HttpResponse(file_content, content_type=content_type)
        
        if content_type.startswith('image/'):
            response['Content-Disposition'] = f'inline; filename="{medical_file.description}.{medical_file.file_type}"'
        else:
            response['Content-Disposition'] = f'attachment; filename="{medical_file.description}.{medical_file.file_type}"'
        
        return response
        
    except Exception as e:
        from rest_framework.response import Response
        return Response({'error': str(e)}, status=400)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def user_medical_files(request, user_id):
    """Get all medical files for a specific user"""
    try:
        try:
            target_patient = Patient.objects.get(user_id=user_id)
        except Patient.DoesNotExist:
            return Response({'error': 'Patient not found'}, status=404)
        
        user = request.user
        has_access = False
        
        if user.role == 'PATIENT' and target_patient.user == user:
            has_access = True
        elif user.role == 'DOCTOR' and target_patient in user.doctor_profile.patients.all():
            has_access = True
        elif user.role == 'HOSPITAL_ADMIN':
            has_access = True
        
        if not has_access:
            raise PermissionDenied("You don't have permission to view this patient's files.")
        
        files = MedicalFile.objects.filter(patient=target_patient).order_by('-uploaded_at')
        serializer = MedicalFileSerializer(files, many=True)
        
        return Response({
            'patient': {
                'id': target_patient.user.id,
                'email': target_patient.user.email,
                'name': f"{target_patient.user.first_name} {target_patient.user.last_name}".strip()
            },
            'files_count': files.count(),
            'files': serializer.data
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=400)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_medical_files(request):
    """Get current user's medical files"""
    user = request.user
    
    if user.role != 'PATIENT':
        return Response({'error': 'Only patients can access this endpoint'}, status=403)
    
    try:
        patient = user.patient_profile
        files = MedicalFile.objects.filter(patient=patient).order_by('-uploaded_at')
        serializer = MedicalFileSerializer(files, many=True)
        
        return Response({
            'files_count': files.count(),
            'files': serializer.data
        })
        
    except Exception as e:
        return Response({'error': str(e)}, status=400)
