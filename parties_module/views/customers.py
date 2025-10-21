from django.shortcuts import render
from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from rest_framework.response import Response
from django.utils.decorators import method_decorator
from django.db import transaction
from decimal import Decimal
from django.db.models import Q

from utils import serilalizer_error_list, paginate


from auth_module.custom_decorator import access_limited_to

from parties_module.models import Customer
from parties_module.serializer import CustomerSerializer

@method_decorator(access_limited_to("ADMIN,IT,DISTRIBUTER"), name='dispatch')
@method_decorator(transaction.atomic, name='dispatch')
class CustomersManagement(APIView):
    model_class = Customer
    serializer_class = CustomerSerializer

    def get(self, request):
        customer_list = self.model_class.objects.all().order_by("-id")
        page, pagemator_meta_data = paginate(
            request,
            customer_list,
            20
        )

        return Response({
            "status": 200,
            "customer_list": self.serializer_class(page, many=True).data,
            "count":len(customer_list),
            "pagination_meta_data": pagemator_meta_data,
            "pending_amt": sum(customer.total_pending_amt for customer in customer_list)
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
        
        customer = self.model_class.objects.get(id=pk)
        return Response({
            "customer":self.serializer_class(customer).data,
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
        
        customer = self.model_class.objects.get(id=pk)
        serilalizer = self.serializer_class(customer, data=request.data)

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

