from django.contrib import admin
from .models import User, AmountTransaction

admin.site.register(User)

@admin.register(AmountTransaction)
class AmountTransactionAdmin(admin.ModelAdmin):
    list_display = [
        'get_associated_users', 'amt', 'type', 'new_user_id'
    ]

    def get_associated_users(self, obj):
        return ", ".join([str(u) for u in obj.associated_users.all()])
    get_associated_users.short_description = 'Associated Users'
