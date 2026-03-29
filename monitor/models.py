from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Website(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='websites')
    url = models.URLField(max_length=255)
    alias = models.CharField(max_length=100, blank=True, null=True)
    check_interval = models.PositiveIntegerField(default=5)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.alias or self.url

class StatusLog(models.Model):
    website = models.ForeignKey(Website, on_delete=models.CASCADE)
    status_code = models.IntegerField()
    response_time_ms = models.PositiveIntegerField(default=0)
    is_up = models.BooleanField()
    checked_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-checked_at']

@receiver(post_save, sender=StatusLog)
def observe_status_change(sender, instance, created, **kwargs):
    """
     Observer - everytime when a new log is saved, ferify if the site is down
    """
    if created and not instance.is_up:
       print(f"ALERT: The site {instance.website.url} is DOWN!")
