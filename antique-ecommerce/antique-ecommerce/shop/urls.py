from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('shop/', views.shop, name='shop'),
    path('cart/', views.cart_view, name='cart'),
    path('product/<int:id>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:id>/', views.add_to_cart, name='add_to_cart'),
    path('checkout/', views.checkout, name='checkout'),

     # Authentication routes
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    path('contact/', views.contact_view, name='contact'),

    path("profile/", views.profile_view, name="profile"),

    path('orders/', views.order_tracking, name='order_tracking'),

    path('order-history/', views.order_history, name='order_history'),

    path('admin-login/', views.admin_login, name='admin_login'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-orders/', views.admin_orders, name='admin_orders'),
    path('admin-products/', views.admin_products, name='admin_products'),
    path('admin-add/products/add/', views.add_product, name='add_product'),
    path('admin-categories/categories/', views.admin_categories, name='admin_categories'),
    path('admin-categories/edit/<int:id>/', views.edit_category, name='edit_category'),
    path('admin-categories/delete/<int:id>/', views.delete_category, name='delete_category'),
    path('admin-orders-delete/orders/delete/<int:order_id>/', views.delete_order, name='delete_order'),

    path('admin-delete/products/delete/<int:id>/', views.delete_product, name='delete_product'),
    path('admin-customers/', views.admin_customers, name='admin_customers'),
    path('edit-product/<int:id>/', views.edit_product, name='edit_product'),
    path('update-order-status/<int:order_id>/', views.update_order_status, name='update_order_status'),
    path('update-order-date/<int:order_id>/', views.update_order_date, name='update_order_date'),

    path('admin-logout/', views.admin_logout, name='admin_logout'),
]
