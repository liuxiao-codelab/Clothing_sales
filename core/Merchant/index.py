import json
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from core.models import Product, Order, OrderItem


@login_required(login_url='user:login')
def index_view(request):
    """商家后台首页 (Dashboard) - 南丁格尔玫瑰图 + 订单环形图"""

    if request.user.role != 1:
        return redirect('user:index')

    shop = request.user.shop

    # ================= 1. 核心数据统计 =================
    product_count = Product.objects.filter(shop=shop, is_active=True).count()
    order_count = Order.objects.filter(shop=shop).count()
    pending_orders_count = Order.objects.filter(shop=shop, status=2).count()

    revenue_data = Order.objects.filter(shop=shop).exclude(status=5).aggregate(total=Sum('total_amount'))
    total_revenue = revenue_data['total'] if revenue_data['total'] is not None else 0.00

    # ================= 2. 图表数据1：销售类目营收占比 (南丁格尔玫瑰图) =================
    # 获取本店所有未取消订单中的商品明细
    valid_items = OrderItem.objects.filter(order__shop=shop).exclude(order__status=5).select_related(
        'sku__product__category')

    category_revenue_dict = {}
    for item in valid_items:
        # 尝试获取类目名称，如果有父类目，展示 "父类-子类" 会更好看
        cat = item.sku.product.category
        if cat.parent:
            cat_name = f"{cat.parent.name}-{cat.name}"
        else:
            cat_name = cat.name if cat else "未知类目"

        # 累加该类目的销售额：单价 * 数量
        revenue = float(item.price * item.quantity)
        category_revenue_dict[cat_name] = category_revenue_dict.get(cat_name, 0.0) + revenue

    category_data = []
    for name, value in category_revenue_dict.items():
        category_data.append({'value': round(value, 2), 'name': name})

    # 按销售额从高到低排序，玫瑰图展示更美观
    category_data.sort(key=lambda x: x['value'], reverse=True)

    if not category_data:
        category_data = [{'value': 0, 'name': '暂无数据'}]

    category_sales_data = json.dumps(category_data)

    # ================= 3. 图表数据2：订单状态分布 (环形图) =================
    status_counts = Order.objects.filter(shop=shop).values('status').annotate(count=Count('id'))
    status_map = dict(Order.STATUS_CHOICES)
    status_data = []

    for item in status_counts:
        status_data.append({
            'value': item['count'],
            'name': status_map.get(item['status'], '未知')
        })
    if not status_data:
        status_data = [{'value': 0, 'name': '暂无订单'}]

    order_status_data = json.dumps(status_data)

    # ================= 4. 最新动态表格 =================
    recent_orders = Order.objects.filter(shop=shop).order_by('-created_at')[:5]

    context = {
        'product_count': product_count,
        'order_count': order_count,
        'pending_orders_count': pending_orders_count,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
        'category_sales_data': category_sales_data,  # 传入类目数据
        'order_status_data': order_status_data,
    }

    return render(request, 'Merchant/index.html', context)