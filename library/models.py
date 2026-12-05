from django.db import models

# Create your models here.

# ---- Abstract class ---- 
class TimeStampModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta :
        abstract = True

# ---- Abstract Child class ---- 
class Category(TimeStampModel):
    name = models.CharField(max_length=100 , unique=True)
    description =  models.TextField(blank=True)
    slug = models.SlugField(unique=True)

    class Meta :
        db_table = 'Category_details'
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'
        ordering = ['name']

# ---- Multi-Model inheritance ----
class Person(models.Model):
    full_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=15 )

# ---- Multi-Model Child classes ----
class Author(Person):
    biography = models.TextField(blank=True)
    nationality = models.CharField(max_length=100)

class Member(Person):
    membership_number = models.CharField(max_length=20,unique=True)
    membership_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)

class Librarian(Person):
    employee_id = models.CharField(max_length=20 , unique=True )
    joining_date = models.DateField()
    designation = models.CharField(max_length=100)

# ---- Abstract Child class ---- 
class Book(TimeStampModel):
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=20 , unique=True)
    author = models.ForeignKey(Author , on_delete=models.PROTECT)
    category = models.ForeignKey(Category , on_delete=models.PROTECT)
    published_year = models.PositiveIntegerField()
    total_copies = models.PositiveIntegerField(default=1)
    available_copies = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = 'book_details'
        ordering = ['title']
        permissions = [
            ('can_add_book', 'Can Add Book'),
            ('can_update_book', 'Can Update Book'),
            ('can_remove_book', 'Can Remove Book'),
            ('can_manage_inventory', 'Can Manage Inventory'),
        ]
        indexes = [
            models.Index(
                fields=['category', 'published_year']
            )
        ]
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(total_copies__gte=0) &
                    models.Q(available_copies__gte=0) &
                    models.Q(
                        available_copies__lte=models.F('total_copies')
                    )
                ),
                name='valid_book_copy_counts'
            )
        ]


# ---- Custom Manager ---- 
class AvailableBookManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(available_copies__gt = 0)

class OutOfStockBookManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(available_copies__lte = 0)

# ---- Proxy Model ---- 
class AvailableBook(Book):
    objects = AvailableBookManager()

    class Meta:
        proxy = True 

class OutOfStockBook(Book):
    objects = OutOfStockBookManager()

    class Meta :
        proxy =True


# ---- Abstract Child Model ---- 
class Borrowing(TimeStampModel):
    class Status(models.TextChoices):
        Pending = 'pending' , 'Pending'
        Borrowed = 'borrowed' , 'Borrowed'
        Returned = 'returned' , 'Returned'

    member = models.ForeignKey(Member , on_delete=models.PROTECT)
    book = models.ForeignKey(Book , on_delete=models.PROTECT)
    borrowed_on = models.DateField()
    due_date = models.DateField()
    returned_on = models.DateField(null=True ,  blank=True)
    status = models.CharField(max_length=20 ,choices=Status.choices , default=Status.Pending)

    class Meta :
        db_table = 'Borrowing_Details'
        ordering = ['-borrowed_on']
        indexes = [models.Index(fields=['status'])]
        constraints = [
            models.CheckConstraint(
                condition = models.Q(due_date__gte = models.F('borrowed_on')) , 
                name = 'due_date_greater_than_borrowed_on'
            ),
            models.UniqueConstraint(
                fields=['member' , 'book'],
                condition = models.Q(status='borrowed'),
                name = 'unique_active_borrowing'
            )
            ]