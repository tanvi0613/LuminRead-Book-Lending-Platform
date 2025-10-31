from django import forms
from .models import Book 

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title', 'author', 'publication_year', 'condition', 'cover_image', 'short_description'] 
        
        labels = {
            'cover_image': 'Book Cover Photo',
            'short_description': 'Description',
            'publication_year': 'Publication Year',
            'condition': 'Book Condition',
        }
        widgets = {
            'short_description': forms.Textarea(attrs={'rows': 4}),
        }