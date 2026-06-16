from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from core.models import ProductReview


@login_required(login_url='user:login')
def review_list_view(request):
    """商家评价管理与公关回复"""
    if request.user.role != 1:
        return redirect('user:index')

    shop = request.user.shop

    # ================= 处理商家的回复请求 =================
    if request.method == 'POST':
        review_id = request.POST.get('review_id')
        reply_content = request.POST.get('reply_content', '').strip()

        # 终极安全校验：只能回复属于自己店铺商品的评价
        review = get_object_or_404(ProductReview, id=review_id, product__shop=shop)

        if reply_content:
            review.reply_content = reply_content
            review.reply_at = timezone.now()
            review.save()
            messages.success(request, "🎉 回复成功！该回复将展示在买家商品详情页。")
        else:
            messages.error(request, "回复内容不能为空！")

        current_filter = request.POST.get('current_filter', 'all')
        return redirect(f"/merchant/reviews/?filter={current_filter}")

    # ================= 获取并筛选评价 =================
    filter_type = request.GET.get('filter', 'all')

    # 抓取本店所有商品的评价
    reviews = ProductReview.objects.filter(product__shop=shop).select_related('user', 'product', 'order').order_by(
        '-created_at')

    # 高级筛选：好评(4-5星)，中评(3-3.9星)，差评(1-2.9星)
    if filter_type == 'good':
        reviews = reviews.filter(rating__gte=4.0)
    elif filter_type == 'neutral':
        reviews = reviews.filter(rating__gte=3.0, rating__lt=4.0)
    elif filter_type == 'bad':
        reviews = reviews.filter(rating__lt=3.0)

    return render(request, 'Merchant/review_list.html', {
        'reviews': reviews,
        'filter_type': filter_type
    })