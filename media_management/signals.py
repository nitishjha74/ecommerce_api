from django.db.models.signals import post_save, pre_delete
from django.dispatch import receiver
from django.core.files.storage import default_storage
import os
from .models import MediaFiles


@receiver(post_save, sender=MediaFiles)
def update_media_metadata(sender, instance, created, **kwargs):
    """
    Update media metadata after saving a MediaFiles instance
    """
    if created and instance.file:
        # Additional metadata extraction can be added here
        # For example, EXIF data for images, duration for videos, etc.
        pass


@receiver(pre_delete, sender=MediaFiles)
def delete_media_file(sender, instance, **kwargs):
    """
    Delete the actual file when MediaFiles instance is deleted
    """
    if instance.file:
        # Delete the file from storage
        if default_storage.exists(instance.file.name):
            default_storage.delete(instance.file.name)
        
        # Also try to clean up empty directories
        try:
            file_path = instance.file.path
            directory = os.path.dirname(file_path)
            
            # Remove empty directories up the tree
            while directory and directory != default_storage.location:
                try:
                    os.rmdir(directory)
                    directory = os.path.dirname(directory)
                except OSError:
                    # Directory not empty or other error, stop
                    break
        except (AttributeError, OSError):
            # File path doesn't exist or other error
            pass
