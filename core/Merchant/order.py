from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from core.models import Order


@login_required(login_url='user:login')
def order_list_view(request):
    """商家订单管理与发货处理"""
    if request.user.role != 1:
        return redirect('user:index')

    shop = request.user.shop

    if request.method == 'POST':
        # ... (之前的 POST 发货逻辑保持不变) ...
        action = request.POST.get('action')
        order_id = request.POST.get('order_id')
        order = get_object_or_404(Order, id=order_id, shop=shop)

        if action == 'ship':
            if order.status == 2:
                order.status = 3
                order.save()
                messages.success(request, f"订单【{order.order_number}】已成功标记为发货！")
            else:
                messages.error(request, "订单状态异常，无法发货！")

        current_status = request.POST.get('current_status', '')
        return redirect(f"/merchant/orders/?status={current_status}")

    status_filter = request.GET.get('status', '')
    orders = Order.objects.filter(shop=shop).prefetch_related('items__sku__product').order_by('-created_at')

    if status_filter.isdigit():
        orders = orders.filter(status=int(status_filter))

    # ================= 【核心修复点】 =================
    # 动态统计当前店铺里，状态为 2 (待发货) 的真实订单数量
    pending_ship_count = Order.objects.filter(shop=shop, status=2).count()

    return render(request, 'Merchant/order_list.html', {
        'orders': orders,
        'current_status': status_filter,
        'pending_ship_count': pending_ship_count,  # 把数量传给前端模板
    })