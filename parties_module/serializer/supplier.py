from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from parties_module.models import Supplier

class SupplierSerializer(serializers.ModelSerializer):

    class Meta:
        model = Supplier
        fields = [
            'id', 'name', 'code', 'email', 'contact1', 'contact2',
            'address', 'state', 'district', 'pincode', 'gstin',
            'lat', 'long', 'credit_limit', 'total_pending_amt'
        ]