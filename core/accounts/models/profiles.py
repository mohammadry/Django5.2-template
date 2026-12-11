from django.db import models
from django.dispatch import receiver
from django.db.models.signals import post_save
from django.utils.translation import gettext_lazy as _

from .users import User
from ..validators import validate_iranian_cellphone_number


class Profile(models.Model):
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="user_profile"
    )
    # A Profile is created empty by the post_save signal below, so every
    # personal field must be optional.
    first_name = models.CharField(max_length=250, blank=True)
    last_name = models.CharField(max_length=250, blank=True)
    phone_number = models.CharField(
        max_length=20,
        blank=True,
        validators=[validate_iranian_cellphone_number],
    )
    image = models.ImageField(upload_to="profile/", default="profile/default.jpg")
    description = models.TextField(blank=True)
    created_date = models.DateTimeField(auto_now_add=True)
    updated_date = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.email

    def get_fullname(self):
        if self.first_name or self.last_name:
            return f"{self.first_name} {self.last_name}"
        else:
            return _("New user")


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        # Same id for the user and the profile (user.pk == profile.pk).
        Profile.objects.create(user=instance, pk=instance.pk)
