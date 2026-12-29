from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Achievement, Category, Group, User


# Настройки панели администратора (/admin/).
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ["username", "full_name", "role", "group", "is_staff"]
    fieldsets = UserAdmin.fieldsets + (("Учёт", {"fields": ("full_name", "role", "group")}),)


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ["title", "student", "category", "status", "points"]
    list_filter = ["status", "category"]


admin.site.register(Group)
admin.site.register(Category)
