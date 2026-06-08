from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('store/', views.product_list, name='product_list'),
    path('login/', views.custom_login, name='custom_login'),
    path('product/<int:product_id>/', views.product_detail, name='product_detail'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('remove-from-cart/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('register/', views.register, name='register'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('about/', views.about, name='about'),
    path('seller/', views.seller_dashboard, name='seller_dashboard'),
    path('seller/add/', views.add_product, name='add_product'),
    path('seller/edit/<int:product_id>/', views.edit_product, name='edit_product'),
    path('seller/delete/<int:product_id>/', views.delete_product, name='delete_product'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
]