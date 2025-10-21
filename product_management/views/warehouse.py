
from rest_framework.views import APIView
from rest_framework.response import Response
from django.utils.decorators import method_decorator
from django.db import transaction


from utils import serilalizer_error_list, paginate


from auth_module.custom_decorator import access_limited_to

from product_management.models import WareHouse
from product_management.serializer import WareHouseSerializer

@method_decorator(access_limited_to("ADMIN,IT,DISTRIBUTER"), name='dispatch')
@method_decorator(transaction.atomic, name='dispatch')
class WareHousesManagement(APIView):
    model_class = WareHouse
    serializer_class = WareHouseSerializer

    def get(self, request):
        weare_house_list = self.model_class.objects.all().order_by("-id")
        page, pagemator_meta_data = paginate(
            request,
            weare_house_list,
            20
        )

        return Response({
            "status": 200,
            "weare_house_list": self.serializer_class(page, many=True).data,
            "count":len(weare_house_list),
            "pagination_meta_data": pagemator_meta_data,
            "pending_amt": sum(weare_house.total_pending_amt for weare_house in weare_house_list)
        })
    
    def post(self, request):
        serilalizer = self.serializer_class(data=request.data)

        if not serilalizer.is_valid():
            return Response({
                "status": 400,
                "message": "Invalid data",
                "errors": serilalizer_error_list(serilalizer.errors)
            }, status=400)
        
        serilalizer.save()
        return Response({
                "status": 200,
                "message": "Created",
            })
    
    def patch(self,request):
        """ suplier details """
        pk = request.GET.get("pk", None)
        if not pk:
            return Response({
                "status": 400,
                "message": "No primary key",
                "errors":[{
                    "pk": "NO pk found"
                }]
            }, status=400)
        
        weare_house = self.model_class.objects.get(id=pk)
        return Response({
            "weare_house":self.serializer_class(weare_house).data,
            "status":200
        })
    
    def put(self, request):
        """Update"""
        pk = request.GET.get("pk", None)
        if not pk:
            return Response({
                "status": 400,
                "message": "No primary key",
                "errors":[{
                    "pk": "NO pk found"
                }]
            }, status=400)
        
        weare_house = self.model_class.objects.get(id=pk)
        serilalizer = self.serializer_class(weare_house, data=request.data)

        if not serilalizer.is_valid():
            return Response({
                "status": 400,
                "message": "Invalid data",
                "errors": serilalizer_error_list(serilalizer.errors)
            }, status=400)
        
        serilalizer.save()
        return Response({
                "status": 200,
                "message": "Updated",
            })

