from django.db import models

class AuditLog(models.Model):
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    actor = models.CharField(max_length=150, blank=True)
    action = models.CharField(max_length=32, db_index=True)
    target = models.CharField(max_length=100, blank=True)
    object_id = models.CharField(max_length=64, blank=True)
    before = models.JSONField(default=dict)
    after = models.JSONField(default=dict)
    request_id = models.CharField(max_length=32, blank=True, db_index=True)
    channel = models.CharField(max_length=12, blank=True)
    status = models.PositiveSmallIntegerField(null=True)
    class Meta:
        ordering = ['-created_at', '-pk']
