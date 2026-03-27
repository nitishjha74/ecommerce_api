from django.contrib import admin
from django.utils.html import format_html
from .models import MediaFiles


@admin.register(MediaFiles)
class MediaFilesAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'media_type', 'file_preview', 'file_size_display', 
        'uploaded_by', 'visibility', 'uploaded_at', 'download_count'
    ]
    list_filter = ['media_type', 'visibility', 'uploaded_at']
    search_fields = ['title', 'original_filename', 'description', 'alt_text']
    readonly_fields = [
        'original_filename', 'mime_type', 'file_size', 'width', 'height', 
        'uploaded_at', 'updated_at', 'download_count', 'view_count', 'file_preview'
    ]
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('title', 'file', 'file_preview', 'original_filename', 'description')
        }),
        ('Media Details', {
            'fields': ('media_type', 'mime_type', 'file_size', 'width', 'height')
        }),
        ('SEO & Accessibility', {
            'fields': ('alt_text', 'caption', 'slug'),
            'classes': ('collapse',)
        }),
        ('Settings', {
            'fields': ('visibility',),
        }),
        ('Statistics', {
            'fields': ('download_count', 'view_count'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('uploaded_by', 'uploaded_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def file_preview(self, obj):
        if obj.file:
            if obj.is_image():
                return format_html(
                    '<img src="{}" style="max-width: 150px; max-height: 150px;" />',
                    obj.file.url
                )
            elif obj.is_audio():
                return format_html(
                    '<audio controls><source src="{}" type="{}"></audio>',
                    obj.file.url, obj.mime_type
                )
            else:
                return format_html(
                    '<a href="{}" target="_blank">📄 {}</a>',
                    obj.file.url, obj.original_filename
                )
        return "No file"
    file_preview.short_description = 'Preview'
    
    def file_size_display(self, obj):
        return obj.get_file_size_display()
    file_size_display.short_description = 'File Size'
    
    def save_model(self, request, obj, form, change):
        if not change:  # If creating new object
            obj.uploaded_by = request.user
        super().save_model(request, obj, form, change)
