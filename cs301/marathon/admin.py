from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Marathon, MarathonUser, Splits
from .forms import MarathonUserChangeForm, MarathonUserCreationForm

class MarathonUserAdmin(UserAdmin):
    add_form = MarathonUserCreationForm
    form = MarathonUserChangeForm
    model = MarathonUser
    list_display = [
        "email",
        "uuid",
        "username",
        "is_staff",
        "is_active",
        "total_distance",
        "total_duration"
    ]

# Register your models here.
admin.site.register(MarathonUser, MarathonUserAdmin)
admin.site.register(Marathon)
admin.site.register(Splits)
