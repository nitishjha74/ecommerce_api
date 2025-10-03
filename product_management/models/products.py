import os
from django.db import models

import json

from utils import generate_unique_id



class ProductManager(models.Manager):
    def get_all_joining_packages(self):
        return self.filter(is_joining_package=True) 

class Products(models.Model):

    uid=models.CharField(max_length=255, null=True, blank=True)
    name=models.CharField(max_length=255, null=True, blank=True, unique=True)
    slug=models.CharField(max_length=255, null=True, blank=True, unique=True)

    brand=models.CharField(max_length=255, null=True, blank=True)

    buy_price=models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    sell_price=models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    mrp_price=models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    taxs= models.JSONField(default=dict, blank=True)

    objects = ProductManager()

    class Meta:
        db_table = 'product'

    def save(self, *args, **kwargs):
        if not self.uid:
            self.uid = generate_unique_id(5)
        
        if not self.slug or self.name.lower().replace(" ", "-") != self.slug:
            self.slug = self.name.lower().replace(" ", "-")

        self.name = self.name.lower()

        
        super(Products, self).save(*args, **kwargs)

