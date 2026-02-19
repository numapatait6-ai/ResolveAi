"""
Database models for our ticket system
"""
from django.db import models
from django.core.validators import MaxLengthValidator

class Ticket(models.Model):
    """
    Ticket model - stores all information about a support ticket
    Using choices to enforce valid values at database level
    """
    
    # Category choices 
    CATEGORY_CHOICES = [
        ('billing', 'Billing'),
        ('technical', 'Technical'),
        ('account', 'Account'),
        ('general', 'General'),
    ]
    
    # Priority choices
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    # Status choices
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('closed', 'Closed'),
    ]
    
    # Basic ticket information
    title = models.CharField(
        max_length=200,
        blank=False, 
        help_text="Title of the ticket (max 200 characters)"
    )
    
    description = models.TextField(
        blank=False, 
        validators=[MaxLengthValidator(5000)],  # Limit description length
        help_text="Full description of the problem"
    )
    
    # Fields that will be suggested by LLM but can be overridden
    category = models.CharField(
        max_length=20,
        choices=CATEGORY_CHOICES,
        default='general',
        db_index=True,  
        help_text="Ticket category - can be auto-suggested by AI"
    )
    
    priority = models.CharField(
        max_length=20,
        choices=PRIORITY_CHOICES,
        default='medium',
        db_index=True,  
        help_text="Priority level - can be auto-suggested by AI"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='open',
        db_index=True, 
        help_text="Current status of the ticket"
    )
    
    # Timestamp - automatically set when ticket is created
    created_at = models.DateTimeField(
        auto_now_add=True,
        db_index=True,  # Index for sorting by date
        help_text="When the ticket was created"
    )
    
    def __str__(self):
        """String representation of the ticket"""
        return f"{self.title} - {self.get_status_display()}"
    
    class Meta:
        # Order by newest first by default
        ordering = ['-created_at']
        verbose_name = "Support Ticket"
        verbose_name_plural = "Support Tickets"