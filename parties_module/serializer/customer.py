from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from parties_module.models import Customer

class CustomerSerializer(serializers.ModelSerializer):

    class Meta:
        model = Customer
        fields = "__all__"