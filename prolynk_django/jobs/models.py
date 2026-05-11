from django.db import models
from accounts.models import User    

class Job(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
    )
    employer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posted_jobs')
    title = models.CharField(max_length=200)
    description = models.TextField()
    location = models.CharField(max_length=100)
    lat = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    lng = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    budget = models.DecimalField(max_digits=10, decimal_places=2)
    deadline = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)
    accepted_quote = models.ForeignKey('Quote', on_delete=models.SET_NULL, null=True, blank=True, related_name='accepted_job')
    winner_worker = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='won_jobs')
    final_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

class Quote(models.Model):
    STATUS_CHOICES = (('pending', 'Pending'), ('accepted', 'Accepted'), ('declined', 'Declined'), ('cancelled', 'Cancelled'))
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='quotes')
    worker = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quotes')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    message = models.TextField(blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)