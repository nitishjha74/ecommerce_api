import json
import traceback
from django.core.management.base import BaseCommand

from auth_module.models import User, AmountTransaction
from users_module.models import UserProfile
from admin_dashboard.models import RoyaltyWallet, RoyaltyWalletTransaction, ComfortAwardWallet, ComfortAwardWalletTransaction

class Command(BaseCommand):
    help = 'Distribute all commission in batch from SQS'

    def handle(self, *args, **kwargs):

        rw = RoyaltyWallet.objects.first()
        rw.amt = 0.0
        rw.save()

        cw = ComfortAwardWallet.objects.first()
        cw.amt = 0.0
        cw.save()

        RoyaltyWalletTransaction.objects.all().delete()

        ComfortAwardWalletTransaction.objects.all().delete()


        UserProfile.objects.all().delete()
        AmountTransaction.objects.all().delete()
        
        User.objects.exclude(email="admin@gmail.com").delete()
        self.stdout.write(self.style.SUCCESS(f"Cleaning Done"))