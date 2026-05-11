from django.db import models
from accounts.models import User
# Create your models here.
class VerificationRequest(models.Model):
    worker = models.OneToOneField(User, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, default='pending')  # pending, approved, rejected
    document = models.FileField(upload_to='verifications/', null=True, blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)