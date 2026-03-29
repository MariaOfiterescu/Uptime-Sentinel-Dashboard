from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler


def check_all_sites():
    from .models import Website, StatusLog
    from .services import UptimeCheckerService
    
    sites = Website.objects.filter(is_active=True)
    for site in sites: 
        result = UptimeCheckerService.ping_website(site.url)
 
        StatusLog.objects.create(
            website=site,
            status_code=result.get('status_code', 0),
            response_time_ms=result.get('response_time_ms', 0),
            is_up=result.get('is_up', False)
        )
        print(f"The robot checked {site.alias} at {datetime.now()}")

def start():
    scheduler = BackgroundScheduler()
    scheduler.add_job(check_all_sites, 'interval', minutes=5)
    scheduler.start()