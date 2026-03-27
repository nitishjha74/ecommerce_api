import os
import random
from django.db import models

from parties_module.models import(
    Customer
)

class CustomerVists(models.Model):

    sales_person = models.ForeignKey(Customer, on_delete=models.CASCADE)
    comment = models.TextField(default="", blank=True)
    date_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'customer_visit'

