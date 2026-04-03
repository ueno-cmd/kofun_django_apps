from django.contrib import admin
from .models import Kofun


@admin.register(Kofun)
class KofunAdmin(admin.ModelAdmin):
    """古墳管理画面"""
    list_display = ('name', 'kofun_type', 'era', 'latitude', 'longitude', 'is_confirmed')
    list_filter = ('kofun_type', 'era', 'is_confirmed')
    search_fields = ('name',)
