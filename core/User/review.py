from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from core.models import Order, ProductReview


@login_required(login_url='user:login')
def review_submit_view(request, order_id):
    """买家提交商品评价页面"""

    # 安全校验：必须是当前登录用户的订单，且状态必须为 4(已完成) 才能评价
    order = get_object_or_404(Order, id=order_id, user=request.user, status=4)

    # 抓取订单明细
    items = order.items.all()

    # 查询当前用户在这个订单下已经评价过的商品 ID，防止刷新页面重复提交
    reviewed_product_ids = ProductReview.objects.filter(order=order, user=request.user).values_list('product_id',
                                                                                                    flat=True)

    if request.method == 'POST':
        has_new_review = False

        try:
            with transaction.atomic():
                for item in items:
                    product = item.sku.product
                    # 如果这件衣服已经评价过了，跳过
                    if product.id in reviewed_product_ids:
                        continue

                    # 动态获取前端传来的评分和内容 (name 属性带有 item.id)
                    rating = request.POST.get(f'rating_{item.id}')
                    content = request.POST.get(f'content_{item.id}', '').strip()

                    # 只要填了内容和分数，就生成评价记录
                    if rating and content:
                        ProductReview.objects.create(
                            user=request.user,
                            product=product,
                            order=order,
                            rating=float(rating),
                            content=content
                        )
                        has_new_review = True

            if has_new_review:
                messages.success(request, "🎉 评价发布成功！感谢您的真实分享。")
            return redirect('user:order_list')

        except Exception as e:
            messages.error(request, f"评价提交失败：{str(e)}")

    return render(request, 'User/review_submit.html', {
        'order': order,
        'items': items,
        'reviewed_product_ids': list(reviewed_product_ids)
    })