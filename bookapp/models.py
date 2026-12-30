from django.db import models


class User(models.Model):

    ROLE_CHOICES = (
        ('user', 'Normal User'),
        ('admin', 'Admin'),
    )

    STATUS_CHOICES = (
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('blocked', 'Blocked'),
    )

    user_id = models.AutoField(primary_key=True)
    user_name = models.CharField(max_length=30)
    email = models.EmailField()
    password = models.CharField(max_length=130)

    role = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default='user'
    )

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='active'
    )

    def __str__(self):
        return self.user_name

    
class UserProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )
    profile_image = models.ImageField(
        upload_to='profile/',
        null=True,
        blank=True
    )
    phone = models.CharField(max_length=15, blank=True)
    bio = models.TextField(blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.user.user_name
    
class Category(models.Model):
    category_id=models.AutoField(primary_key=True)
    category_name=models.CharField(max_length=30)
    def __str__(self):
        return self.category_name
    
class Book(models.Model):
    book_id=models.AutoField(primary_key=True)
    book_title=models.CharField(max_length=30)
    book_description=models.TextField()
    book_price=models.IntegerField()
    book_pdf=models.FileField(upload_to='pdf/',null=True,blank=True)
    book_image=models.ImageField(upload_to='image/',null=True,blank=True)
    status=models.CharField(max_length=30,default="active")
    
    author=models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    category_details=models.ForeignKey(
        Category,
        on_delete=models.CASCADE
    )
    def __str__(self):
        return self.book_title
    

class Cart(models.Model):
    book_details=models.ForeignKey(
        Book,
        on_delete=models.CASCADE
    )
    user=models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    quantity=models.IntegerField(default=1)
    total_price=models.IntegerField()
    def __str__(self):
        return self.book_details
    
class Purchase(models.Model):
    purchase_id=models.AutoField(primary_key=True)
    purchase_date=models.DateField(auto_now_add=True)
    book_details=models.ForeignKey(
        Book,
        on_delete=models.CASCADE
    )
    user_details=models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    quantity=models.IntegerField(default=1)
    total_price=models.IntegerField()
    
class Ratings(models.Model):
    rating=models.IntegerField()
    review=models.CharField(max_length=40)
    user_details=models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    book_details=models.ForeignKey(
        Book,
        on_delete=models.CASCADE
    )

class Reporting(models.Model):
    book_details=models.ForeignKey(
        Book,
        on_delete=models.CASCADE
    )
    user_details=models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    reason=models.TextField()
    

