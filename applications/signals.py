import logging
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Application

logger = logging.getLogger(__name__)

@receiver(post_save, sender=Application)
def trigger_ai_analysis(sender, instance, created, **kwargs):
    if created and instance.resume:
        try:
            from ai_engine.services import analyze_resume
            analyze_resume(instance.id)
        except Exception as e:
            logger.error(f"AI analysis failed for application {instance.id}: {e}")
