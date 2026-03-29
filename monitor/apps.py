from django.apps import AppConfig


class MonitorConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'monitor'

    def ready(self):
        from . import updater
        import os
        if os.environ.get('RUN_MAIN') == 'true':
            updater.start()
