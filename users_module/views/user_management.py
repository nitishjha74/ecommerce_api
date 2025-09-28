from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from rest_framework.response import Response
from django.utils.decorators import method_decorator
from django.db import transaction
from decimal import Decimal
from django.contrib.auth.hashers import make_password, check_password
from rest_framework.authtoken.models import Token

from utils import serilalizer_error_list, paginate
from .. swagger_doc import get_swagger_api_details
from ..controller import UserController
from users_module.serializers import (
    UserListSerializer, 
    UserCreateSerializer,
    InviteUserSerializer,
    UserUpdateSerializer,
    PasswordChangeSerializer
)

from auth_module.models import User
from auth_module.custom_decorator import access_limited_to
from ..constants import JOINING_COMISSION, ACHIVER_LEVELS
from auth_module.serilaizer import UserSerializer
from utils import add_user_to_cache, cache_user_seaerch, parse_query_filter_string

class UserList(APIView):
    """
    userList
    filter
    """

    @swagger_auto_schema(**get_swagger_api_details("user_filter_get"))
    def get(self, request):
        raw_query_string = request.GET.get("raw_query_string", None)

        uc = UserController()
        query_dict = {k: v for k, v in request.GET.dict().items() if k != 'page'}
        
        if raw_query_string is None:
            user_list = uc.user_list_filter(request, query_dict)
        else:
            query_dict_data = parse_query_filter_string(raw_query_string)
            print(query_dict_data)
            user_list_find = User.objects.filter(**query_dict_data).order_by("id")
            user_list = {"error": False, "user_list": user_list_find, "message":""}

        if not user_list['error']:
            page, pagemator_meta_data = paginate(
                request,
                user_list['user_list'],
                100
            )
            
            return Response({
                "status": 200,
                "user_list": UserListSerializer(page, many=True).data,
                "pagination_meta_data": pagemator_meta_data
            })
        else:
            return Response({
                "status": 400,
                "error": {
                    "message": user_list["message"]
                }
            })

    @swagger_auto_schema(**get_swagger_api_details("user_create_post"))
    def post(self, request):
        data = request.data
        serializer = UserCreateSerializer(data = data)
        if serializer.is_valid():
            cleaned_data = serializer.validated_data
            cleaned_data["role"] = cleaned_data["roles"]
            cleaned_data.pop("roles",[])
            cleaned_data["password"] = make_password(cleaned_data["password"])
            
            uc = UserController()
            user_create = uc.add_new_user(cleaned_data)

            if not user_create['error']:
                return Response({
                    "status": 200,
                    "user": UserListSerializer(user_create["user"]).data
                })
            else:
                return Response({
                    "status": 400,
                    "message": user_create["message"]
                })
        else:
            error_list = serilalizer_error_list(serializer.errors)
            return Response(
                {
                    "status":400,
                    "error": error_list,
                }
            )
        
    @swagger_auto_schema(**get_swagger_api_details("user_create_put"))
    def put(self, request):
        pk = request.GET.get("pk",None)
        if pk is None:
            return Response({"status": 400, "message": "Need to send Primary Key (pk) in user prams"})
        
        try:
            user = User.objects.get(pk=pk)
        except User.DoesNotExist:
            return Response({"status": 400, "message": "User not found"})\
            
        serializer = UserCreateSerializer(user, data=request.data, partial=True)

        if serializer.is_valid():
            cleaned_data = serializer.validated_data
            if 'password' in cleaned_data:
                cleaned_data["password"] = make_password(cleaned_data["password"])
                print(cleaned_data["password"])
            serializer.save()
            return Response({"status": 200, "message": "User updated successfully"})
        else:
            error_list = serilalizer_error_list(serializer.errors)
            return Response(
                {
                    "status":400,
                    "error": error_list,
                }
            )
        
    @swagger_auto_schema(**get_swagger_api_details("user_inactive_delete"))
    def delete(self, request):
        pk = request.GET.get("pk",None)
        if pk is None:
            return Response({"status": 400, "message": "Need to send Primary Key (pk) in user prams"})
        uc = UserController()
        user_inactive = uc.inactive_user(pk)

        if not user_inactive['error']:
            return Response({
                "status": 200,
                "message": user_inactive["message"]
            })
        else:
            return Response({
                "status": 400,
                "message": user_inactive["message"]
            })
        
@method_decorator(transaction.atomic, name='dispatch')
class InviteUser(APIView):

    def add_user_to_cache(self, user_instance):
        """
        Adds the user instance to the cache for quick access.
        """
        add_user_to_cache(user_instance)

    @swagger_auto_schema(**get_swagger_api_details("user_invite_post"))
    def post(self, request):

        if not request.user.has_access("ADMIN,IT") and int(request.user.invite_tokens) <= 0:
            return Response({
                "status": 400,
                "message": "You have no joining pins left. Please contact admin to get more pins.",
                "logout": True
            })

        serializer = InviteUserSerializer(data=request.data)
        try:
            User.objects.get(id=request.data.get("parent",""))
            
        except:
            return Response({
                "status": 400,
                "error": {
                    "parent": "Parent user does not exist."
                }
            })

        if serializer.is_valid():
            cleaned_data = serializer.validated_data

            uc = UserController()

            if 'password' in cleaned_data:

                cleaned_data["password"] = make_password(cleaned_data["password"])
            
            # if distributer
            if request.data.get("is_distributer", False):
                cleaned_data["role"] = "USER,DISTRIBUTER"
            
            user_add = uc.invite_user(cleaned_data)
            
            if not user_add['error']:

                return Response({
                    "status": 200,
                    "message": user_add["message"],
                })
            else:
                return Response({
                    "status": 400,
                    "message": user_add["message"]
                })
        else:
            error_list = serilalizer_error_list(serializer.errors)
            return Response(
                {
                    "status":400,
                    "error": error_list,
                }
            )

@method_decorator(access_limited_to('ADMIN,IT,DISTRIBUTER'), name='dispatch')     
class UserDetailsUpdateView(APIView):
    
    @swagger_auto_schema(**get_swagger_api_details("user_details_get"))
    def get(self, request, pk):
        
        if pk is None:
            return Response({"status": 400, "error": {
                "pk": "Primary Key (pk) is required to fetch user details."
            }})

        if not request.user.is_admin:
            return Response({"status": 400, "error": {
                "user": "Limited to admin only."
            }})
        
        uc = UserController()
        user_details = uc.user_details(pk)

        try:
            return Response({
                "status": 200,
                "user": UserSerializer(user_details["user"]).data
            })
        except User.DoesNotExist:
            return Response({"status": 400, "error": {
                "user": "User not found."
            }})
        
    @swagger_auto_schema(**get_swagger_api_details("user_details_update_post"))
    def post(self, request, pk):

        user = User.objects.get(id=pk)
        if user is None:
            return Response({"status": 400, "error": {
                "pk": "Primary Key (pk) is required to update user details."
            }})
        
        serializer = UserUpdateSerializer(data=request.data, instance=user, partial=True)
        if serializer.is_valid():
            cleaned_data = serializer.validated_data
            if 'password' in cleaned_data:
                cleaned_data["password"] = make_password(cleaned_data["password"])
            
            is_distributer = request.data.get("is_distributer", False)
            if is_distributer and request.user.is_superuser:
                # if user is superuser then we can update the role to distributer
                cleaned_data["role"] = "USER,DISTRIBUTER"
            else:
                # if user is not superuser then we can not update the role to distributer
                cleaned_data["role"] = "USER"

            uc = UserController()
            user_update = uc.update_user(pk, cleaned_data)

            if not user_update['error']:
            
                # need to expire the user_token if user is updated
                token, created = Token.objects.get_or_create(user=user)
                token.delete()

                return Response({
                    "status": 200,
                    "message": user_update["message"],
                })
            else:
                return Response({
                    "status": 400,
                    "message": user_update["message"]
                })
            
        else:
            error_list = serilalizer_error_list(serializer.errors)
            return Response(
                {
                    "status":400,
                    "error": error_list,
                }
            )
        
class UserCacheSearch(APIView):
    """
    API to search users from cache based on a specific field and value.
    """
    def post(self, request):
        search_by = request.data.get("search_by", None)
        search_value = request.data.get("search_value", None)

        if not search_by or not search_value:
            return Response({
                "status": 400,
                "error": {
                    "search_by": "Search by field is required.",
                    "search_value": "Search value is required."
                }
            })
        
        users = cache_user_seaerch(search_by, search_value)

        return Response({
            "status": 200,
            "users": users
        })
    
class UserChangePassword(APIView):
    """
    API to change user password.
    """

    serializer = PasswordChangeSerializer

    def post(self, request):

        serializer = self.serializer(data=request.data)
        if not serializer.is_valid():
            return Response({
                "status": 400,
                "error": serilalizer_error_list(serializer.errors)
            })
        
        user = request.user
        if not user.check_password(serializer.validated_data['oldPassword']):
            return Response({
                "status": 400,
                "message": "Old password is incorrect."
            })
        
        user.set_password(serializer.validated_data['newPassword'])
        user.save()
        
        return Response({
            "status": 200,
            "message": "Password changed successfully."
        })
    
class UserFilter(APIView):
    def get(self, request):
        query = request.GET.get("query", None)
        print(parse_query_filter_string(query))
        
        user_list = uc.user_list_filter(request, query_dict)

        
        page, pagemator_meta_data = paginate(
            request,
            user_list['user_list'],
            20
        )
        
        return Response({
            "status": 200,
            "user_list": UserListSerializer(page, many=True).data,
            "pagination_meta_data": pagemator_meta_data
        }) 