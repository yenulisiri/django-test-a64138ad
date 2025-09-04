from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import UserProfile, Book, Librarian, Transaction
import datetime

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.librarian = Librarian.objects.create(user=self.user, name="Lib", email="lib@example.com")
        self.book = Book.objects.create(
            title='Clean Code',
            author='Robert Cecil Martin',
            isbn='12345678905',
            status = Book.AVAILABLE
        )
        self.book2 = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='12345678906',
            status = Book.AVAILABLE
        )
        self.book3 = Book.objects.create(
            title='Test Book',
            author='Test Author',
            isbn='22345678906',
            status = Book.BORROWED
        )

        self.due_date = datetime.date.today() + datetime.timedelta(days=7)
        self.transaction = Transaction.objects.create(book=self.book2, user=self.user, dueDate=self.due_date)
        self.transaction_overdue = Transaction.objects.create(book=self.book2, user=self.user, dueDate=datetime.date.today() - datetime.timedelta(days=7))
        self.return_date = datetime.date.today() + datetime.timedelta(days=2)

    def test_user_create_view(self):
        url = reverse('user-create')
        data = {'username': 'newuser2', 'email': 'new2@example.com', 'password': 'newpassword2'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(User.objects.count(), 2)
        self.assertEqual(User.objects.get(username='newuser2').email, 'new2@example.com')

    def test_book_list_create_view(self):
        url = reverse('book-list')
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = {'title': 'New Book 2', 'author': 'New Author 2', 'isbn': '98765432110'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Book.objects.count(), 4)

    def test_book_detail_view(self):
        url = reverse('book-detail', args=[self.book.bookId])
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], 'Clean Code')

        data = {'title': 'Updated Book Title', 'author': 'New Author', 'isbn': '98765432111'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Book.objects.get(bookId=self.book.bookId).title, 'Updated Book Title')

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Book.objects.count(), 3)

    def test_book_search_view(self):
        url = reverse('book-search')
        self.client.force_authenticate(user=self.user)

        response = self.client.get(url + '?q=Clean Code')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['title'], 'Clean Code')

        response = self.client.get(url + '?q=NonExistent')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_librarian_list_create_view(self):
        url = reverse('librarian-list')
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

        data = {'user': self.user.id, 'name': 'New Librarian', 'email': 'newlib@example.com'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Librarian.objects.count(), 2)

    def test_librarian_detail_view(self):
        url = reverse('librarian-detail', args=[self.librarian.librarianId])
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Lib')

        data = {'user': self.user.id, 'name': 'Updated Librarian', 'email': 'updatelib@example.com'}
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Librarian.objects.get(librarianId=self.librarian.librarianId).name, 'Updated Librarian')

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Librarian.objects.count(), 0)

    def test_transaction_create_view_positive(self):
        url = reverse('transaction-create')
        self.client.force_authenticate(user=self.user)
        data = {'book': self.book.bookId, 'dueDate': self.due_date}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Transaction.objects.count(), 3)
        self.assertEqual(self.book.status, Book.BORROWED)

    def test_transaction_create_view_negative(self):
        self.book.status = Book.BORROWED
        self.book.save()
        url = reverse('transaction-create')
        self.client.force_authenticate(user=self.user)
        data = {'book': self.book.bookId, 'dueDate': self.due_date}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_transaction_list_view(self):
        url = reverse('my-transactions')
        self.client.force_authenticate(user=self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_return_book_view(self):
        url = reverse('return-book', args=[self.transaction_overdue.transactionId])
        self.client.force_authenticate(user=self.user)
        data = {'returnDate': self.return_date}
        response = self.client.post(url, data, format='json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Transaction.objects.get(transactionId=self.transaction_overdue.transactionId).returnDate, self.return_date)
        self.assertEqual(self.book2.status, Book.AVAILABLE)

    def test_return_book_view_invalid_data(self):
        url = reverse('return-book', args=[self.transaction.transactionId])
        self.client.force_authenticate(user=self.user)
        data = {'returnDate': 'invalid date'}
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_report_borrowed_books_view(self):
        url = reverse('report-borrowed-books')

        librarian_user = User.objects.create_user(username='librarian', password='testpassword')
        Librarian.objects.create(user=librarian_user, name='Librarian User', email='librarian@test.com')
        self.client.force_authenticate(user=librarian_user)

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

        non_librarian_user = User.objects.create_user(username='nonlibrarian', password='testpassword')
        self.client.force_authenticate(user=non_librarian_user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)