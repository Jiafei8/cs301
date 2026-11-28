from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser
from uuid import uuid4

class MarathonUser(AbstractUser):
    uuid = models.UUIDField(default=uuid4, editable=False, unique=True)
    total_duration = models.FloatField(null=True, blank=True)
    total_distance = models.FloatField(null=True, blank=True)
    def __str__(self):
        return str(self.uuid)

class Marathon(models.Model):
    date = models.DateField(default=timezone.now)
    marathon_type = models.CharField(max_length=50)
    completed = models.BooleanField(default=False)
    finish_time = models.IntegerField(null=True, blank=True)
    guid = models.UUIDField(default=uuid4, editable=False, unique=True)
    uuid = models.ForeignKey(MarathonUser, on_delete=models.CASCADE)

class Splits(models.Model):
    marathon = models.ForeignKey(Marathon, on_delete=models.CASCADE)
    uuid = models.ForeignKey(MarathonUser, on_delete=models.CASCADE)
    guid = models.UUIDField(default=uuid4, editable=False, unique=True)
    distance = models.FloatField(null=True, blank=True)
    duration = models.FloatField(null=True, blank=True)