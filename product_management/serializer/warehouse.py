from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from product_management.models.warehouse import WareHouse

class WareHouseSerializer(serializers.ModelSerializer):

    class Meta:
        model = WareHouse
        fields = "__all__"