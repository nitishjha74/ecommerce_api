from rest_framework.views import APIView
from django.shortcuts import render
from rest_framework.response import Response
from django.utils.decorators import method_decorator
from django.views import View
from django.core.cache import cache
from django.utils.decorators import method_decorator

from website.models import Gallery
from website.serializer import GallerySerializer
from utils import serilalizer_error_list, paginate
from auth_module.custom_decorator import access_limited_to


app_name = 'website/'

@method_decorator(access_limited_to('ADMIN,IT'), name='dispatch') 
class GalleryManagement(APIView):

    def get(self, request):

        gallery_list = Gallery.objects.all().order_by("-id")

        page, pagemator_meta_data = paginate(
            request,
            gallery_list,
            20
        )

        serialized_data = GallerySerializer(page, many=True).data


        return Response({

            "status": 200,
            "gallery_list": serialized_data,
            "pagination_meta_data": pagemator_meta_data
        })
    
    def post(self, request):
        serializer = GallerySerializer(data = request.data)
        if not serializer.is_valid():
            return Response({
                "status": 400,
                "error": serilalizer_error_list(serializer.errors)
            })
        
        serializer.save()
        return Response({
            "status": 200,
            "message": "New Image has been added in gallery.",
        })
    
    def put(self, request):
        g_id = request.GET.get("g_id", None)
        if not g_id:
            return Response({
                "status": 400,
                "error": {"g_id": "Gallery Id required"}
            })
        gallery = Gallery.objects.get(id = g_id)

        serializer = GallerySerializer(data = request.data, instance = gallery, partial=True)
        if not serializer.is_valid():
            return Response({
                "status": 400,
                "error": serilalizer_error_list(serializer.errors)
            })
        
        serializer.save()
        return Response({
            "status": 200,
            "message": "New Image has been updated in gallery.",
        })
    
    def patch(self, request):
        """details api"""
        g_id = request.GET.get("g_id", None)
        if not g_id:
            return Response({
                "status": 400,
                "error": {"g_id": "Gallery Id required"}
            })
        gallery = Gallery.objects.get(id = g_id)

        serialized_data = GallerySerializer(gallery).data


        return Response({

            "status": 200,
            "gallery": serialized_data,
        })


    
    def delete(self, request):
        g_id = request.GET.get("g_id", None)
        if not g_id:
            return Response({
                "status": 400,
                "error": {"g_id": "Gallery Id required"}
            })
        Gallery.objects.get(id = g_id).delete()
        return Response({
            "status": 200,
            "message": "Gallery image has been deleted successfully.",
        })

  
class GalleryView(View):
    template = app_name + 'gallery.html'

    def get(self, request):
        
        context = cache.get('gallery_page_cache_key')
        if not context:
            gallery_list = Gallery.objects.all().order_by("-id")[:12]
            context = {
                "gallery_list": gallery_list
            }
            cache.set('gallery_page_cache_key', context, 60 * 60 * 24)
        return render(request, self.template, context)