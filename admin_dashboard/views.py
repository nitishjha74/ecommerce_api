from rest_framework.response import Response
from rest_framework.views import APIView
from django.utils.decorators import method_decorator
from django.db.models import Count, Sum, Avg
from django.db.models.functions import Extract
from datetime import datetime, timedelta
from django.utils import timezone
from django.views.decorators.cache import cache_page

from auth_module.custom_decorator import access_limited_to
from auth_module.models import User
from order_module.models import Order
from website.models import ContactForm
from .constant import MONTH_MAPPING
from admin_dashboard.models import RoyaltyWallet, ComfortAwardWallet

@method_decorator(access_limited_to('ADMIN,IT'), name='dispatch') 
class AdminDashboardReportt(APIView):
    def get(self, request):
        try:
            # Get current year for monthly data
            current_year = datetime.now().year
            
            # Basic counts for dashboard cards
            # Count users by filtering out admin/staff roles
            total_users = User.objects.all().count()
            
            # Count distributers
            total_distributers = User.objects.filter(
                role__icontains='DISTRIBUTER'
            ).count()
            
            # Count all orders
            total_orders = Order.objects.all().count()
            
            # Count all contact form messages
            total_messages = ContactForm.objects.all().count()
            
            # Monthly orders data for the current year
            monthly_orders = (
                Order.objects
                .filter(order_date__year=current_year)
                .annotate(month=Extract('order_date', 'month'))
                .values('month')
                .annotate(order_count=Count('id'))
                .order_by('month')
            )

            temp_month_wise_sale_final_data = {}
            final_month_wise_sale_final_data = {}

            for order in monthly_orders:
                temp_month_wise_sale_final_data[f"{MONTH_MAPPING[order['month']]}"] = order['order_count']
            
            for key, value in MONTH_MAPPING.items():
                if value not in temp_month_wise_sale_final_data:
                    final_month_wise_sale_final_data[value] = 0
                else:
                    final_month_wise_sale_final_data[value] = temp_month_wise_sale_final_data[value]
            

            response = Response({
                "status": 200,
                "message": "Admin dashboard data retrieved successfully",
                "data": {
                    "stats": {
                        "total_users": total_users,
                        "total_distributers": total_distributers,
                        "total_orders": total_orders,
                        "total_messages": total_messages,
                        "royalty_wallet_amt": RoyaltyWallet.get_amt(),
                        "comfort_wallet_amt": ComfortAwardWallet.get_amt()
                    },
                    "monthly_orders": {
                        "data": final_month_wise_sale_final_data,
                        "year": current_year
                    }
                }
            })
            
            # Add cache control headers
            response["Cache-Control"] = "no-cache, no-store, must-revalidate, max-age=0"
            response["Pragma"] = "no-cache"
            response["Expires"] = "0"
            
            return response
            
        except Exception as e:
            print(e)
            return Response({
                "status": 500,
                "message": f"Error retrieving dashboard data: {str(e)}",
                "data": {
                    "stats": {
                        "total_users": 0,
                        "total_distributers": 0,
                        "total_orders": 0,
                        "total_messages": 0
                    },
                    "monthly_orders": {
                        "labels": ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 
                                 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'],
                        "data": [0] * 12,
                        "year": datetime.now().year
                    },
                    "additional_stats": {
                        "active_users": 0,
                        "total_users_all_roles": 0,
                        "orders_this_month": 0,
                        "joining_packages_distributed": 0,
                        "current_month": "Jan",
                        "current_year": datetime.now().year,
                    }
                }
            }, status=500)
