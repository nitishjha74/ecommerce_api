from rest_framework import serializers

from product_management.models import Products

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Products
        fields = ['id', 'uid', 'name', 'slug', 'brand', 'buy_price', 'sell_price']
        extra_kwargs = {
            'uid': {'required': True},
            'name': {'required': True},
            'brand': {'required': True},
            'buy_price': {'required': True},
            'sell_price': {'required': True},
        }