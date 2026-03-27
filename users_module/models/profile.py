from django.db import models

from auth_module.models import User
from users_module.constants import BLOOD_GROUP_CHOICES

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    pan_number = models.CharField(max_length=10, default="", unique=True)

    # Bank details
    bank_ac_number = models.CharField(max_length=50, blank=True, null=True)
    ifsc_code = models.CharField(max_length=50, blank=True, null=True)
    branch_code = models.CharField(max_length=50, blank=True, null=True)
    micr_number = models.CharField(max_length=50, blank=True, null=True)

    class Meta:
        db_table = 'user_profile'
