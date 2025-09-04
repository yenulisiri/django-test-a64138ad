from django.urls import path
from . import views

urlpatterns = [
    path('users/', views.UserCreate.as_view(), name='user-create'),
    path('books/', views.BookList.as_view(), name='book-list'),
    path('books/<int:pk>/', views.BookDetail.as_view(), name='book-detail'),
    path('books/search/', views.BookSearch.as_view(), name='book-search'),
    path('librarians/', views.LibrarianList.as_view(), name='librarian-list'),
    path('librarians/<int:pk>/', views.LibrarianDetail.as_view(), name='librarian-detail'),
    path('transactions/', views.TransactionCreate.as_view(), name='transaction-create'),
    path('my-transactions/', views.TransactionList.as_view(), name='my-transactions'),
    path('transactions/<int:pk>/return/', views.ReturnBook.as_view(), name='return-book'),
    path('reports/borrowed-books/', views.ReportBorrowedBooks.as_view(), name='report-borrowed-books'),
]