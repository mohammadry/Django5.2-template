from django.contrib import admin

from .models import ContactModel


# Register your models here.
@admin.register(ContactModel)
class ContactModelAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email", "created_date")
