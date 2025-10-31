from django.db import models
from django.contrib.auth.models import User
from datetime import timedelta

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    publication_year = models.IntegerField(null=True, blank=True)
    cover_image = models.ImageField(upload_to='book_covers/', null=True, blank=True)
    short_description = models.TextField(blank=True, null=True, help_text="A brief summary of the book.")
    
    BOOK_CONDITION_CHOICES = [
        ('NEW', 'New'),
        ('GOOD', 'Good'),
        ('FAIR', 'Fair'),
        ('WORN', 'Worn'),
    ]
    condition = models.CharField(
        max_length=10,
        choices=BOOK_CONDITION_CHOICES,
        default='GOOD',
        null=True, blank=True
    )

    is_available = models.BooleanField(default=True)

    due_date = models.DateField(null=True, blank=True)

    #Link to the User who lent the book
    lender = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, # If the user is deleted, their books are also deleted
        related_name='lent_books',
    )

    borrower = models.ForeignKey( 
        User, 
        on_delete=models.SET_NULL, 
        related_name='borrowed_books', 
        null=True, blank=True
    )

    def __str__(self):
        return f"{self.title} by {self.author}"
    
    def set_due_date(self, days=14):
        self.due_date = timezone.now().date() + timedelta(days=days)

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    
    message = models.CharField(max_length=255)
    
    book = models.ForeignKey(
        'Book', 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Notification for {self.user.username}: {self.message[:30]}..."
        
    class Meta:
        ordering = ['-created_at']