from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from core.models import Shop, Product


# 1. 商家与商品综合管理页面
def shop_manage(request):
    # 只查询已经通过审核的店铺（状态 1:营业中, 2:已封禁）。排除 0:待审核 和 3:驳回
    # prefetch_related 可以有效防止数据库 N+1 查询问题，一次性查出所有店铺下属的商品
    shops = Shop.objects.filter(status__in=[1, 2]).prefetch_related('products')
    return render(request, 'Manager/shop_manage.html', {'shops': shops})


# 2. 封禁/解封 店铺的操作
def toggle_shop_status(request, shop_id):
    if request.method == "POST":
        shop = get_object_or_404(Shop, id=shop_id)
        if shop.status == 1:
            shop.status = 2  # 改为封禁状态
            shop.save()
            messages.success(request, f"已成功封禁店铺：{shop.name}")
        elif shop.status == 2:
            shop.status = 1  # 恢复营业状态
            shop.save()
            messages.success(request, f"店铺 {shop.name} 已恢复营业")

    return redirect('manager:shop_manage')


# 3. 强制下架违规商品的操作
def takedown_product(request, product_id):
    if request.method == "POST":
        product = get_object_or_404(Product, id=product_id)
        if product.is_active:
            product.is_active = False  # 强制将 is_active 设为 False
            product.save()
            messages.success(request, f"已强制下架违规商品：{product.name}")

    return redirect('manager:shop_manage')