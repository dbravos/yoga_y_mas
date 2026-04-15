from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Profile,Video,Category


admin.site.register(Profile)
admin.site.register(Video)
admin.site.register(Category)