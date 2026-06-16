from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q

# 【注意】请将 'your_app_name' 替换为你实际定义 Models 的 App 名称（例如 'user' 或 'app'）
from core.models import Order


# 1. 订单全局监控与检索页面
def order_manage(request):
    # 性能优化：使用 select_related 查出外键单表，prefetch_related 查出多对多/一对多明细表
    orders = Order.objects.select_related('user', 'shop').prefetch_related(
        'items__sku', 'items__sku__product'
    ).order_by('-created_at')

    # 获取前端传来的检索条件
    keyword = request.GET.get('keyword', '').strip()
    status_filter = request.GET.get('status', '')

    # 逻辑：组合过滤
    if keyword:
        # 支持按订单号、买家用户名、店铺名模糊搜索
        orders = orders.filter(
            Q(order_number__icontains=keyword) |
            Q(user__username__icontains=keyword) |
            Q(shop__name__icontains=keyword)
        )

    if status_filter and status_filter.isdigit():
        orders = orders.filter(status=int(status_filter))

    context = {
        'orders': orders,
        'keyword': keyword,
        'status_filter': status_filter,
        'status_choices': Order.STATUS_CHOICES,
    }
    return render(request, 'Manager/order_manage.html', context)


# 2. 仲裁干预：强制取消订单
def force_cancel_order(request, order_id):
    if request.method == "POST":
        order = get_object_or_404(Order, id=order_id)

        # 核心拦截逻辑：只有 待支付(1) 和 待发货(2) 的订单允许强制取消
        if order.status in [1, 2]:
            order.status = 5  # 5 代表已取消
            order.save()
            messages.success(request, f"订单 {order.order_number} 已被成功强制取消！")
        else:
            messages.error(request, f"操作失败：该订单当前处于【{order.get_status_display()}】状态，无法直接取消。")

    return redirect('manager:order_manage')