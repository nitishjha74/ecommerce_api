from rest_framework.views import APIView
from drf_yasg.utils import swagger_auto_schema
from rest_framework.response import Response


from utils import serilalizer_error_list
from .. swagger_doc import get_swagger_api_details
from ..controller import UserController
from users_module.serializers import (
    ProfileDetailsSerializer
)
from users_module.models import UserProfile

class ProfileManageMent(APIView):
    model_class = UserProfile

    @swagger_auto_schema(**get_swagger_api_details("get_user_profile"))
    def get(self, request):
        """
        Get user profile details
        """
        # resolve user_id from query params or fallback to authenticated user
        user_id_param = request.GET.get("user_id")

        if user_id_param is None:
            user_id = request.user.id
        else:
            try:
                user_id = int(user_id_param)

                # if a user_id is coming from url, it means admin is trying to update the user
                # only admin can update profile via query params
                if not request.user.is_admin:
                    return Response({
                        "status":400,
                        "error":"Access limited to Admin only."
                    })

            except (TypeError, ValueError):
                return Response({"status": 400, "errors": ["invalid user_id"]}, status=400)

        # use the foreign-key column name (user_id) for get_or_create to avoid passing lookup joins into create
        profile, created = self.model_class.objects.get_or_create(user_id=user_id)

        serializer = ProfileDetailsSerializer(profile)
        return Response({"status": 200, "profile": serializer.data})
    
    def put(self, request):
        # resolve user_id from query params or fallback to authenticated user
        user_id = request.GET.get("user_id", request.user.id)

        profile = self.model_class.objects.get(id=user_id)

        # bind incoming data to the existing instance
        serializer = ProfileDetailsSerializer(instance=profile, data=request.data, partial=True)

        if not serializer.is_valid():
            return Response({
                "status": 400,
                "errors": serilalizer_error_list(serializer.errors)
            })

        serializer.save()
        return Response({"status": 200, "message": "success"})

