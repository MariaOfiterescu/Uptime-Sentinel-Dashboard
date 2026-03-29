from rest_framework import viewsets, permissions
from .models import Website
from .serializers import WebsiteSerializer

from rest_framework.decorators import action
from rest_framework.response import Response
from .services import UptimeCheckerService

class WebsiteViewSet(viewsets.ModelViewSet):
    queryset = Website.objects.all()
    serializer_class = WebsiteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Website.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def check(self, request, pk=None):
        website = self.get_object()
        result = UptimeCheckerService.ping_website(website.url)
        from .models import StatusLog
        StatusLog.objects.create(
            website=website,
            status_code=result['status_code'],
            response_time_ms=result['response_time_ms'],
            is_up=result['is_up']
        )
        return Response({'status': 'checked', 'result': result})
    
    @action(detail=True, methods=['get'])
    def history(self, request, pk=None):
        website = self.get_object()
        logs = website.statuslog_set.all().order_by('-checked_at')[:20] 
        labels = [log.checked_at.isoformat() for log in reversed(logs)]
        values = [log.response_time_ms if log.response_time_ms else 0 for log in reversed(logs)]

        return Response({
            "labels": labels,
            "values": values
        })