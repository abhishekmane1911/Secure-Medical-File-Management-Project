from django.urls import path, include
from . import views

urlpatterns = [
    path("records/", views.MedicalRecordListCreateView.as_view(), name="record-list-create"),
    path("records/<int:pk>/", views.MedicalRecordDetailView.as_view(), name="record-detail"),
    
    path("files/", views.MedicalFileListCreateView.as_view(), name="file-upload"),
    path("files/<int:pk>/", views.MedicalFileDetailView.as_view(), name="file-detail"),
    
    path("files/user/<int:user_id>/", views.user_medical_files, name="user-files"),
    path("files/my-files/", views.my_medical_files, name="my-files"),
    
    path("download/<path:file_path>/", views.secure_file_download, name="secure-download"),
    
    path("categories/", views.FileCategoryListCreateView.as_view(), name="file-categories"),
    path("tags/", views.FileTagListCreateView.as_view(), name="file-tags"),
]