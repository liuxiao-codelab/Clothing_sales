from django.urls import path
from . import index, product, product_manage, order, shop_setting, review_manage

app_name = 'merchant'

urlpatterns = [
    path('', index.index_view, name='index'),
    path('product-publish/', product.product_publish_view, name='product_publish'),
    path('product-list/', product_manage.product_list_view, name='product_list'),
    path('product-toggle/<int:product_id>/', product_manage.product_toggle_view, name='product_toggle'),
    path('product-edit/<int:product_id>/', product_manage.product_edit_view, name='product_edit'),
    path('orders/', order.order_list_view, name='order_list'),
    path('settings/', shop_setting.shop_setting_view, name='shop_setting'),
    path('reviews/', review_manage.review_list_view, name='review_list'),
]