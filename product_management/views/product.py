from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from rest_framework.response import Response
from django.utils.decorators import method_decorator
from django.db import transaction
from django.core.cache import cache


from utils import serilalizer_error_list, paginate
from product_management.swagger_doc import get_swagger_api_details
from product_management.models import Products
from product_management.serializer import ProductSerializer

from auth_module.models import User
from auth_module.custom_decorator import access_limited_to

class GetAllProducts(APIView):

    @swagger_auto_schema(**get_swagger_api_details("get_all_products"))
    def get(self, request):

        product_list = Products.objects.all().order_by("-id")

        if not request.user.is_distributer:
            product_list = Products.objects.all().order_by("-id")
            page, pagemator_meta_data = paginate(
                request,
                product_list,
                20
            )
            serialized_data = ProductSerializer(page, many=True).data

        else:
            serialized_data = ProductSerializer(product_list, many=True).data
            pagemator_meta_data = None

        return Response({

            "status": 200,
            "product_list": serialized_data,
            "pagination_meta_data": pagemator_meta_data
        })
@method_decorator(access_limited_to('ADMIN,IT'), name='dispatch') 
class productCreateDetailUpdateDelete(APIView):

    @swagger_auto_schema(**get_swagger_api_details("product_create_post"))
    def post(self, request):
        data = request.data.copy()  # Make a mutable copy
        
        # Handle multiple image files from request
        if 'images' in request.FILES:
            # If single image, convert to list
            images = request.FILES.getlist('images')
            data['images'] = images
        
        if not data.get('name'):
            return Response({
                "status": 400,
                "error": {"name": "Product name is required"}
            })
        
        if Products.objects.filter(name=data['name']).exists():
            return Response({
                "status": 400,
                "error": {"name": "Product with this name already exists"}
            })

        serializer = ProductSerializer(data=data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    product = serializer.save()
                    # Clear distributor cache when new product is created
                    cache.delete('distributor_products_list')
                    cache.delete('products_list')  # Also clear main products cache
                    
                    return Response({
                        "status": 200,
                        "message": "Product created successfully",
                        "product": serializer.data
                    })
            except Exception as e:
                return Response({
                    "status": 400,
                    "error": {"upload": str(e)}
                })
        else:
            return Response({
                "status": 400,
                "error": serilalizer_error_list(serializer.errors)
            })
        
    @swagger_auto_schema(**get_swagger_api_details("product_update_patch"))
    def patch(self, request):
        product_id = request.GET.get('pid')
        if not product_id:
            return Response({
                "status": 400,
                "error": {
                    "id": "Product ID is required to update product details."
                }
            })
        try:
            product = Products.objects.get(id=product_id)
        except Products.DoesNotExist:
            return Response({
                "status": 404,
                "error": {
                    "id": "Product with the given ID does not exist."
                }
            })
        
        data = request.data.copy()  # Make a mutable copy
        
        # Handle multiple image files from request for updates
        if 'images' in request.FILES:
            images = request.FILES.getlist('images')
            data['images'] = images
        
        serializer = ProductSerializer(instance=product, data=data, partial=True)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    updated_product = serializer.save()
                    # Clear caches when product is updated
                    cache.delete('distributor_products_list')
                    cache.delete('products_list')
                    
                    return Response({
                        "status": 200,
                        "message": "Product updated successfully",
                        "product": serializer.data
                    })
            except Exception as e:
                return Response({
                    "status": 400,
                    "error": {"upload": str(e)}
                })
        else:
            return Response({
                "status": 400,
                "error": serilalizer_error_list(serializer.errors)
            })
    
    @swagger_auto_schema(**get_swagger_api_details("product_delete"))
    def delete(self, request):
        product_id = request.GET.get('pid')
        if not product_id:
            return Response({
                "status": 400,
                "error": {
                    "id": "Product ID is required to delete product."
                }
            })
        try:
            product = Products.objects.get(id=product_id)
            product.delete()
            # Clear caches when product is deleted
            cache.delete('distributor_products_list')
            cache.delete('products_list')
            return Response({
                "status": 200,
                "message": "Product deleted successfully"
            })
        except Products.DoesNotExist:
            return Response({
                "status": 404,
                "error": {
                    "id": "Product with the given ID does not exist."
                }
            })
        
    @swagger_auto_schema(**get_swagger_api_details("product_details_get"))
    def get(self, request):
        product_id = request.query_params.get('pid')
        if not product_id:
            return Response({
                "status": 400,
                "error": {
                    "id": "Product ID is required to fetch product details."
                }
            })
        try:
            product = Products.objects.get(id=product_id)
            serializer = ProductSerializer(product)
            return Response({
                "status": 200,
                "product": serializer.data
            })
        except Products.DoesNotExist:
            return Response({
                "status": 400,
                "error": {
                    "id": "Product with the given ID does not exist."
                }
            })
        
@method_decorator(access_limited_to('ADMIN,IT,DISTRIBUTER'), name='dispatch') 
class JoiningProductList(APIView):
    
    def get(self, request):
        product_list = Products.objects.get_all_joining_packages().order_by("-id")
        serialized_data = ProductSerializer(product_list, many=True).data
        return Response({

            "status": 200,
            "product_list": serialized_data,
        })
    
def get_products_from_cache():
    cache_key = 'products_list'
    cached_products = cache.get(cache_key)
    if cached_products is not None:
        return cached_products
    product_list = Products.objects.all().order_by("-id")
    serialized_data = ProductSerializer(product_list, many=True).data
    cache.set(cache_key, serialized_data, 86400)
    return serialized_data

class GetProductsFromCache(APIView):
    def get(self, request):
        product_list = get_products_from_cache()
        return Response({
            "status": 200,
            "product_list": product_list
        })