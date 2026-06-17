from django.contrib import admin
from .profile_models import ProfilePicture, ViewedHistory

admin.site.register(ProfilePicture)
admin.site.register(ViewedHistory)
