
from django.core.management.base import BaseCommand
from monitor.models import Website
from monitor.views import WebsiteViewSet
class Command(BaseCommand):
    help = 'Verify all active sites'

    def handle(self, *args, **options):
        sites = Website.objects.filter(is_active=True)
        for site in sites:
            self.stdout.write(f'Checking site: {site.url}...')