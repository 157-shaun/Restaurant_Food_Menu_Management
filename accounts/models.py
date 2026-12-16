from django.db import models

# Create your models here.

from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    phone = models.CharField(max_length=10, blank=True, default="")

    def __str__(self):
        return self.user.username
