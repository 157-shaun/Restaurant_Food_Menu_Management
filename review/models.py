from django.db import models

# Create your models here.

from django.db import models
from django.contrib.auth.models import User
from foodmenu.models import Food


from django.db import models
from django.contrib.auth.models import User
from foodmenu.models import Food


class Review(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
    )

    food = models.ForeignKey(
        Food,
        on_delete=models.CASCADE,
    )

    rating = models.PositiveSmallIntegerField(default=5)

    description = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'food')

    def __str__(self):
        return f'{self.user.username} - {self.food.name}'
