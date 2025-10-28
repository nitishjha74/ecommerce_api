from django.urls import path
from . import views

app_name = 'website'


urlpatterns = [
    path('', views.IndexView.as_view(),name='home'),
    path('gallery/', views.GalleryView.as_view(), name='gallery'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('career/', views.CareerView.as_view(), name='career'),
    path('products/', views.ProductListView.as_view(), name='product_list'),
    path('contact/', views.ContactPOSTView.as_view(), name='contact'),
    path('distributer-list/', views.DistributerList.as_view(), name='distributer-list'),

    # api
    path('api/contact/', views.ContactList.as_view(), name='contact_list'),

    # gallery management
    path('api/manage/gallery', views.GalleryManagement.as_view()),

]
