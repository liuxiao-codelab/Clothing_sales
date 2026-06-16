from django.urls import path

# 导入我们拆分好的各个功能模块
from . import login, register, index, logout, profile, apply_shop, product, checkout, order, cart, review

app_name = 'user'

urlpatterns = [
    path('login/', login.login_view, name='login'),
    path('register/', register.register_view, name='register'),
    path('', index.index_view, name='index'),
    path('logout/', logout.logout_view, name='logout'),
    path('profile/', profile.profile_view, name='profile'),
    path('apply-shop/', apply_shop.apply_shop_view, name='apply_shop'),
    path('product/<int:product_id>/', product.product_detail_view, name='product_detail'),
    path('purchase-dispatch/', checkout.purchase_dispatch_view, name='purchase_dispatch'),
    path('checkout/', checkout.checkout_view, name='checkout'),
    path('create-order/', order.create_order_view, name='create_order'),
    path('orders/', order.order_list_view, name='order_list'),
    path('cart/', cart.cart_view, name='cart'),
    path('cart/update/', cart.update_cart_view, name='update_cart'),
    path('review/submit/<int:order_id>/', review.review_submit_view, name='review_submit'),
]