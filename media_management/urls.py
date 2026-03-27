from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

app_name = 'media_management'

urlpatterns = [
    # API endpoints
    path('media_list/', views.MediaListFilter.as_view()),
        
    # Upload endpoint
    path('upload/', views.UploadMedia.as_view(), name='upload_media'),
    
    # Bulk operations
    path('bulk-delete/', views.MediaDelete.as_view(), name='bulk_delete_media'),
]
