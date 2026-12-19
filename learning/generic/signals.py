from django.db.models.signals import post_save
from django.dispatch import receiver

from learning.notification import notify_client_created

from .models import Client


@receiver(post_save, sender=Client)
def broadcast_client_created(sender, instance, created, **kwargs):
    """Push a WebSocket notification to the client's creator when it is created."""
    if created:
        notify_client_created(instance)
