import os
import random
from django.db import models

from parties_module.constants import CUSTOMER_OPENING_BALANCE_TYPE

def customer_doc_upload_path(instance, filename):
    base, ext = os.path.splitext(filename)
    random_number = random.randint(1000, 9999)
    new_filename = f"{base}_{random_number}{ext}"
    return f"customer_doc/{new_filename}"

class Customer(models.Model):

    name = models.CharField(max_length=255, default="", blank=True, unique=True)
    code =models.CharField(max_length=255, default="", blank=True)
    contact1=models.CharField(max_length=255, default="", blank=True)
    contact2=models.CharField(max_length=255, default="", blank=True)
    email=models.EmailField(null=True, blank=True)

    lat=models.CharField(max_length=255, default="", blank=True)
    long=models.CharField(max_length=255, default="", blank=True)
    pincode=models.CharField(max_length=6, default="", blank=True)
    district=models.CharField(max_length=255, default="", blank=True)
    state=models.CharField(max_length=255, default="", blank=True)

    billing_address=models.TextField(default="", blank=True)
    shipping_address=models.TextField(default="", blank=True)

    #balance
    gstin=models.CharField(max_length=255, default="", blank=True)
    credit_limit= models.FloatField(default=0.0)
    opening_balance = models.FloatField(default=0.0)
    opening_balance_type = models.CharField(max_length=255, choices=CUSTOMER_OPENING_BALANCE_TYPE, default="to_collect")

    class Meta:
        db_table = 'customer'

class CustomerDocuments(models.Model):
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE)
    name = models.CharField(max_length=255, default="", blank=True)
    media = models.FileField(upload_to='customer_doc_upload_path')

    class Meta:
        db_table = 'customer_documents'