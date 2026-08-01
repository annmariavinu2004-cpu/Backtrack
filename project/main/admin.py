from django.contrib import admin
from .models import Profile, Item, LostItem, Message, Reply

admin.site.register(Profile)
admin.site.register(LostItem)
admin.site.register(Message)
admin.site.register(Reply)
