from django.db import models

from utils import generate_unique_id
from product_management.models import Products
from auth_module.models import User

class WeareHouse(models.Model):

    uid=models.CharField(max_length=255, null=True, blank=True)
    name=models.CharField(max_length=255, null=True, blank=True)

    lat = models.CharField(max_length=255, null=True, blank=True)
    long = models.CharField(max_length=255, null=True, blank=True)

    contact1= models.CharField(max_length=255, default="", blank=True)
    contact2= models.CharField(max_length=255, default="", blank=True)

    address = models.TextField(default="", blank=True)

    class Meta:
        db_table = 'wearehouse'

    def save(self, *args, **kwargs):
        if not self.uid:
            self.uid = generate_unique_id(5)
        
        super(WeareHouse, self).save(*args, **kwargs)


class WerehouseProductStock(models.Model):
    """Store the updated stock after transaction"""

    wearehouse = models.ForeignKey(WeareHouse, on_delete=models.SET_NULL, null=True, blank=True)
    product = models.ForeignKey(Products, on_delete=models.CASCADE, null=True, blank=True)

    stock = models.IntegerField(default=0.0)

    class Meta:
        db_table = 'wearehouse_product_stock'


class WeareHouseLog(models.Model):
    """Store all transactions"""

    wearehouse = models.ForeignKey(WeareHouse, on_delete=models.SET_NULL, null=True, blank=True)
    product = models.ForeignKey(Products, on_delete=models.CASCADE, null=True, blank=True)

    batch = models.CharField(max_length=255, default="", blank=True)
    quantity = models.IntegerField(default=0)

    updated_by = models.CharField(max_length=255, default="", blank=True) # options: SYSTEM or user_id
    updated_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'wearehouse_log'