import time
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from core.models import ProductSKU, Address, Order, OrderItem, CartItem


@login_required(login_url='user:login')
def create_order_view(request):
    """【高级版】支持跨店合并支付自动拆单，并自动清空购物车"""
    if request.method == 'POST':
        address_id = request.POST.get('address_id')
        cart_item_ids = request.POST.getlist('cart_item_ids')
        sku_id = request.POST.get('sku_id')
        quantity = int(request.POST.get('quantity', 1) if request.POST.get('quantity') else 1)

        if not address_id:
            messages.error(request, "请先选择收货地址！")
            return redirect(request.META.get('HTTP_REFERER', 'user:index'))

        address = get_object_or_404(Address, id=address_id, user=request.user)

        # 1. 组装待购清单
        items_to_buy = []
        if cart_item_ids:
            cart_items = CartItem.objects.filter(id__in=cart_item_ids, user=request.user)
            for ci in cart_items:
                items_to_buy.append({'sku': ci.sku, 'quantity': ci.quantity, 'cart_item': ci})
        elif sku_id:
            sku = get_object_or_404(ProductSKU, id=sku_id)
            items_to_buy.append({'sku': sku, 'quantity': quantity, 'cart_item': None})
        else:
            return redirect('user:index')

        # 2. 终极库存校验
        for item in items_to_buy:
            if item['sku'].stock < item['quantity']:
                messages.error(request, f"手慢了！【{item['sku'].product.name}】库存不足。")
                return redirect('user:cart')

        try:
            with transaction.atomic():
                # 3. 核心算法：按店铺自动拆单分组
                shop_items_map = {}
                for item in items_to_buy:
                    shop = item['sku'].product.shop
                    if shop not in shop_items_map:
                        shop_items_map[shop] = []
                    shop_items_map[shop].append(item)

                addr_snapshot = f"{address.receiver_name} {address.receiver_phone}，{address.province}{address.city}{address.district}{address.detail_address}"

                # 4. 循环各个店铺，生成独立订单
                for shop, items in shop_items_map.items():
                    total_amount = sum(i['sku'].price * i['quantity'] for i in items)
                    order_number = f"ORD{int(time.time())}{request.user.id}{shop.id}"

                    order = Order.objects.create(
                        order_number=order_number, user=request.user, shop=shop,
                        total_amount=total_amount, status=2, shipping_address=addr_snapshot
                    )

                    for i in items:
                        sku = i['sku']
                        qty = i['quantity']
                        OrderItem.objects.create(order=order, sku=sku, price=sku.price, quantity=qty)

                        # 扣减库存
                        sku.stock -= qty
                        sku.save()

                        # 【自动清理】如果是从购物车来的，结账后把购物车里的记录干掉
                        if i['cart_item']:
                            i['cart_item'].delete()

            messages.success(request, f"支付成功！您的订单已生成并安排发货。")
            return redirect('user:order_list')

        except Exception as e:
            messages.error(request, f"创建订单失败，系统错误：{str(e)}")
            return redirect('user:cart')

    return redirect('user:index')


# ================== 【核心修改部分】 ==================
@login_required(login_url='user:login')
def order_list_view(request):
    """买家订单列表页 及 订单状态操作逻辑"""

    if request.method == 'POST':
        action = request.POST.get('action')
        order_id = request.POST.get('order_id')

        # 【安全防线】：通过 user=request.user 确保买家只能操作自己的订单
        order = get_object_or_404(Order, id=order_id, user=request.user)

        # 1. 处理取消订单逻辑
        if action == 'cancel':
            # 只有 待支付(1) 和 待发货(2) 的订单允许买家直接取消
            if order.status in [1, 2]:
                try:
                    with transaction.atomic():
                        # 将订单状态改为 5 (已取消)
                        order.status = 5
                        order.save()

                        # 遍历订单中的所有商品，将库存如数归还给 SKU
                        for item in order.items.all():
                            sku = item.sku
                            sku.stock += item.quantity
                            sku.save()

                    messages.success(request, f"订单取消成功！支付款项将原路退回，释放的库存已返还商家。")
                except Exception as e:
                    messages.error(request, f"取消失败，系统繁忙：{str(e)}")
            else:
                messages.error(request, "当前订单状态不支持直接取消，请联系商家处理！")

        # 2. 处理确认收货逻辑
        elif action == 'confirm_receipt':
            # 只有 已发货(3) 的订单可以确认收货
            if order.status == 3:
                order.status = 4  # 变为 已完成
                order.save()
                messages.success(request, "确认收货成功！交易已完成，快去给商品写点评价吧！")
            else:
                messages.error(request, "订单状态异常，无法确认收货！")

        return redirect('user:order_list')

    # GET 请求：获取当前登录用户的所有订单，按时间倒序排列
    orders = request.user.orders.all().prefetch_related('items__sku__product').order_by('-created_at')
    return render(request, 'User/order_list.html', {'orders': orders})