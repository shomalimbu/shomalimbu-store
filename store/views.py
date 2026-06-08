from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, get_object_or_404, redirect
from .models import Product, Category, UserProfile
def landing_page(request):
    if request.user.is_authenticated:
        if request.user.is_staff or request.user.is_superuser:
            return redirect('admin_dashboard')
        try:
            profile = request.user.userprofile
            if profile.role == 'seller':
                return redirect('seller_dashboard')
        except:
            pass
        return redirect('product_list')
    return render(request, 'store/landing.html')
def landing_page(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        try:
            profile = request.user.userprofile
            if profile.role == 'seller':
                return redirect('seller_dashboard')
        except:
            pass
        return redirect('product_list')
    return render(request, 'store/landing.html')
def product_list(request):
    query = request.GET.get('q', '')
    category_id = request.GET.get('category', '')
    categories = Category.objects.all()
    products = Product.objects.all()

    if query:
        products = products.filter(name__icontains=query)
    if category_id:
        products = products.filter(category__id=category_id)

    return render(request, 'store/product_list.html', {
        'products': products,
        'query': query,
        'categories': categories,
        'selected_category': category_id,
    })

def add_to_cart(request, product_id):
    cart = request.session.get('cart', {})
    cart[str(product_id)] = cart.get(str(product_id), 0) + 1
    request.session['cart'] = cart
    product = get_object_or_404(Product, id=product_id)
    if product.category:
        return redirect(f'/?category={product.category.id}')
    return redirect('product_list')

def cart_view(request):
    cart = request.session.get('cart', {})
    cart_products = []
    total = 0
    for product_id, quantity in cart.items():
        product = get_object_or_404(Product, id=product_id)
        subtotal = product.price * quantity
        total += subtotal
        cart_products.append({
            'product': product,
            'quantity': quantity,
            'subtotal': subtotal
        })
    return render(request, 'store/cart.html', {
        'cart_products': cart_products,
        'total': total
    })

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})
    if str(product_id) in cart:
        del cart[str(product_id)]
    request.session['cart'] = cart
    return redirect('cart')

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        role = request.POST.get('role', 'customer')
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user, role=role)
            login(request, user)
            return redirect('product_list')
    else:
        form = UserCreationForm()
    return render(request, 'store/register.html', {'form': form})

@login_required
def dashboard(request):
    total_products = Product.objects.count()
    total_customers = User.objects.count()
    cart = request.session.get('cart', {})
    cart_items = sum(cart.values())
    return render(request, 'store/dashboard.html', {
        'total_products': total_products,
        'total_customers': total_customers,
        'cart_items': cart_items,
    })

def about(request):
    return render(request, 'store/about.html')

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'store/product_detail.html', {'product': product})

@login_required
def seller_dashboard(request):
    try:
        profile = request.user.userprofile
        if profile.role != 'seller':
            return redirect('product_list')
    except:
        return redirect('product_list')
    products = Product.objects.filter(seller=request.user)
    return render(request, 'store/seller_dashboard.html', {
        'products': products,
    })

@login_required
def add_product(request):
    try:
        profile = request.user.userprofile
        if profile.role != 'seller':
            return redirect('product_list')
    except:
        return redirect('product_list')

    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        description = request.POST.get('description')
        discount = request.POST.get('discount', 0)
        rating = request.POST.get('rating', 0)
        image = request.FILES.get('image')
        product = Product(
            name=name,
            price=price,
            description=description,
            discount=discount,
            rating=rating,
            image=image,
            seller=request.user
        )
        product.save()
        return redirect('seller_dashboard')

    return render(request, 'store/add_product.html')

@login_required
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id, seller=request.user)
    if request.method == 'POST':
        product.name = request.POST.get('name')
        product.price = request.POST.get('price')
        product.description = request.POST.get('description')
        product.discount = request.POST.get('discount', 0)
        product.rating = request.POST.get('rating', 0)
        if request.FILES.get('image'):
            product.image = request.FILES.get('image')
        product.save()
        return redirect('seller_dashboard')
    return render(request, 'store/edit_product.html', {'product': product})

@login_required
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id, seller=request.user)
    product.delete()
    return redirect('seller_dashboard')
def custom_login(request):
    if request.method == 'POST':
        from django.contrib.auth import authenticate
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Redirect based on role
            if user.is_staff or user.is_superuser:
                return redirect('admin_dashboard')
            try:
                profile = user.userprofile
                if profile.role == 'seller':
                    return redirect('seller_dashboard')
                else:
                    return redirect('product_list')
            except:
                return redirect('product_list')
        else:
            return render(request, 'registration/login.html', {'error': 'Invalid username or password'})
    return render(request, 'registration/login.html')
@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        return redirect('product_list')
    
    total_products = Product.objects.count()
    total_customers = User.objects.count()
    total_categories = Category.objects.count()
    total_sellers = UserProfile.objects.filter(role='seller').count()
    recent_products = Product.objects.order_by('-created_at')[:5]
    
    return render(request, 'store/admin_dashboard.html', {
        'total_products': total_products,
        'total_customers': total_customers,
        'total_categories': total_categories,
        'total_sellers': total_sellers,
        'recent_products': recent_products,
    })