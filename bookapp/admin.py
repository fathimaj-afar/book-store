from django.contrib import admin
from .models import User
from .models import Book
from .models import Category
from .models import Cart
from .models import Purchase
from .models import Ratings
from .models import Reporting

admin.site.register(User)
admin.site.register(Book)
admin.site.register(Category)
admin.site.register(Cart)
admin.site.register(Purchase)
admin.site.register(Ratings)
admin.site.register(Reporting)