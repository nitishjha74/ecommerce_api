from rest_framework import serializers
from django.core.exceptions import ValidationError

from users_module.models import UserProfile


class ProfileDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = '__all__'
    
        extra_kwargs = {
        'aadharr_number': {'required': True},
        'pan_number': {'required': True},
        'bank_ac_number': {'required': True},
        'ifsc_code': {'required': True},
        'branch_code': {'required': True},
        'micr_number': {'required': True},
    }