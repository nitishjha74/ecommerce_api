from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from rest_framework.response import Response


from utils import serilalizer_error_list
from .. swagger_doc import get_swagger_api_details
from auth_module.constants import PERMISSION_MODULES, PERMISSION_ACL

from auth_module.models import User
from users_module.models import UserProfile

from users_module.serializers import UserListSerializer,ProfileDetailsSerializer


class GetUserDetails:
    def __init__(self, user, request):
        self.user = user
        self.request = request
    
    def get_profile(self):
        try:
            profile = UserProfile.objects.get(user=self.user)
            return profile, ""
        except:
            return None, "No Profile Found"
    
    def get_sales_data(self):
        if "SALES" not in self.user.get_roles_list:
            return None, "User Type is not sales"
        


class UserDetailPageAPI(APIView):
    "User Details"

    def dispatch(self, request, *args, **kwargs):
        self.user = None
        pk = kwargs.get('pk')
        if pk:
            try:
                self.user = User.objects.get(id=pk)
            except User.DoesNotExist:
                self.user = None
                return Response({"status": 400, "message": "User not found"}, status=400)
            
        self.user_detail = GetUserDetails(self.user, request)
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, pk):
        """
        Get user profile details
        """
        user = UserListSerializer(self.user).data
        self.profile, message = self.user_detail.get_profile()
        return Response({
            "status":200 if user else 400,
            "user":user,
            "profile": ProfileDetailsSerializer(self.profile).data
        })
