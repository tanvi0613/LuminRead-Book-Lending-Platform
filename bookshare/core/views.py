from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.utils import timezone
from datetime import timedelta
from django.contrib import messages
from django.contrib.auth.models import User
from .models import Book, Notification
from .forms import BookForm

def index(request):
    all_books = Book.objects.all()

    context = {
        'books': all_books
    }
    return render(request, 'index.html')

def register(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        email = request.POST.get('email', '')
        user = User.objects.create_user(username=username, email=email, password=password,)
        login(request, user)
        return redirect('dashboard')
    return render(request, 'register.html')

def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})
    return render(request, 'login.html')

@login_required(login_url='login')
def dashboard(request):
    # Fetch books lent by the current user
    user_lent_books = Book.objects.filter(lender=request.user)
    user_borrowed_books = Book.objects.filter(borrower=request.user)
    user_notifications = Notification.objects.filter(user=request.user, is_read=False)

    context = {
        'lent_books': user_lent_books,
        'borrowed_books': user_borrowed_books,
        'notifications': user_notifications,
    }
    return render(request, 'dashboard.html', context)

@login_required(login_url='login')
def browse_books(request):
    # Fetch all books initially
    books = Book.objects.all().order_by('title')

    # Get filter parameters from GET request
    availability = request.GET.get('availability')
    author = request.GET.get('author')
    condition = request.GET.get('condition')

    # Apply filters
    if availability == 'available':
        books = books.filter(is_available=True)
    elif availability == 'unavailable':
        books = books.filter(is_available=False)

    if author:
        books = books.filter(author__icontains=author)

    if condition:
        books = books.filter(condition__iexact=condition)

    context = {
        'books': books,
        'page_title': 'Browse All Books',
    }
    return render(request, 'browseBooks.html', context)
# def browse_books(request):
#     all_books = Book.objects.all().order_by('title')
#     by_availability = Book.objects.filter(is_available = True)
#     by_condition = Book.objects.filter(condition__isnull = False)
#     by_author = Book.objects.filter(author__isnull = False)

#     context = {
#         'books': all_books,
#         'by_availability': by_availability,
#         'by_condition': by_condition,
#         'by_author': by_author,
#         'page_title': 'Browse All Books',
#     }
#     return render(request, 'browseBooks.html', context)

@login_required(login_url='login')
def lending(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)
        if form.is_valid():
            book = form.save(commit=False)
            book.lender = request.user
            book.save()
            return redirect('dashboard')
    else:
        form = BookForm()

    return render(request, 'lending.html', {'form': form})

@login_required(login_url='login')
def borrow_book(request, book_id):
    book = get_object_or_404(Book, pk=book_id)
    if not book.is_available or book.lender == request.user:
        messages.error(request, "This book isn't available to borrow.")
        return redirect('browse_books')
    book.borrower = request.user
    book.is_available = False
    book.due_date = timezone.now().date() + timedelta(days=14)
    book.save()

    Notification.objects.create(
        user=request.user,
        book=book,
        #message=f'You have borrowed "{book.title}" from {book.lender.username}. It is due on {book.due_date}.'
    )
    # messages.success(request, f'You successfully borrowed "{book.title}"! A reminder has been created.')

    return redirect('dashboard')

@login_required(login_url='login')
def return_book(request, book_id):
    book = get_object_or_404(Book, pk=book_id)

    if book.borrower != request.user:
        #messages.error(request, f"You cannot return a book you didn't borrow.")
        return redirect('dashboard')

    if book.borrower is None:
        #messages.error(request, f"Error: '{book.title}' is not currently borrowed.")
        return redirect('dashboard')

    book.borrower = None
    book.is_available = True
    book.due_date = None
    book.save()

    from core.models import Notification
    Notification.objects.filter(book=book, user=request.user, is_read=False).update(is_read=True)

    #messages.info(request, f'Thank you for returning "{book.title}"! Notification updated.')
    return redirect('dashboard')

def user_logout(request):
    logout(request)
    return redirect('login')
