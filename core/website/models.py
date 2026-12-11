from django.db import models

from accounts.validators import validate_iranian_cellphone_number


class ContactModel(models.Model):
    name = models.CharField(max_length=255)
    phone_number = models.CharField(
        max_length=20,
        validators=[validate_iranian_cellphone_number],
    )
    email = models.EmailField()
    message = models.TextField()

    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_date"]

    def __str__(self):
        return self.name
