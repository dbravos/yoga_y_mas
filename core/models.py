from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User
import requests
from django.utils import timezone
from datetime import timedelta


from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Profile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    is_active_subscription = models.BooleanField(default=False)

    subscription_start = models.DateTimeField(null=True, blank=True)
    subscription_end = models.DateTimeField(null=True, blank=True)
    grace_period_end = models.DateTimeField(null=True, blank=True)

    # 🔥 ESTADOS

    def is_active(self):
        if not self.subscription_end:
            return False
        return timezone.now().date() <= self.subscription_end.date()

    def in_grace_period(self):
        if not self.subscription_end or not self.grace_period_end:
            return False

        now = timezone.now().date()

        return self.subscription_end.date() < now <= self.grace_period_end.date()

    def is_expired(self):
        if not self.grace_period_end:
            return True
        return timezone.now().date() > self.grace_period_end.date()

    def has_active_access(self):
        return self.is_active() or self.in_grace_period()

    def __str__(self):
        return self.user.username


class Category(models.Model):
    name = models.CharField(
           max_length=255
       )

    def __str__(self):
        return self.name

import re
class Video(models.Model):
    title = models.CharField(max_length=255)

    description = models.TextField(
        blank=True,
        null=True
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='videos',
        null=True,
        blank=True,
    )
    thumbnail = models.URLField(
        blank=True,
        null=True
    )
    vimeo_url = models.URLField()

    is_published = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title





    def save(self, *args, **kwargs):
        if self.vimeo_url:

            match = re.search(r'(\d+)', self.vimeo_url)

            if match:

              video_id = match.group(1)

              clean_url = f'https://vimeo.com/{video_id}'

              response = requests.get(
                f'https://vimeo.com/api/oembed.json?url={clean_url}'
              )

            print(clean_url)
            print(response.status_code)

            if response.status_code == 200:
                data = response.json()

                self.thumbnail = data.get('thumbnail_url')

        super().save(*args, **kwargs)

