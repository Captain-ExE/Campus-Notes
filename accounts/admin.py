from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("IUBAT Fields", {"fields": ("department",)}),
    )
    list_display = ("id", "username", "email", "first_name", "last_name", "department", "is_staff")
    search_fields = ("username", "email", "first_name", "last_name")
