import os
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils.decorators import method_decorator


from .models import MediaFiles
from .serializers import MediaFilesSerializer
from auth_module.custom_decorator import access_limited_to

@method_decorator(access_limited_to('ADMIN,IT'), name='dispatch') 
class MediaListFilter(APIView):
    def get(self, request):
        media_list = MediaFiles.objects.all().order_by("-id")
        return Response({
            "status": 200,
            "media_list": MediaFilesSerializer(media_list, many=True).data,  # Added many=True
        })
@method_decorator(access_limited_to('ADMIN,IT'), name='dispatch') 
class UploadMedia(APIView):
    def post(self,request):
        """
        Handle media file upload
        """
        if 'file' not in request.FILES:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        file = request.FILES['file']
        
        # Create media file instance
        media_file = MediaFiles(
            file=file,
            uploaded_by=request.user,
            title=request.data.get('title', ''),
            description=request.data.get('description', ''),
            alt_text=request.data.get('alt_text', ''),
            visibility=request.data.get('visibility', MediaFiles.PUBLIC)
        )
        media_file.save()

        return Response({
            "status" : 200,
            "message":"New Media uploaded succesfully"
        })

@method_decorator(access_limited_to('ADMIN,IT'), name='dispatch')
class MediaDelete(APIView):
    model = MediaFiles

    def post(self, request):

        media_ids = request.data.get("media_list", [])
        print(media_ids)
        print(type(media_ids))
        queryset = MediaFiles.objects.filter(id__in=media_ids)
        
        # Delete actual files from filesystem before deleting database records
        for media_file in queryset:
            if media_file.file and os.path.exists(media_file.file.path):
                os.remove(media_file.file.path)

        queryset.delete()

        return Response({
            "status": 200,
            "media_list": "Media files deleted successfully",
        })