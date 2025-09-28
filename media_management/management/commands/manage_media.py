from django.core.management.base import BaseCommand
from django.core.files.storage import default_storage
from media_management.models import MediaFiles
import os
import mimetypes
from pathlib import Path


class Command(BaseCommand):
    help = 'Clean up orphaned media files and update metadata for existing files'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clean-orphaned',
            action='store_true',
            help='Remove files from storage that are not referenced in the database',
        )
        parser.add_argument(
            '--update-metadata',
            action='store_true',
            help='Update missing metadata for existing media files',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Show what would be done without making changes',
        )

    def handle(self, *args, **options):
        if options['clean_orphaned']:
            self.clean_orphaned_files(options['dry_run'])
        
        if options['update_metadata']:
            self.update_media_metadata(options['dry_run'])

    def clean_orphaned_files(self, dry_run=False):
        """Remove files from storage that are not referenced in the database"""
        self.stdout.write('Scanning for orphaned files...')
        
        # Get all file paths from database
        db_files = set(MediaFiles.objects.values_list('file', flat=True))
        db_files = {f for f in db_files if f}  # Remove empty values
        
        orphaned_files = []
        
        # Walk through media directory
        media_root = default_storage.location + '/media'
        if os.path.exists(media_root):
            for root, dirs, files in os.walk(media_root):
                for file in files:
                    file_path = os.path.join(root, file)
                    # Get relative path from media root
                    relative_path = os.path.relpath(file_path, default_storage.location)
                    
                    if relative_path not in db_files:
                        orphaned_files.append(file_path)
        
        if orphaned_files:
            self.stdout.write(f'Found {len(orphaned_files)} orphaned files:')
            for file_path in orphaned_files:
                self.stdout.write(f'  - {file_path}')
                if not dry_run:
                    try:
                        os.remove(file_path)
                        self.stdout.write(f'    Deleted: {file_path}')
                    except OSError as e:
                        self.stdout.write(f'    Error deleting {file_path}: {e}')
        else:
            self.stdout.write('No orphaned files found.')

    def update_media_metadata(self, dry_run=False):
        """Update missing metadata for existing media files"""
        self.stdout.write('Updating media metadata...')
        
        media_files = MediaFiles.objects.all()
        updated_count = 0
        
        for media_file in media_files:
            updated = False
            
            if media_file.file:
                # Update MIME type if missing
                if not media_file.mime_type:
                    media_file.mime_type = mimetypes.guess_type(media_file.file.name)[0] or ''
                    updated = True
                
                # Update file size if missing or zero
                if not media_file.file_size and hasattr(media_file.file, 'size'):
                    media_file.file_size = media_file.file.size
                    updated = True
                
                # Update original filename if missing
                if not media_file.original_filename:
                    media_file.original_filename = Path(media_file.file.name).name
                    updated = True
                
                # Update title if missing
                if not media_file.title:
                    media_file.title = Path(media_file.original_filename or media_file.file.name).stem
                    updated = True
                
                # Update media type based on MIME type
                if media_file.mime_type:
                    if media_file.mime_type.startswith('image/'):
                        new_type = MediaFiles.IMAGE
                    elif media_file.mime_type.startswith('video/'):
                        new_type = MediaFiles.VIDEO
                    elif media_file.mime_type.startswith('audio/'):
                        new_type = MediaFiles.AUDIO
                    elif media_file.mime_type in ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document']:
                        new_type = MediaFiles.DOCUMENT
                    else:
                        new_type = MediaFiles.OTHER
                    
                    if media_file.media_type != new_type:
                        media_file.media_type = new_type
                        updated = True
                
                # Update image dimensions if missing and is an image
                if media_file.is_image() and not media_file.width and hasattr(media_file.file, 'file'):
                    try:
                        from PIL import Image
                        with Image.open(media_file.file.file) as img:
                            media_file.width, media_file.height = img.size
                            updated = True
                    except Exception as e:
                        self.stdout.write(f'Could not get dimensions for {media_file.title}: {e}')
            
            if updated:
                self.stdout.write(f'Updating metadata for: {media_file.title}')
                if not dry_run:
                    media_file.save()
                updated_count += 1
        
        self.stdout.write(f'Updated metadata for {updated_count} files.')
