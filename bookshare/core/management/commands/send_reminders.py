from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from core.models import Book, Notification

class Command(BaseCommand):
    help = 'Checks for books due and creates persistent on-site reminders.'

    def handle(self, *args, **options):
        reminder_date = timezone.now().date() 
        reminders_created = 0
        
        self.stdout.write(f"DEBUG: Calculated reminder_date is {reminder_date}")
        self.stdout.write(f"DEBUG: Current date is {timezone.now().date()}")
        total_borrowed = Book.objects.filter(borrower__isnull=False).count()
        self.stdout.write(f"DEBUG: Total books currently borrowed: {total_borrowed}")
        due_soon_books = Book.objects.filter(
            borrower__isnull=False,
            due_date=reminder_date
        ).select_related('borrower', 'lender')
        
        if not due_soon_books.exists():
            self.stdout.write(self.style.SUCCESS(f'No books found due on {reminder_date}.')) 
            return

        for book in due_soon_books:
            borrower = book.borrower
            
            notification_message = (
                f'ACTION REQUIRED: "{book.title}" is due back to {book.lender.username} '
                f'TODAY on {book.due_date}. Please arrange the return.'
            )
            
            # Prevent creating multiple notifications for the same book/user/day
            if not Notification.objects.filter(user=borrower, book=book, created_at__date=timezone.now().date()).exists():
                
                Notification.objects.create(
                    user=borrower,
                    message=notification_message,
                    book=book
                )
                self.stdout.write(self.style.WARNING(f'Created notification for {borrower.username}: "{book.title}"'))
                reminders_created += 1

        self.stdout.write(self.style.SUCCESS(f'Successfully created {reminders_created} new reminder(s).'))
