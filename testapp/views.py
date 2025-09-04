from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Book, Librarian, Transaction, UserProfile
from .serializers import BookSerializer, LibrarianSerializer, TransactionSerializer, UserSerializer, ReturnBookSerializer
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404
from django.db.models import Q
from django.utils import timezone

class UserCreate(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

class BookList(generics.ListCreateAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class BookDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class BookSearch(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        query = request.query_params.get('q', None)
        if query:
            books = Book.objects.filter(
                Q(title__icontains=query) |
                Q(author__icontains=query) |
                Q(isbn__icontains=query)
            )
            serializer = BookSerializer(books, many=True)
            return Response(serializer.data)
        else:
            return Response({"message": "Please provide a search query."}, status=status.HTTP_400_BAD_REQUEST)

class LibrarianList(generics.ListCreateAPIView):
    queryset = Librarian.objects.all()
    serializer_class = LibrarianSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class LibrarianDetail(generics.RetrieveUpdateDestroyAPIView):
    queryset = Librarian.objects.all()
    serializer_class = LibrarianSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

class TransactionCreate(generics.CreateAPIView):
    queryset = Transaction.objects.all()
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class TransactionList(generics.ListAPIView):
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)

class ReturnBook(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        transaction = get_object_or_404(Transaction, pk=pk, user=request.user)
        serializer = ReturnBookSerializer(data=request.data)
        if serializer.is_valid():
            return_date = serializer.validated_data['returnDate']
            transaction.returnDate = return_date
            transaction.book.status = Book.AVAILABLE
            transaction.book.save()
            transaction.calculate_fine()
            transaction.save()
            return Response({"message": "Book returned successfully", "fine": transaction.fine}, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ReportBorrowedBooks(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        if request.user.librarian: # Check if the user is a librarian
             borrowed_books = Book.objects.filter(status=Book.BORROWED)
             serializer = BookSerializer(borrowed_books, many=True)
             return Response(serializer.data)
        else:
             return Response({"message": "You are not authorized to view this report."}, status=status.HTTP_403_FORBIDDEN)