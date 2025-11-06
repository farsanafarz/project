from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth import authenticate, login as auth_login,logout 
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth.hashers import make_password, check_password
from .models import User,Book,Transaction,BorrowRequest,Notification
from datetime import date,timedelta


# Create your views here.

def index(request):
    return render(request,'index.html')


def register_view(request):
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        password = request.POST.get('password')
        

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('register')
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered")
            return redirect('register')

        user = User.objects.create(
            username=username,
            email=email,
            phone=phone,
            password=make_password(password) 
            
        )
        messages.success(request, "Registration successful, login now.")
        return redirect("login")

    return render(request, 'register.html')




def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request,username=username, password=password)
        if user is not None:
            auth_login(request, user)  
            messages.success(request, f"welcome ,{user.username}!")
            if user.is_superuser or user.is_staff:
               return redirect('admin_dashboard')
            else:
               return redirect('home')
        
        else:
            messages.error(request, 'Invalid username or password')

    
    return render(request, 'login.html')

  

@login_required(login_url='login')  
def home_view(request):
    user = request.user  
    total_books = Book.objects.count()
    borrowed_books = Transaction.objects.filter(user=user, return_date__isnull=True).count()
    total_requests = BorrowRequest.objects.filter(user=user).count()
    notifications = Notification.objects.filter(user=user).order_by('-date_sent')[:5]
    borrowed_count=Transaction.objects.filter(user=request.user,return_date__isnull=True).count()

    context = {
        'user': user,
        'total_books': total_books,
        'borrowed_books': borrowed_books,
        'total_requests': total_requests,
        'notifications': notifications,
        'borrowed_count':borrowed_count,
    }

    return render(request, 'home.html', context)

def user_books(request):
    query = request.GET.get('q')  
    books = Book.objects.all()

    if query:
        books = books.filter(
            title__icontains=query
        ) | books.filter(
            author__icontains=query
        ) | books.filter(
            category__icontains=query
        )

    return render(request, 'user_books.html', {'books': books, 'query': query})

@login_required(login_url='login')
def my_requests(request):
    user = request.user
    requests_list = BorrowRequest.objects.filter(user=user).select_related('book')
    return render(request, 'my_requests.html', {'requests': requests_list})

@login_required(login_url='login')  
def my_books(request):
    user = request.user 
    transactions = Transaction.objects.filter(user=user)
    return render(request, 'my_books.html', {'transactions': transactions})


@login_required(login_url='login')
def my_notifications(request):
    user = request.user  # get the currently logged-in user
    notifications = Notification.objects.filter(user=user).order_by('-date_sent')
    return render(request, 'my_notifications.html', {'notifications': notifications})


def user_logout(request):
    request.session.flush()
    messages.success(request, "You have logged out successfully.")
    return redirect('login')



def admin_dashboard(request):
    total_books = Book.objects.count()
    total_users = User.objects.count()
    pending_requests = BorrowRequest.objects.filter(status='Pending').count()
    total_transactions = BorrowRequest.objects.filter(status='Approved').count()
    return render(request, 'admin_dashboard.html', {
        'total_books': total_books,
        'total_users': total_users,
        'pending_requests': pending_requests,
        'total_transactions': total_transactions
    })

def manage_books(request):
    books = Book.objects.all()
    return render(request, 'manage_book.html', {'books': books})

def add_book(request):
    if request.method == "POST":
        title = request.POST['title']
        author = request.POST['author']
        category = request.POST['category']
        quantity = request.POST['quantity']
        Book.objects.create(title=title, author=author, category=category, quantity=quantity)
        return redirect('manage_books')
    return render(request, 'add_book.html')

def edit_book(request, id):
    book = get_object_or_404(Book, id=id)
    if request.method == "POST":
        book.title = request.POST['title']
        book.author = request.POST['author']
        book.category = request.POST['category']
        book.quantity = request.POST['quantity']
        book.save()
        return redirect('manage_books')
    return render(request, 'edit_book.html', {'book': book})

def delete_book(request, id):
    book = get_object_or_404(Book, id=id)
    book.delete()
    return redirect('manage_books')

def manage_users(request):
    users = User.objects.all()
    return render(request, 'manage_users.html', {'users': users})

def manage_requests(request):
    requests_list = BorrowRequest.objects.all()
    return render(request, 'manage_requests.html', {'requests': requests_list})

def approve_request(request, id):
    req = get_object_or_404(BorrowRequest, id=id)
    req.status = 'Approved'
    req.save()
    Notification.objects.create(user=req.user, message=f"Your request for '{req.book.title}' is approved.")
    return redirect('manage_requests')

def reject_request(request, id):
    req = get_object_or_404(BorrowRequest, id=id)
    req.status = 'Rejected'
    req.save()
    Notification.objects.create(user=req.user, message=f"Your request for '{req.book.title}' was rejected.")
    return redirect('manage_requests')

def send_notification(request):
    if request.method == "POST":
        user_id = request.POST['user']
        message = request.POST['message']
        user = User.objects.get(id=user_id)
        Notification.objects.create(user=user, message=message)
        return redirect('admin_dashboard')
    users = User.objects.all()
    return render(request, 'send_notification.html', {'users': users})

@login_required(login_url='login')
def request_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)
    BorrowRequest.objects.create(user=request.user, book=book, status='Pending')
    messages.success(request, f'Book request for "{book.title}" submitted successfully!')
    return redirect('my_requests')

@login_required
def my_borrowed_books(request):
    borrowed_books = Transaction.objects.filter(user=request.user, return_date__isnull=True)
    return render(request, 'my_borrowed_books.html', {'borowed_books': borrowed_books})

# Borrow a book
@login_required
def borrow_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    # Check if book is available
    if book.quantity > 0:
        # Check if user already borrowed this book and not returned
        already_borrowed = Transaction.objects.filter(
            user=request.user, book=book, return_date__isnull=True
        ).exists()

        if not already_borrowed:
            due_date = date.today() + timedelta(days=7)
            Transaction.objects.create(
                user=request.user,
                book=book,
                due_date=due_date
            )
            book.quantity -= 1
            book.save()

    return redirect('my_borrowed_books')
# Return a book
@login_required
def return_book(request, transaction_id):
    transaction = get_object_or_404(Transaction, id=transaction_id)
    if transaction.return_date is None:
        today = date.today()
        transaction.return_date = today
        # Fine calculation
        if today > transaction.due_date:
            days_overdue = (today - transaction.due_date).days
            transaction.fine_amount = days_overdue * 5  # ₹5 per day
        transaction.save()

        # Increase book quantity
        transaction.book.quantity += 1
        transaction.book.save()

    return redirect('my_borrowed_books')
