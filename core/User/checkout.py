from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from core.models import ProductSKU, CartItem
from django.http import JsonResponse


@login_required(login_url='user:login')
def purchase_dispatch_view(request):
    """处理详情页的【加入购物车】和【立即购买】动作分发"""
    if request.method == 'POST':
        sku_id = request.POST.get('sku_id')
        quantity = int(request.POST.get('quantity', 1))
        action_type = request.POST.get('action_type')

        if not sku_id:
            messages.error(request, "异常操作：请先选择完整的商品规格！")
            return redirect(request.META.get('HTTP_REFERER', 'user:index'))

        sku = get_object_or_404(ProductSKU, id=sku_id)

        if action_type == 'cart':
            cart_item, created = CartItem.objects.get_or_create(user=request.user, sku=sku,
                                                                defaults={'quantity': quantity})
            if not created:
                cart_item.quantity += quantity
                cart_item.save()

            # 【核心修改】：判断是否为 AJAX 异步请求
            if request.POST.get('ajax') == '1':
                return JsonResponse({'status': 'success', 'message': '添加成功'})

            # 如果不是异步请求，保留原有的兜底逻辑
            messages.success(request, f"🎉 成功将 {quantity} 件商品加入购物车！")
            return redirect('user:product_detail', product_id=sku.product.id)
        elif action_type == 'buy':
            return redirect(f"/user/checkout/?sku_id={sku_id}&quantity={quantity}")

    return redirect('user:index')


@login_required(login_url='user:login')
def checkout_view(request):
    """兼容购物车合并结算与立即购买的统一结算页"""
    addresses = request.user.addresses.all()
    checkout_items = []
    total_amount = 0

    if request.method == 'POST':
        # 1. 来自购物车的请求（包含多个勾选的 cart_item_ids）
        cart_item_ids = request.POST.getlist('cart_item_ids')
        if not cart_item_ids:
            messages.warning(request, "请至少选择一件商品进行结算！")
            return redirect('user:cart')

        cart_items = CartItem.objects.filter(id__in=cart_item_ids, user=request.user)
        for item in cart_items:
            subtotal = item.sku.price * item.quantity
            checkout_items.append({
                'sku': item.sku,
                'quantity': item.quantity,
                'subtotal': subtotal,
                'cart_item_id': item.id  # 留存购物车ID，用于支付后自动清空
            })
            total_amount += subtotal
    else:
        # 2. 来自立即购买的 GET 请求
        sku_id = request.GET.get('sku_id')
        quantity = int(request.GET.get('quantity', 1))
        if not sku_id:
            return redirect('user:index')

        sku = get_object_or_404(ProductSKU, id=sku_id)
        subtotal = sku.price * quantity
        checkout_items.append({
            'sku': sku,
            'quantity': quantity,
            'subtotal': subtotal,
            'cart_item_id': ''
        })
        total_amount += subtotal

    return render(request, 'User/checkout.html', {
        'checkout_items': checkout_items,
        'total_amount': total_amount,
        'addresses': addresses,
    })