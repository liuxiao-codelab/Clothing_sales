from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q

# 【注意】请替换为你的实际 APP 名称
from core.models import ProductReview


# 1. 评论全局总览页面
def review_manage(request):
    # 预加载外键数据，避免 N+1 查询导致页面卡顿
    reviews = ProductReview.objects.select_related(
        'user', 'product', 'product__shop'
    ).order_by('-created_at')

    # 获取前端检索条件
    keyword = request.GET.get('keyword', '').strip()
    status_filter = request.GET.get('status', '')

    # 模糊检索：可搜评价内容、用户名、商品名、店铺名
    if keyword:
        reviews = reviews.filter(
            Q(content__icontains=keyword) |
            Q(user__username__icontains=keyword) |
            Q(product__name__icontains=keyword) |
            Q(product__shop__name__icontains=keyword)
        )

    # 状态过滤：显示/屏蔽
    if status_filter == 'visible':
        reviews = reviews.filter(is_visible=True)
    elif status_filter == 'hidden':
        reviews = reviews.filter(is_visible=False)

    context = {
        'reviews': reviews,
        'keyword': keyword,
        'status_filter': status_filter,
    }
    return render(request, 'Manager/review_manage.html', context)


# 2. 屏蔽 / 恢复 评价操作
def toggle_review_visibility(request, review_id):
    if request.method == "POST":
        review = get_object_or_404(ProductReview, id=review_id)

        if review.is_visible:
            review.is_visible = False
            messages.success(request, "已成功屏蔽该条违规评价！用户端将不再显示。")
        else:
            review.is_visible = True
            messages.success(request, "已恢复该评价的显示状态！")

        review.save()

    return redirect('manager:review_manage')