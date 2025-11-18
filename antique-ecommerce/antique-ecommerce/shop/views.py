from django.shortcuts import render, get_object_or_404, redirect
from .models import *
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth.decorators import  login_required, user_passes_test
from django.views.decorators.cache import never_cache

from .forms import *

def signup_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        phone = request.POST['phone']
        province = request.POST['province']
        municipality = request.POST['municipality']
        barangay = request.POST['barangay']

        # Password match check
        if password != confirm_password:
            messages.error(request, 'Passwords do not match.')
            return redirect('signup')

        # Phone number validation
        if not phone.isdigit() or len(phone) != 11:
            messages.error(request, 'Phone number must be 11 digits.')
            return redirect('signup')

        # Username check
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('signup')

        # ✅ Create user
        user = User.objects.create_user(username=username, password=password)

        # Save extra info to user profile (optional step below)
        user.profile.phone = phone
        user.profile.province = province
        user.profile.municipality = municipality
        user.profile.barangay = barangay
        user.profile.save()

        login(request, user)
        return redirect('index')

    return render(request, 'shop/signup.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('index')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'shop/login.html')


def logout_view(request):
    logout(request)
    return redirect('index')

def index(request):
    """Homepage (landing page)"""
    return render(request, 'shop/index.html')

def shop(request):
    products = Product.objects.all().order_by('-date_added')
    return render(request, 'shop/home.html', {'products': products})

def product_detail(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, 'shop/product_detail.html', {'product': product})

def add_to_cart(request, id):
    product = get_object_or_404(Product, id=id)
    cart = request.session.get('cart', {})

    product_id = str(product.id)  # ✅ store as string key
    cart_item = cart.get(product_id, {
        'quantity': 0,
        'name': product.name,
        'price': str(product.price),
        'image': product.image.url,
    })

    cart_item['quantity'] += 1
    cart[product_id] = cart_item

    request.session['cart'] = cart
    request.session.modified = True
    return redirect('cart')


def cart_view(request):
    cart = request.session.get('cart', {})

    if request.method == "POST":
        product_id = request.POST.get("product_id")
        action = request.POST.get("action")
        selected_items = request.POST.getlist("selected_items")  # for later checkout use
        product_id = str(product_id)

        if product_id in cart:
            if action == "add":
                cart[product_id]["quantity"] += 1
            elif action == "minus":
                cart[product_id]["quantity"] -= 1
                # ✅ Remove product if quantity becomes 0 or less
                if cart[product_id]["quantity"] <= 0:
                    del cart[product_id]

        request.session["cart"] = cart
        request.session.modified = True
        return redirect("cart")

    # ✅ Compute subtotal for each item
    for product_id, item in cart.items():
        item["id"] = product_id
        item["subtotal"] = float(item["price"]) * item["quantity"]

    total = sum(item["subtotal"] for item in cart.values())
    return render(request, "shop/cart.html", {"cart": cart, "total": total})

@login_required
def checkout(request):
    cart = request.session.get('cart', {})
    total = sum(float(item['price']) * item['quantity'] for item in cart.values())
    user = request.user

    # Try to get user's profile (if it exists)
    profile = getattr(user, 'profile', None)

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method', 'gcash')

        # ✅ Create a new order record
        order = Order.objects.create(
            user=user,
            total_price=total,
            status="Pending"
        )

        # ✅ Create order items from the session cart
        for product_id, item in cart.items():
            try:
                product = Product.objects.get(id=product_id)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item["quantity"]
                )
            except Product.DoesNotExist:
                continue

        # ✅ Clear the cart after placing order
        request.session.pop('cart', None)

        if payment_method == 'cod':
            message = "Your order has been placed successfully with Cash on Delivery."
        else:
            message = "This is a demo GCash payment."

        return render(request, 'shop/checkout_success.html', {
            'message': message,
            'name': user.get_full_name() or user.username,
            'total': total,
        })

    # ✅ Pre-fill user info from the profile
    context = {
        'cart': cart,
        'total': total,
        'user': user,
        'profile': profile,
    }
    return render(request, 'shop/checkout.html', context)


def contact_view(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        subject = request.POST.get("subject")
        message = request.POST.get("message")

        full_message = f"From: {name}\nEmail: {email}\n\n{message}"

        try:
            send_mail(
                subject or "Message from AntiqueHub",
                full_message,
                settings.DEFAULT_FROM_EMAIL,
                ['chrizzchan98@gmail.com'],  # Your Gmail inbox here
                fail_silently=False,
            )
            messages.success(request, "✅ Your message has been sent successfully!")
        except Exception as e:
            messages.error(request, f"❌ Failed to send message: {e}")

        return redirect("contact")

    return render(request, "shop/contact.html")

@login_required
def profile_view(request):
    profile, created = Profile.objects.get_or_create(user=request.user)

    if request.method == "POST":
        profile.phone = request.POST.get("phone")
        profile.province = request.POST.get("province")
        profile.municipality = request.POST.get("municipality")
        profile.barangay = request.POST.get("barangay")
        profile.save()

        messages.success(request, "✅ Your profile has been updated successfully!")
        return redirect("profile")

    return render(request, "shop/profile.html", {"profile": profile})

@login_required
def order_tracking(request):
    # Get all orders by the logged-in user
    orders = Order.objects.filter(user=request.user).order_by('-date_ordered')
    return render(request, 'shop/order_tracking.html', {'orders': orders})

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-date_ordered')
    return render(request, 'shop/order_history.html', {'orders': orders})

def admin_login(request):
    # if user is already logged in and staff, go directly to dashboard
    if request.user.is_authenticated and request.user.is_staff:
        return redirect("admin_dashboard")
    
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None and user.is_staff:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect("admin_dashboard")
        else:
            messages.error(request, "Invalid credentials or not authorized.")
            return redirect("admin_login")

    return render(request, "shop/admin_login.html")
    


# $$$$$$$$$$$admin area code##########################
def is_admin(user):
    return user.is_superuser

@login_required(login_url='admin_login')
@user_passes_test(is_admin)
@never_cache
def admin_dashboard(request):
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(status='Pending').count()
    delivered_orders = Order.objects.filter(status='Delivered').count()
    total_products = Product.objects.count()
    recent_orders = Order.objects.order_by('-date_ordered')[:5]

    context = {
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'delivered_orders': delivered_orders,
        'total_products': total_products,
        'recent_orders': recent_orders,
    }
    return render(request, 'shop/admin_dashboard.html', context)

@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def admin_orders(request):
    orders = Order.objects.all().order_by('-date_ordered')

    if request.method == 'POST':
        order_id = request.POST.get('order_id')
        status = request.POST.get('status')
        delivery_date = request.POST.get('delivery_date')

        if order_id:
            order = get_object_or_404(Order, id=order_id)

            # ✅ Update status
            if status:
                order.status = status

                # 🔥 Automatically clear date if cancelled
                if status == "Cancelled":
                    order.delivery_date = None

            # ✅ Update delivery date only if not cancelled
            if delivery_date and status != "Cancelled":
                order.delivery_date = delivery_date

            order.save()
            messages.success(request, f"Order #{order.id} updated successfully!")
            return redirect('admin_orders')

    return render(request, 'shop/admin_orders.html', {'orders': orders})

@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def delete_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        order.delete()
        messages.success(request, f"Order #{order_id} has been deleted successfully!")
        return redirect('admin_orders')
    return redirect('admin_orders')

@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def admin_products(request):
    products = Product.objects.all().order_by('-id')
    return render(request, 'shop/admin_products.html', {'products': products})

@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def add_product(request):
    if request.method == "POST":
        name = request.POST.get('name')
        description = request.POST.get('description')
        price = request.POST.get('price')
        stock = request.POST.get('stock')
        image = request.FILES.get('image')
        category_id = request.POST.get('category')
        new_category_name = request.POST.get('new_category', '').strip()

        # Determine category
        category_obj = None
        if new_category_name:
            category_obj, created = Category.objects.get_or_create(name=new_category_name)
        elif category_id:
            category_obj = Category.objects.get(id=category_id)

        # Create product
        Product.objects.create(
            name=name,
            description=description,
            price=price,
            stock=stock,
            image=image,
            category=category_obj
        )

        messages.success(request, "✅ Product added successfully!")
        return redirect('admin_products')

    categories = Category.objects.all().order_by('name')
    return render(request, 'shop/add_product.html', {'categories': categories})


@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def edit_product(request, id):
    product = get_object_or_404(Product, id=id)

    # ✅ Get all category names directly from Category model
    categories_qs = Category.objects.all().values_list('name', flat=True)
    categories = sorted(set(cat.strip() for cat in categories_qs if cat.strip()))

    if request.method == 'POST':
        product.name = request.POST.get('name', '').strip()
        product.price = request.POST.get('price', 0)
        product.stock = request.POST.get('stock', 0)
        product.description = request.POST.get('description', '').strip()

        selected_category = request.POST.get('category', '').strip()
        new_category = request.POST.get('new_category', '').strip()

        if new_category:
            category_obj, _ = Category.objects.get_or_create(name=new_category)
            product.category = category_obj
        elif selected_category:
            category_obj = Category.objects.filter(name=selected_category).first()
            product.category = category_obj
        else:
            product.category = None

        if 'image' in request.FILES:
            product.image = request.FILES['image']

        product.save()
        return redirect('admin_products')

    return render(request, 'shop/edit_product.html', {
        'product': product,
        'categories': categories,
    })

@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def delete_product(request, id):
    product = get_object_or_404(Product, id=id)
    product.delete()
    messages.success(request, "Product deleted successfully!")
    return redirect('admin_products')

@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def admin_customers(request):
    from django.contrib.auth.models import User
    customers = User.objects.all().select_related('profile').order_by('username')
    return render(request, 'shop/admin_customers.html', {'customers': customers})

@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status:
            order.status = new_status
            # ✅ Auto-clear delivery date if cancelled
            if new_status == 'Cancelled':
                order.delivery_date = None
            order.save()
            messages.success(request, f'Order #{order.id} status updated to {new_status}.')
    return redirect('admin_orders')

@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def update_order_date(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        new_date = request.POST.get('delivery_date')
        # ✅ Prevent setting delivery date if order is cancelled
        if order.status != 'Cancelled':
            order.delivery_date = new_date if new_date else None
            order.save()
            messages.success(request, f"Delivery date for Order #{order.id} updated.")
        else:
            # If status is cancelled, clear the date instead
            order.delivery_date = None
            order.save()
            messages.info(request, f"Order #{order.id} is cancelled — delivery date cleared.")
    return redirect('admin_orders')


@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def admin_categories(request):
    categories = Category.objects.all().order_by('name')

    if request.method == 'POST':
        new_category = request.POST.get('new_category', '').strip()
        if new_category:
            if Category.objects.filter(name__iexact=new_category).exists():
                messages.warning(request, f'Category "{new_category}" already exists.')
            else:
                Category.objects.create(name=new_category)
                messages.success(request, f'New category "{new_category}" added successfully!')
        return redirect('admin_categories')

    return render(request, 'shop/admin_categories.html', {'categories': categories})

@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def edit_category(request, id):
    category = get_object_or_404(Category, id=id)

    if request.method == 'POST':
        new_name = request.POST.get('name', '').strip()
        if new_name:
            if Category.objects.filter(name__iexact=new_name).exclude(id=id).exists():
                messages.warning(request, f'Category "{new_name}" already exists.')
            else:
                category.name = new_name
                category.save()
                messages.success(request, f'Category updated successfully!')
                return redirect('admin_categories')

    return render(request, 'shop/edit_category.html', {'category': category})


# ✅ Delete Category
@login_required(login_url='admin_login')
@user_passes_test(is_admin)
def delete_category(request, id):
    category = get_object_or_404(Category, id=id)
    if request.method == 'POST':
        category.delete()
        messages.success(request, f'Category deleted successfully!')
        return redirect('admin_categories')

    return render(request, 'shop/confirm_delete_category.html', {'category': category})

def admin_logout(request):
    logout(request)
    return redirect('admin_login')