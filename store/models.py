from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('seller', 'Seller'),
        ('admin', 'Admin'),
    ]
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"

    def is_seller(self):
        return self.role == 'seller'

    def is_customer(self):
        return self.role == 'customer'

class Category(models.Model):
    name = models.CharField(max_length=200)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Categories'

class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    seller = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    discount = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text='Discount in %')
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    CATEGORY_KEYWORDS = {
        'Clothing': ['shirt', 'tshirt', 't-shirt', 'dress', 'trouser', 'jean', 'jacket', 'coat', 'skirt', 'blouse', 'hoodie', 'shorts', 'suit'],
        'Accessories': ['cap', 'hat', 'bag', 'wallet', 'belt', 'watch', 'sunglasses', 'necklace', 'bracelet', 'ring', 'earring', 'scarf'],
        'Home & Kitchen': ['mug', 'cup', 'plate', 'bowl', 'pot', 'pan', 'knife', 'spoon', 'fork', 'glass', 'towel', 'pillow', 'blanket'],
        'Electronics': ['phone', 'laptop', 'tablet', 'charger', 'cable', 'headphone', 'speaker', 'keyboard', 'mouse', 'camera'],
        'Shoes': ['shoe', 'boot', 'sandal', 'sneaker', 'heel', 'slipper', 'loafer'],
        'Beauty': ['cream', 'lotion', 'perfume', 'soap', 'shampoo', 'lipstick', 'makeup', 'moisturizer'],
    }

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.category:
            name_lower = self.name.lower()
            for category_name, keywords in self.CATEGORY_KEYWORDS.items():
                for keyword in keywords:
                    if keyword in name_lower:
                        category, created = Category.objects.get_or_create(name=category_name)
                        self.category = category
                        break
                if self.category:
                    break
        super().save(*args, **kwargs)

    def discounted_price(self):
        if self.discount > 0:
            return self.price - (self.price * self.discount / 100)
        return self.price

    def is_on_sale(self):
        return self.discount > 0

    def star_rating(self):
        return range(int(self.rating))


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='products/')

    def __str__(self):
        return f"Image for {self.product.name}"