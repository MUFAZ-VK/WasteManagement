from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=15)
    address = models.TextField()
    
    def __str__(self):
        return f"{self.user.username} - {self.phone_number}"

class Worker(models.Model):
    name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=15)
    is_available = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name

class WasteRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('scheduled', 'Scheduled'),
        ('completed', 'Completed'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    description = models.TextField(help_text="Describe the type and amount of waste")
    location = models.TextField(help_text="Specific pickup location/address")
    photo = models.ImageField(upload_to='waste_photos/', null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Admin fields
    scheduled_date = models.DateTimeField(null=True, blank=True)
    assigned_worker = models.ForeignKey(Worker, on_delete=models.SET_NULL, null=True, blank=True)
    admin_notes = models.TextField(blank=True, help_text="Admin notes about the request")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"Request by {self.user.username} - {self.status}"
    
    class Meta:
        ordering = ['-created_at']
