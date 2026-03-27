from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from rest_framework.response import Response


from utils import serilalizer_error_list
from .. swagger_doc import get_swagger_api_details
from auth_module.constants import PERMISSION_MODULES, PERMISSION_ACL

from auth_module.models import User

class PermissionList(APIView):
    "Will send users permissions and permissions available in system"

    def dispatch(self, request, *args, **kwargs):
        self.user = None
        uid = kwargs.get('uid')
        if uid:
            try:
                self.user = User.objects.get(id=uid)
            except User.DoesNotExist:
                self.user = None
                return Response({"status": 400, "message": "User not found"}, status=400)
        return super().dispatch(request, *args, **kwargs)

    def get(self, request, uid):
        """
        Get user profile details
        """
        user= self.user
        return Response({
            "status":200 if user else 400,
            "user_permissions":user.permissions if len(user.permissions) > 0 else [],
            "permission_modules":PERMISSION_MODULES,
            "access":PERMISSION_ACL
        })

    def post(self, request, uid):
        """can be used for both add/update permission"""
        user = self.user
        permisson_json = request.data.get("permisson_body")
        user.permissions =permisson_json
        user.save()

        # need to make the user force logout
        #user.force_logout()

        return Response({
            "status":200,
            "user_permissions":user.permissions,
            "permission_modules":PERMISSION_MODULES,
            "access":PERMISSION_ACL
        })