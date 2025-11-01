from django.db import models
from django_cryptography.fields import encrypt
from core.models import Patient, Doctor
from accounts.models import User
import os
from cryptography.fernet import Fernet
from django.core.files.storage import FileSystemStorage
from django.core.files.base import ContentFile
from django.conf import settings
from django.core.exceptions import ValidationError

def validate_file_size(file):
    """Validate file size - max 50MB for medical files"""
    max_size = 50 * 1024 * 1024  # 50MB in bytes
    if file.size > max_size:
        raise ValidationError(f'File size cannot exceed 50MB. Current size: {file.size / (1024*1024):.1f}MB')

def validate_file_type(file):
    """Validate file type - only allow medical-related file types"""
    allowed_extensions = [
        # Images
        '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp',
        # Documents
        '.pdf', '.doc', '.docx', '.txt', '.rtf',
        # Medical formats
        '.dcm', '.dicom',  # DICOM medical images
        '.hl7',           # HL7 medical data
        # Spreadsheets
        '.xls', '.xlsx', '.csv',
        # Archives (for multiple files)
        '.zip', '.rar'
    ]
    
    file_extension = os.path.splitext(file.name)[1].lower()
    
    if file_extension not in allowed_extensions:
        raise ValidationError(
            f'File type "{file_extension}" not allowed. '
            f'Allowed types: {", ".join(allowed_extensions)}'
        )

def validate_file_name(file):
    """Validate file name - prevent malicious names"""
    dangerous_chars = ['<', '>', ':', '"', '|', '?', '*', '\\', '/']
    
    for char in dangerous_chars:
        if char in file.name:
            raise ValidationError(f'File name contains invalid character: {char}')
    
    if len(file.name) > 255:
        raise ValidationError('File name too long (max 255 characters)')

class MedicalRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='medical_records')
    doctor = models.ForeignKey(Doctor, on_delete=models.SET_NULL, null=True, related_name='created_records')
    visit_date = encrypt(models.DateTimeField())
    diagnosis = encrypt(models.TextField())
    notes = encrypt(models.TextField(blank=True))
    prescription = encrypt(models.TextField(blank=True))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Record for {self.patient.user.username} - {self.created_at.strftime('%Y-%m-%d')}"

class EncryptedFileSystemStorage(FileSystemStorage):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        key = os.environ.get('FILE_ENCRYPTION_KEY', settings.FIELD_ENCRYPTION_KEY)
        if not key:
            raise ValueError("FILE_ENCRYPTION_KEY not found in environment or settings")
        
        if isinstance(key, str):
            key = key.encode()
        
        try:
            self.cipher = Fernet(key)
        except Exception as e:
            raise ValueError(f"Invalid encryption key: {str(e)}")
    
    def _save(self, name, content):
        try:
            content.seek(0)
            file_content = content.read()
            
            encrypted_content = self.cipher.encrypt(file_content)
            
            encrypted_file = ContentFile(encrypted_content)
            encrypted_file.name = name
            
            return super()._save(name, encrypted_file)
        except Exception as e:
            raise ValueError(f"File encryption failed: {str(e)}")
    
    def _open(self, name, mode='rb'):
        try:
            encrypted_file = super()._open(name, mode)
            encrypted_content = encrypted_file.read()
            
            decrypted_content = self.cipher.decrypt(encrypted_content)
            
            decrypted_file = ContentFile(decrypted_content)
            decrypted_file.name = name
            
            return decrypted_file
        except Exception as e:
            raise ValueError(f"File decryption failed: {str(e)}")
    
    def url(self, name):
        return f'/api/records/download/{name}/'

class FileCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.name

class FileTag(models.Model):
    name = models.CharField(max_length=50, unique=True)
    color = models.CharField(max_length=7, default='#007bff')
    
    def __str__(self):
        return self.name

class MedicalFile(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='medical_files')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    medical_record = models.ForeignKey('MedicalRecord', on_delete=models.SET_NULL, null=True, blank=True, related_name='attached_files')
    description = models.CharField(max_length=255)
    file = models.FileField(
        upload_to='encrypted_files/',
        storage=EncryptedFileSystemStorage(),
        validators=[validate_file_size, validate_file_type, validate_file_name]
    )
    category = models.ForeignKey(FileCategory, on_delete=models.SET_NULL, null=True, blank=True)
    tags = models.ManyToManyField(FileTag, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    file_size = models.PositiveIntegerField(null=True, blank=True)
    file_type = models.CharField(max_length=100, blank=True)
    upload_batch = models.CharField(max_length=100, blank=True)

    def save(self, *args, **kwargs):
        if self.file:
            self.file_size = self.file.size
            self.file_type = self.file.name.split('.')[-1] if '.' in self.file.name else ''
        super().save(*args, **kwargs)

    def __str__(self):
        return f"File: {self.description} for {self.patient.user.username}"

class MedicalFileUploadBatch(models.Model):
    """Groups multiple files uploaded together"""
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='file_batches')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    batch_description = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    batch_id = models.CharField(max_length=100, unique=True)
    
    def __str__(self):
        return f"Batch: {self.batch_description} ({self.files.count()} files)"
    
    @property
    def files(self):
        return MedicalFile.objects.filter(upload_batch=self.batch_id)