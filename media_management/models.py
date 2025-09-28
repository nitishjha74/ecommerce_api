from django.db import models
from auth_module.models import User
from django.core.validators import FileExtensionValidator
from django.utils import timezone
from PIL import Image
import os
import mimetypes
from pathlib import Path


def media_upload_path(instance, filename):
    """Generate upload path based on date and media type"""
    now = timezone.now()
    year = now.year
    month = f"{now.month:02d}"
    
    # Get file extension and mime type
    file_extension = Path(filename).suffix.lower()
    mime_type = mimetypes.guess_type(filename)[0] or ''
    
    # Determine folder based on file type
    if mime_type.startswith('image/'):
        folder = 'images'
    elif mime_type.startswith('audio/'):
        folder = 'audio'
    elif mime_type in ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']:
        folder = 'documents'
    else:
        folder = 'others'
    
    return f'{folder}/{year}/{month}/{filename}' # media will be added at the first automatically


class MediaFiles(models.Model):
    """
    Main media files model for managing all media files like WordPress
    """
    
    # Media Types
    IMAGE = 'image'
    AUDIO = 'audio'
    DOCUMENT = 'document'
    OTHER = 'other'
    
    MEDIA_TYPE_CHOICES = [
        (IMAGE, 'Image'),
        (AUDIO, 'Audio'),
        (DOCUMENT, 'Document'),
        (OTHER, 'Other'),
    ]
    
    # File visibility options
    PUBLIC = 'public'
    PRIVATE = 'private'
    PROTECTED = 'protected'
    
    VISIBILITY_CHOICES = [
        (PUBLIC, 'Public'),
        (PRIVATE, 'Private'),
        (PROTECTED, 'Protected'),
    ]
    
    # Core fields
    title = models.CharField(max_length=255, help_text="Display title for the media file")
    original_filename = models.CharField(max_length=255, help_text="Original filename when uploaded")
    file = models.FileField(
        upload_to=media_upload_path,
        validators=[FileExtensionValidator(allowed_extensions=[
            # Images
            'jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp', 'svg', 'ico',
            # Audio
            'mp3', 'wav', 'flac', 'aac', 'ogg', 'wma',
            # Documents
            'pdf', 'doc', 'docx', 'xls', 'xlsx', 'ppt', 'pptx', 'txt', 'rtf',
            # Others
            'zip', 'rar', '7z', 'tar', 'gz'
        ])],
        help_text="Upload media file"
    )
    
    # Metadata
    mime_type = models.CharField(max_length=100, blank=True, help_text="MIME type of the file")
    file_size = models.BigIntegerField(default=0, help_text="File size in bytes")
    media_type = models.CharField(max_length=20, choices=MEDIA_TYPE_CHOICES, default=OTHER)
    
    # Image specific fields
    width = models.PositiveIntegerField(null=True, blank=True, help_text="Image width in pixels")
    height = models.PositiveIntegerField(null=True, blank=True, help_text="Image height in pixels")
    
    # SEO and accessibility
    alt_text = models.CharField(max_length=255, blank=True, help_text="Alt text for accessibility")
    description = models.TextField(blank=True, help_text="Detailed description of the media")
    caption = models.TextField(blank=True, help_text="Caption to display with media")
    
    # Permissions and visibility
    visibility = models.CharField(max_length=20, choices=VISIBILITY_CHOICES, default=PUBLIC)
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='uploaded_media')
    
    # Timestamps
    uploaded_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # SEO fields
    slug = models.SlugField(max_length=255, blank=True, help_text="SEO-friendly URL slug")
    
    # Usage tracking
    download_count = models.PositiveIntegerField(default=0, help_text="Number of times downloaded")
    view_count = models.PositiveIntegerField(default=0, help_text="Number of times viewed")
    
    class Meta:
        verbose_name = 'Media File'
        verbose_name_plural = 'Media Files'
        ordering = ['-uploaded_at']
        indexes = [
            models.Index(fields=['media_type']),
            models.Index(fields=['visibility']),
            models.Index(fields=['uploaded_by']),
            models.Index(fields=['uploaded_at']),
            models.Index(fields=['mime_type']),
        ]
    
    def __str__(self):
        return self.title or self.original_filename
    
    def save(self, *args, **kwargs):
        """Override save to populate metadata"""
        if self.file:
            # Set original filename if not set
            if not self.original_filename:
                self.original_filename = self.file.name
            
            # Set title if not set
            if not self.title:
                self.title = Path(self.original_filename).stem
            
            # Get file size
            if hasattr(self.file, 'size'):
                self.file_size = self.file.size
            
            # Get MIME type
            if not self.mime_type:
                self.mime_type = mimetypes.guess_type(self.file.name)[0] or ''
            
            # Determine media type
            if self.mime_type.startswith('image/'):
                self.media_type = self.IMAGE
                # Get image dimensions for images
                if hasattr(self.file, 'file'):
                    try:
                        with Image.open(self.file.file) as img:
                            self.width, self.height = img.size
                    except Exception:
                        pass
            elif self.mime_type.startswith('audio/'):
                self.media_type = self.AUDIO
            elif self.mime_type in ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']:
                self.media_type = self.DOCUMENT
            else:
                self.media_type = self.OTHER
        
        super().save(*args, **kwargs)
    
    def get_file_url(self):
        """Get the full URL to the file"""
        if self.file:
            return self.file.url
        return None
    
    def get_file_size_display(self):
        """Get human readable file size"""
        size = self.file_size
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def is_image(self):
        return self.media_type == self.IMAGE
    
    def is_audio(self):
        return self.media_type == self.AUDIO
    
    def is_document(self):
        return self.media_type == self.DOCUMENT