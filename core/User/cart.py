from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from core.models import CartItem


@login_required(login_url='user:login')
def cart_view(request):
    """展示买家购物车页面"""
    # 获取当前用户的购物车所有记录
    cart_items = CartItem.objects.filter(user=request.user).select_related('sku__product__shop').order_by('-created_at')
    return render(request, 'User/cart.html', {'cart_items': cart_items})


@login_required(login_url='user:login')
def update_cart_view(request):
    """供前端 JS 调用的接口：处理购物车商品数量的加减与删除"""
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        action = request.POST.get('action')  # 'add', 'sub', 'delete'

        item = get_object_or_404(CartItem, id=item_id, user=request.user)

        if action == 'add':
            if item.quantity < item.sku.stock:
                item.quantity += 1
                item.save()
        elif action == 'sub':
            if item.quantity > 1:
                item.quantity -= 1
                item.save()
        elif action == 'delete':
            item.delete()

        return JsonResponse({'status': 'success'})