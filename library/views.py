from django.shortcuts import render
from .models import (
    Category,
    Person,
    Author,
    Member,
    Librarian,
    Book,
    Borrowing,
    AvailableBook,
    OutOfStockBook
)

# Create your views here.
def library_dashboard(request):
    categories = Category.objects.all()
    authors = Author.objects.prefetch_related('book_set')
    members = Member.objects.prefetch_related('borrowing_set')
    librarians = Librarian.objects.all()

    books = Book.objects.select_related(
        'author','category'
    )

    borrowings = Borrowing.objects.select_related(
        'member','book','book__category','book__author'
    )

    return render(request, 'dashboard.html', {
        'categories': categories,
        'authors': authors,
        'members': members,
        'librarians': librarians,
        'books': books,
        'borrowings': borrowings,
    })