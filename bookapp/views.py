
from django.shortcuts import render, redirect, get_object_or_404
from django.http import FileResponse
from django.db.models import Sum

from .models import (
    User, Book, Category, Cart, Purchase,
    Ratings, Reporting, UserProfile
)


# ---------------- ADMIN DASHBOARD ----------------

def admin_dashboard(req):

    if 'admin' in req.session:

        admin = User.objects.get(
            user_name=req.session['admin'],
            role='admin'
        )

        users = User.objects.filter(
            role='user'
        ).order_by('-user_id')

        books = Book.objects.select_related(
            'author', 'category_details'
        ).order_by('-book_id')

        purchases = Purchase.objects.select_related(
            'user_details', 'book_details'
        ).order_by('-purchase_date')

        categories = Category.objects.all()

        ratings = Ratings.objects.select_related(
            'user_details', 'book_details'
        ).order_by('-id')

        reports = Reporting.objects.select_related(
            'user_details', 'book_details'
        ).order_by('-id')

        total_users = users.count()
        total_books = books.count()
        total_purchases = purchases.count()
        total_categories = categories.count()
        total_reports = reports.count()
        total_reviews = ratings.count()

        total_revenue = purchases.aggregate(
            total=Sum('total_price')
        )['total'] or 0

        recent_purchases = purchases[:5]

        return render(req, 'admin_dashboard.html', {
            'admin': admin,
            'users': users,
            'books': books,
            'purchases': purchases,
            'categories': categories,
            'ratings': ratings,
            'reports': reports,
            'total_users': total_users,
            'total_books': total_books,
            'total_purchases': total_purchases,
            'total_categories': total_categories,
            'total_reports': total_reports,
            'total_reviews': total_reviews,
            'total_revenue': total_revenue,
            'recent_purchases': recent_purchases
        })

    return redirect('login')

def change_user_status(req, id):

    if 'admin' in req.session:

        user = get_object_or_404(User, user_id=id)

        if req.method == "POST":

            status = req.POST.get('status')

            if status in ['active', 'inactive', 'blocked']:

                user.status = status
                user.save()

        return redirect('admin_dashboard')

    return redirect('login')

def remove_user(req, id):

    if 'admin' in req.session:

        if req.method == "POST":

            user = get_object_or_404(User, user_id=id)
            user.delete()

        return redirect('admin_dashboard')

    return redirect('login')

def unblock_book(req, id):

    if 'admin' in req.session:

        if req.method == "POST":

            book = get_object_or_404(Book, book_id=id)
            book.status = 'active'
            book.save()

        return redirect('admin_dashboard')

    return redirect('login')

def remove_book(req, id):

    if 'admin' in req.session:

        if req.method == "POST":

            book = get_object_or_404(Book, book_id=id)
            book.delete()

        return redirect('admin_dashboard')

    return redirect('login')

def block_book(req, id):

    if 'admin' in req.session:

        if req.method == "POST":

            book = Book.objects.get(book_id=id)

            book.status = 'blocked'
            book.save()

        return redirect('admin_dashboard')

    return redirect('login')
# ---------------- HOME PAGE ----------------
def home(req):

    data = Book.objects.filter(status="active")
    categories = Category.objects.all()

    search = req.GET.get('search')
    category = req.GET.get('category')
    rating_search = req.GET.get('rating')
    price_search = req.GET.get('book_price')

    if search:
        data = data.filter(book_title__icontains=search)

    if category:
        data = data.filter(category_details__category_id=category)

    if price_search:
        data = data.filter(book_price=price_search)

    if rating_search:
        data = data.filter(
            ratings__rating=rating_search
        ).distinct()

    return render(req, "home.html", {
        "data": data,
        "categories": categories,
        "price_search": price_search,
        "rating_search": rating_search
    })

# ---------------- USER REGISTRATION ----------------

def User_register(req):

    if req.method == "POST":

        user_name = req.POST.get("user_name")
        email = req.POST.get("email")
        password = req.POST.get("password")

        user_obj = User()
        user_obj.user_name = user_name
        user_obj.email = email
        user_obj.password = password
        user_obj.save()
    
        return redirect('/')

    return render(req, "user_register.html")
def delete_user(req, id):

    if 'admin' in req.session and req.method == "POST":

        user = User.objects.filter(
            user_id=id,
            role='user'
        ).first()

        if user:
            user.delete()

    return redirect('admin_dashboard')

def admin_book_status(req, id):

    if 'admin' in req.session and req.method == "POST":

        status = req.POST.get('status')

        if status in ['active', 'blocked', 'removed']:

            book = Book.objects.filter(
                book_id=id
            ).first()

            if book:
                book.status = status
                book.save()

    return redirect('admin_dashboard')

# ---------------- USER LOGIN ----------------

def login(req):

    if req.method == "POST":

        log_username = req.POST.get("user_name")
        log_password = req.POST.get("password")

        data = User.objects.filter(
            user_name=log_username,
            password=log_password
        ).first()

        if data:

            if data.status != 'active':
                return render(req, "login.html", {
                    "error": "Your account is inactive or blocked. Contact admin."
                })

            if data.role == 'admin':
                req.session['admin'] = data.user_name
                return redirect('admin_dashboard')

            elif data.role == 'user':
                req.session['user'] = data.user_name
                return redirect('userprofile')

        return render(req, "login.html", {
            "error": "Invalid username or password."
        })

    return render(req, "login.html")


# ---------------- ADMIN: DELETE USER ----------------

def delete_user(req, id):

    if 'admin' in req.session and req.method == "POST":

        user = User.objects.filter(
            user_id=id,
            role='user'
        ).first()

        if user:
            user.delete()

        return redirect('admin_dashboard')

    return redirect('login')


# ---------------- BOOK DETAILS ----------------

def book_detail(req, id):

    data = get_object_or_404(Book, book_id=id)

    ratings = Ratings.objects.filter(book_details=data)

    has_purchased = False
    is_author = False

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        if data.author == user:
            is_author = True

        has_purchased = Purchase.objects.filter(
            user_details=user,
            book_details=data
        ).exists()

    return render(req, "book_detail.html", {
        "data": data,
        "ratings": ratings,
        "has_purchased": has_purchased,
        "is_author": is_author
    })


# ---------------- READ BOOK ----------------

def read_book(req, id):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        book = get_object_or_404(Book, book_id=id)

        if not book.book_pdf:
            return redirect('book_detail', id=id)

        if book.author == user:

            return FileResponse(
                book.book_pdf.open('rb'),
                content_type='application/pdf'
            )

        purchase = Purchase.objects.filter(
            user_details=user,
            book_details=book
        ).exists()

        if purchase:

            return FileResponse(
                book.book_pdf.open('rb'),
                content_type='application/pdf'
            )

        return redirect('book_detail', id=id)

    return redirect('login')


# ---------------- DOWNLOAD BOOK ----------------

def download_book(req, id):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        book = get_object_or_404(Book, book_id=id)

        if not book.book_pdf:
            return redirect('book_detail', id=id)

        if book.author == user:

            return FileResponse(
                book.book_pdf.open('rb'),
                as_attachment=True,
                filename=book.book_title + '.pdf'
            )

        purchase = Purchase.objects.filter(
            user_details=user,
            book_details=book
        ).exists()

        if purchase:

            return FileResponse(
                book.book_pdf.open('rb'),
                as_attachment=True,
                filename=book.book_title + '.pdf'
            )

        return redirect('book_detail', id=id)

    return redirect('login')


# ---------------- USER PROFILE ----------------

def userprofile(req):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        profile, created = UserProfile.objects.get_or_create(
            user=user
        )

        # My uploaded books
        my_books = Book.objects.filter(
            author=user
        )

        # My purchased books - remove duplicate books
        purchases = Purchase.objects.filter(
            user_details=user
        ).select_related(
            'book_details'
        ).order_by('-purchase_date')

        my_purchases = []
        seen_books = set()

        for purchase in purchases:

            if purchase.book_details_id not in seen_books:

                my_purchases.append(purchase)
                seen_books.add(purchase.book_details_id)

        # My cart
        my_cart = Cart.objects.filter(
            user=user
        )

        # My ratings
        my_ratings = Ratings.objects.filter(
            user_details=user
        )

        # My reports
        my_reports = Reporting.objects.filter(
            user_details=user
        )

        # Buyer details and earnings
        buyer_details = []
        total_earnings = 0

        for book in my_books:

            purchases = Purchase.objects.filter(
                book_details=book
            ).select_related(
                'user_details'
            ).order_by('-purchase_date')

            total_buyers = purchases.values(
                'user_details'
            ).distinct().count()

            book_earnings = purchases.aggregate(
                total=Sum('total_price')
            )['total'] or 0

            total_copies = purchases.aggregate(
                total=Sum('quantity')
            )['total'] or 0

            total_earnings += book_earnings

            buyer_details.append({
                'book': book,
                'purchases': purchases,
                'total_buyers': total_buyers,
                'book_earnings': book_earnings,
                'total_copies': total_copies
            })

        return render(req, "userprofile.html", {

            "user": user,
            "profile": profile,

            "my_books": my_books,
            "my_purchases": my_purchases,
            "my_cart": my_cart,
            "my_ratings": my_ratings,
            "my_reports": my_reports,

            "buyer_details": buyer_details,
            "total_earnings": total_earnings

        })

    return redirect('login')


# ---------------- UPDATE BOOK ----------------

def update_book(req, id):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        book = get_object_or_404(
            Book,
            book_id=id,
            author=user
        )

        if req.method == "POST":

            book.book_title = req.POST.get("book_title")
            book.book_description = req.POST.get("book_description")
            book.book_price = req.POST.get("book_price")

            book.category_details = Category.objects.get(
                category_id=req.POST.get("category")
            )

            if req.FILES.get("book_image"):
                book.book_image = req.FILES.get("book_image")

            if req.FILES.get("book_pdf"):
                book.book_pdf = req.FILES.get("book_pdf")

            book.save()

            return redirect("userprofile")

        category = Category.objects.all()

        return render(req, "update.html", {
            "book": book,
            "category": category
        })

    return redirect("login")


# ---------------- ADD BOOK ----------------

def book_add(req):

    if 'user' in req.session:

        if req.method == "POST":

            book_title = req.POST.get("book_title")
            book_description = req.POST.get("book_description")
            book_price = req.POST.get("book_price")

            book_pdf = req.FILES.get("book_pdf")
            book_image = req.FILES.get("book_image")

            category_id = req.POST.get("category")

            author = User.objects.get(
                user_name=req.session['user']
            )

            category = Category.objects.get(
                category_id=category_id
            )

            book_obj = Book()
            book_obj.book_title = book_title
            book_obj.book_description = book_description
            book_obj.book_price = book_price
            book_obj.book_pdf = book_pdf
            book_obj.book_image = book_image
            book_obj.author = author
            book_obj.category_details = category
            book_obj.status = "active"

            book_obj.save()

            return redirect("/")

        category = Category.objects.all()

        return render(req, "book_add.html", {
            "category": category
        })

    return redirect("login")


# ---------------- ADD TO CART ----------------

def add_to_cart(req, id):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        book = get_object_or_404(Book, book_id=id)

        # Check book availability
        if book.status != "active" or book.author == user:
            return redirect('home')

        # Check whether the user already purchased this book
        already_purchased = Purchase.objects.filter(
            user_details=user,
            book_details=book
        ).exists()

        if already_purchased:
            return redirect('book_detail', id=id)

        # Check whether the book is already in the cart
        already_in_cart = Cart.objects.filter(
            user=user,
            book_details=book
        ).exists()

        if not already_in_cart:

            Cart.objects.create(
                user=user,
                book_details=book,
                quantity=1,
                total_price=book.book_price
            )

        return redirect('view_cart')

    return redirect('login')


# ---------------- VIEW CART ----------------

def view_cart(req):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        data = Cart.objects.filter(user=user)

        return render(req, "cart.html", {
            "data": data
        })

    return redirect('login')


# ---------------- UPDATE BOOK STATUS ----------------

def book_status(req, id):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        # Author can update only their own book
        book = get_object_or_404(
            Book,
            book_id=id,
            author=user
        )

        if req.method == "POST":

            status = req.POST.get('status')

            # Author can choose any of these three statuses
            if status in ['active', 'inactive', 'blocked']:

                book.status = status
                book.save()

        return redirect('userprofile')

    return redirect('login')


# ---------------- PURCHASE SUCCESS ----------------

def purchase_success(req, id):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        book = get_object_or_404(Book, book_id=id)

        purchase = Purchase.objects.filter(
            user_details=user,
            book_details=book
        ).exists()

        if purchase:

            return render(req, "purchase_success.html", {
                "data": book
            })

    return redirect('login')


# ---------------- MY PURCHASES ----------------

def my_purchases(req):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        data = Purchase.objects.filter(
            user_details=user
        )

        return render(req, "my_purchases.html", {
            "data": data
        })

    return redirect("login")


def edit_profile(req):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        profile, created = UserProfile.objects.get_or_create(
            user=user
        )

        if req.method == "POST":

            new_username = req.POST.get("user_name")
            new_email = req.POST.get("email")

            # Check whether another user already has this username
            username_exists = User.objects.filter(
                user_name=new_username
            ).exclude(user_id=user.user_id).exists()

            if username_exists:
                return render(req, "edit_profile.html", {
                    "user": user,
                    "profile": profile,
                    "error": "Username already exists."
                })

            user.user_name = new_username
            user.email = new_email
            user.save()

            # Update session if username changes
            req.session['user'] = user.user_name

            profile.phone = req.POST.get("phone")
            profile.bio = req.POST.get("bio")
            profile.address = req.POST.get("address")

            if req.FILES.get("profile_image"):
                profile.profile_image = req.FILES.get("profile_image")

            profile.save()

            return redirect('userprofile')

        return render(req, "edit_profile.html", {
            "user": user,
            "profile": profile
        })

    return redirect('login')

# ---------------- ADD RATING ----------------

def add_rating(req, id):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        book = get_object_or_404(Book, book_id=id)

        if req.method == "POST":

            rating = req.POST.get("rating")
            review = req.POST.get("review")

            rating_obj = Ratings()
            rating_obj.rating = rating
            rating_obj.review = review
            rating_obj.user_details = user
            rating_obj.book_details = book

            rating_obj.save()

            return redirect('book_detail', id=id)

        return render(req, "rating.html", {
            "book": book
        })

    return redirect('login')


# ---------------- VIEW RATINGS ----------------

def view_ratings(req, id):

    book = get_object_or_404(Book, book_id=id)

    ratings = Ratings.objects.filter(
        book_details=book
    )

    has_purchased = False
    is_author = False

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        is_author = (book.author == user)

        has_purchased = Purchase.objects.filter(
            user_details=user,
            book_details=book
        ).exists()

    return render(req, "book_detail.html", {
        "data": book,
        "ratings": ratings,
        "has_purchased": has_purchased,
        "is_author": is_author
    })


# ---------------- REPORT BOOK ----------------

def reporting(req, id):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        book = get_object_or_404(Book, book_id=id)

        if req.method == "POST":

            reason = req.POST.get("reason")

            reporting_obj = Reporting()
            reporting_obj.reason = reason
            reporting_obj.user_details = user
            reporting_obj.book_details = book

            reporting_obj.save()

            # Count different users who reported this book
            report_count = Reporting.objects.filter(
                book_details=book
            ).values('user_details').distinct().count()

            # Automatically block the book after 5 reports
            if report_count >= 5:

                book.status = 'blocked'
                book.save()

            return redirect("book_detail", id=id)

        return render(req, "report.html", {
            "book": book
        })

    return redirect("login")


# ---------------- DELETE BOOK ----------------

def delete_book(req, id):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        book = get_object_or_404(
            Book,
            book_id=id,
            author=user
        )

        book.delete()

        return redirect('userprofile')

    return redirect('login')


# ---------------- PURCHASE BOOK ----------------

# ---------------- PURCHASE BOOK ----------------

def purchase_function(req, id):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        book = get_object_or_404(Book, book_id=id)

        # Author cannot purchase their own book
        if book.author == user:
            return redirect('book_detail', id=id)

        # Check whether the user already purchased this book
        already_purchased = Purchase.objects.filter(
            user_details=user,
            book_details=book
        ).exists()

        if already_purchased:

            # Remove any old cart entry for this book
            Cart.objects.filter(
                user=user,
                book_details=book
            ).delete()

            return redirect('book_detail', id=id)

        # Only active books can be purchased
        if book.status != "active":
            return redirect('home')

        if req.method == "POST":

            purchase_obj = Purchase()

            purchase_obj.book_details = book
            purchase_obj.user_details = user

            # One digital book per customer
            purchase_obj.quantity = 1
            purchase_obj.total_price = book.book_price

            purchase_obj.save()

            # Remove book from cart after purchase
            Cart.objects.filter(
                user=user,
                book_details=book
            ).delete()

            return redirect(
                'purchase_success',
                id=book.book_id
            )

        return render(req, "purchase.html", {
            "data": book
        })

    return redirect('login')


# ---------------- REMOVE FROM CART ----------------

def remove_from_cart(req, id):

    if 'user' in req.session:

        user = User.objects.get(
            user_name=req.session['user']
        )

        data = get_object_or_404(
            Cart,
            id=id,
            user=user
        )

        data.delete()

        return redirect('view_cart')

    return redirect('login')


# ---------------- LOGOUT ----------------

def logout(req):

    req.session.flush()

    return redirect('home')


