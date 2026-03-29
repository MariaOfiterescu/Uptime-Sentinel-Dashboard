from rest_framework import serializers
from .models import Website, StatusLog

class WebsiteSerializer(serializers.ModelSerializer):
    last_checked = serializers.SerializerMethodField()

    class Meta:
        model = Website
        fields = ['id', 'url', 'alias', 'is_active', 'last_checked']

    def get_last_checked(self, obj):
        last_log = obj.statuslog_set.order_by('-checked_at').first()
        if last_log:
            return last_log.checked_at
        return None