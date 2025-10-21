import os
import random
from django.db import models

from auth_module.models import User

def supplier_doc_upload_path(instance, filename):
    base, ext = os.path.splitext(filename)
    random_number = random.randint(1000, 9999)
    new_filename = f"{base}_{random_number}{ext}"
    return f"supplier_doc/{new_filename}"

class Supplier(models.Model):

    name = models.CharField(max_length=255, default="", blank=True, unique=True)
    code =models.CharField(max_length=255, default="", blank=True)
    contact1=models.CharField(max_length=255, default="", blank=True)
    contact2=models.CharField(max_length=255, default="", blank=True)
    email=models.EmailField(null=True, blank=True)

    gstin=models.CharField(max_length=255, default="", blank=True)
    credit_limit= models.FloatField(default=0.0)
    
    lat=models.CharField(max_length=255, default="", blank=True)
    long=models.CharField(max_length=255, default="", blank=True)
    pincode=models.CharField(max_length=6, default="", blank=True)
    district=models.CharField(max_length=255, default="", blank=True)
    state=models.CharField(max_length=255, default="", blank=True)
    address=models.TextField(default="", blank=True)

    total_pending_amt= models.FloatField(default=0.0)

    class Meta:
        db_table = 'supplier'

class SupplierDocuments(models.Model):
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)
    name = models.CharField(max_length=255, default="", blank=True)
    media = models.FileField(upload_to='supplier_doc_upload_path')

    class Meta:
        db_table = 'supplier_documents'

class SupplierTransaction(models.Model):
    TYPE = (
        ("credit","credit"),
        ("debit","debit")
    )
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE)
    amount = models.FloatField(default=0.0)
    type = models.CharField(max_length=255, choices=TYPE, default="credit")

    collected_by = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    updated_at= models.DateTimeField(auto_now_add=True)
    class Meta:
        db_table = 'supplier_transactions'
    