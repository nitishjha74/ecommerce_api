from django.urls import path
from parties_module import views


urlpatterns = [
    path('supplier/manage/', views.SuppliersManagement.as_view()),
    path('customer/manage/', views.CustomersManagement.as_view()),

    
]