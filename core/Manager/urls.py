from django.urls import path
from . import index, login, logout, shop_audit, category, shop_manage
from core.Manager.order_manage import order_manage, force_cancel_order
from core.Manager.review_manage import review_manage, toggle_review_visibility
app_name = 'manager'

urlpatterns = [
    path('', index.index_view, name='index'),
    path('login/', login.login_view, name='login'),
    path('logout/', logout.logout_view, name='logout'),
    path('shop-audit/', shop_audit.shop_audit_view, name='shop_audit'),
    path('category/', category.category_view, name='category'),
    path('shops/', shop_manage.shop_manage, name='shop_manage'),
    path('shops/<int:shop_id>/toggle/', shop_manage.toggle_shop_status, name='toggle_shop_status'),
    path('products/<int:product_id>/takedown/', shop_manage.takedown_product, name='takedown_product'),
    path('orders/', order_manage, name='order_manage'),
    path('orders/<int:order_id>/force-cancel/', force_cancel_order, name='force_cancel_order'),
    path('reviews/', review_manage, name='review_manage'),
    path('reviews/<int:review_id>/toggle/', toggle_review_visibility, name='toggle_review_visibility'),
]