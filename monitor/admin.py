from django.contrib import admin
from .models import Website, StatusLog

@admin.register(Website)
class WebsiteAdmin(admin.ModelAdmin):
    list_display = ('alias', 'url', 'is_active', 'created_at')

@admin.register(StatusLog)
class StatusLogAdmin(admin.ModelAdmin):
    list_display = ('website', 'status_code', 'is_up', 'checked_at')