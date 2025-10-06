from django.urls import path
from . import views

urlpatterns = [
    path('get_user_list', views.UserList.as_view()),
    path('invite_user', views.InviteUser.as_view()),
    path('detail_update_user/<str:pk>', views.UserDetailsUpdateView.as_view()),

    path('user_cache_search', views.UserCacheSearch.as_view(), name='user-cache-search'),

    # ----- password chnage -----
    path('user_change_password', views.UserChangePassword.as_view()),

    path('user_filter', views.UserFilter.as_view()),

    # profile management
    path('profile', views.ProfileManageMent.as_view()),

    #permission management
    path('permission/<str:uid>', views.PermissionList.as_view()),

    # 
    path('<str:pk>/details', views.UserDetailPageAPI.as_view()),
]