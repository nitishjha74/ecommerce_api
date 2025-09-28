import os
import uuid
from django.conf import settings
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from typing import List, Dict, Union


def handle_file_upload(files: Union[List, object], allowed_extensions: List[str] = None, max_file_size: int = None, max_files: int = None) -> Dict:
    """
    Handle file upload with validation for size and file extensions.
    
    Args:
        files: Single file or list of files to upload
        allowed_extensions: List of allowed file extensions (default: ['jpg', 'jpeg', 'png', 'pdf'])
        max_file_size: Maximum file size in bytes (default: 200KB)
        max_files: Maximum number of files allowed (default: no limit)
        
    Returns:
        Dict: {
            "success": True/False,
            "urls": [url1, url2, ...],
            "error": "error message if any"
        }
    """
    # Set default values if not provided
    if allowed_extensions is None:
        allowed_extensions = ['jpg', 'jpeg', 'png', 'pdf']
    if max_file_size is None:
        max_file_size = 200 * 1024  # 200KB in bytes
    
    # Convert extensions to lowercase for comparison
    ALLOWED_EXTENSIONS = [ext.lower() for ext in allowed_extensions]
    MAX_FILE_SIZE = max_file_size
    
    # Convert single file to list for uniform processing
    if not isinstance(files, list):
        files = [files] if files else []
    
    # Check maximum number of files
    if max_files and len(files) > max_files:
        return {
            "success": False,
            "urls": [],
            "error": f"Too many files. Maximum allowed: {max_files}, provided: {len(files)}"
        }
    
    # Validation checks
    if not files:
        return {
            "success": False,
            "urls": [],
            "error": "No files provided"
        }
    
    uploaded_urls = []
    errors = []
    
    for file in files:
        try:
            # Check if file exists
            if not hasattr(file, 'name') or not file.name:
                errors.append("Invalid file object")
                continue
            
            # Check file size
            if hasattr(file, 'size') and file.size > MAX_FILE_SIZE:
                errors.append(f"File '{file.name}' exceeds 200KB size limit ({file.size} bytes)")
                continue
            
            # Check file extension
            file_extension = file.name.split('.')[-1].lower()
            if file_extension not in ALLOWED_EXTENSIONS:
                errors.append(f"File '{file.name}' has unsupported extension. Allowed: {', '.join(ALLOWED_EXTENSIONS)}")
                continue
            
            # Generate unique filename
            unique_filename = f"{uuid.uuid4().hex}_{file.name}"
            
            # Create upload directory path (you can customize this)
            upload_path = os.path.join('uploads', unique_filename)
            
            # Save file
            file_path = default_storage.save(upload_path, ContentFile(file.read()))
            
            # Generate URL
            if hasattr(settings, 'MEDIA_URL') and settings.MEDIA_URL:
                file_url = f"{settings.MEDIA_URL}{file_path}"
            else:
                file_url = f"/media/{file_path}"
            
            uploaded_urls.append(file_url)
            
        except Exception as e:
            errors.append(f"Error uploading file '{getattr(file, 'name', 'unknown')}': {str(e)}")
    
    # Determine success status
    success = len(uploaded_urls) > 0 and len(errors) == 0
    
    # Prepare response
    response = {
        "success": success,
        "urls": uploaded_urls,
    }
    
    # Add error message if there are errors
    if errors:
        response["error"] = "; ".join(errors)
    
    return response


# USAGE EXAMPLES
"""
Below are various usage examples for the handle_file_upload function:

1. Basic Usage with Default Settings (200KB, jpg/jpeg/png/pdf):
   
   from utils.media_upload import handle_file_upload
   
   # Single file upload
   result = handle_file_upload(request.FILES['file'])
   
   # Multiple files upload
   result = handle_file_upload(request.FILES.getlist('files'))

2. Custom File Size and Extensions:
   
   # Allow only images with 1MB limit
   result = handle_file_upload(
       files=request.FILES.getlist('images'),
       allowed_extensions=['jpg', 'jpeg', 'png', 'gif'],
       max_file_size=1024 * 1024,  # 1MB
       max_files=5
   )
   
   # Allow documents with 5MB limit
   result = handle_file_upload(
       files=request.FILES.getlist('documents'),
       allowed_extensions=['pdf', 'doc', 'docx', 'txt'],
       max_file_size=5 * 1024 * 1024,  # 5MB
       max_files=3
   )

3. Django View Examples:
   
   from django.http import JsonResponse
   from django.views.decorators.csrf import csrf_exempt
   from utils.media_upload import handle_file_upload
   
   @csrf_exempt
   def upload_profile_images(request):
       if request.method == 'POST':
           files = request.FILES.getlist('profile_images')
           
           result = handle_file_upload(
               files=files,
               allowed_extensions=['jpg', 'jpeg', 'png'],
               max_file_size=300 * 1024,  # 300KB
               max_files=3
           ) 
           
           return JsonResponse(result)
   
   @csrf_exempt
   def upload_documents(request):
       if request.method == 'POST':
           files = request.FILES.getlist('documents')
           
           result = handle_file_upload(
               files=files,
               allowed_extensions=['pdf', 'doc', 'docx'],
               max_file_size=2 * 1024 * 1024,  # 2MB
               max_files=10
           )
           
           return JsonResponse(result)

4. Response Format Examples:
   
   # Success response:
   {
       "success": True,
       "urls": [
           "/media/uploads/abc123_document.pdf",
           "/media/uploads/def456_image.jpg"
       ]
   }
   
   # Error response:
   {
       "success": False,
       "urls": [],
       "error": "File 'large_file.jpg' exceeds 200KB size limit (456789 bytes); File 'document.txt' has unsupported extension. Allowed: jpg, jpeg, png, pdf"
   }
   
   # Partial success (some files uploaded, some failed):
   {
       "success": False,
       "urls": ["/media/uploads/abc123_valid_image.jpg"],
       "error": "File 'invalid_file.txt' has unsupported extension. Allowed: jpg, jpeg, png, pdf"
   }
"""
