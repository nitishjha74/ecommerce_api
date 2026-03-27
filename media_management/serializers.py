from rest_framework import serializers
from .models import MediaFiles


class MediaFilesSerializer(serializers.ModelSerializer):    
    class Meta:
        model = MediaFiles
        fields = "__all__"


class MediaUploadSerializer(serializers.Serializer):
    """
    Serializer for media file upload
    """
    file = serializers.FileField()
    title = serializers.CharField(max_length=255, required=False, allow_blank=True)
    description = serializers.CharField(required=False, allow_blank=True)
    alt_text = serializers.CharField(max_length=255, required=False, allow_blank=True)
    caption = serializers.CharField(required=False, allow_blank=True)

class BulkOperationSerializer(serializers.Serializer):
    """
    Serializer for bulk operations on media files
    """
    media_ids = serializers.ListField(child=serializers.IntegerField())
