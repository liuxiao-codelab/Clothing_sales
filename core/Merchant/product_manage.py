import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.db.models import ProtectedError, Sum, Min
from django.http import JsonResponse
from core.models import Product, ProductSKU, Category, OrderItem


@login_required(login_url='user:login')
def product_list_view(request):
    """商品管理列表页 (带动态销量与弹窗数据)"""
    if request.user.role != 1:
        return redirect('user:index')

    # 获取该商家的所有商品
    products = Product.objects.filter(shop=request.user.shop).annotate(
        total_stock=Sum('skus__stock'),
        min_price=Min('skus__price')
    ).order_by('-created_at')

    # 核心算法：为每个商品提前计算好 SKU 销量和详情，打包成 JSON 塞给前端弹窗
    for p in products:
        sku_list = []
        for sku in p.skus.all():
            # 统计销量：排除掉已取消(状态5)的订单
            sales = OrderItem.objects.filter(sku=sku).exclude(order__status=5).aggregate(s=Sum('quantity'))['s'] or 0
            sku_list.append({
                'color': sku.color,
                'size': sku.size,
                'price': float(sku.price),
                'stock': sku.stock,
                'sales': sales
            })
        p.sku_json = json.dumps(sku_list)

    return render(request, 'Merchant/product_list.html', {'products': products})


@login_required(login_url='user:login')
def product_toggle_view(request, product_id):
    product = get_object_or_404(Product, id=product_id, shop=request.user.shop)
    product.is_active = not product.is_active
    product.save()
    status_text = "上架" if product.is_active else "下架"
    messages.success(request, f"商品【{product.name}】已成功{status_text}！")
    return redirect('merchant:product_list')


@login_required(login_url='user:login')
def product_edit_view(request, product_id):
    """商品全量编辑 (AJAX 无刷新保存)"""
    product = get_object_or_404(Product, id=product_id, shop=request.user.shop)
    categories = Category.objects.filter(parent__isnull=False).select_related('parent')

    if request.method == 'POST':
        try:
            with transaction.atomic():
                product.name = request.POST.get('name')
                product.category_id = request.POST.get('category_id')
                product.description = request.POST.get('description')
                if request.FILES.get('main_image'):
                    product.main_image = request.FILES.get('main_image')
                product.save()

                submitted_existing_sku_ids = request.POST.getlist('existing_sku_id[]')

                skus_to_delete = product.skus.exclude(id__in=submitted_existing_sku_ids)
                for sku in skus_to_delete:
                    try:
                        sku.delete()
                    except ProtectedError:
                        sku.stock = 0
                        sku.save()

                for sku_id in submitted_existing_sku_ids:
                    sku = ProductSKU.objects.get(id=sku_id, product=product)
                    sku.price = request.POST.get(f'old_sku_price_{sku_id}')
                    sku.stock = request.POST.get(f'old_sku_stock_{sku_id}')
                    # 【新增】处理老 SKU 的图片更新
                    if request.FILES.get(f'old_sku_image_{sku_id}'):
                        sku.image = request.FILES.get(f'old_sku_image_{sku_id}')
                    sku.save()

                new_sku_indexes = request.POST.getlist('new_sku_index[]')
                for idx in new_sku_indexes:
                    ProductSKU.objects.create(
                        product=product,
                        color=request.POST.get(f'new_sku_color_{idx}'),
                        size=request.POST.get(f'new_sku_size_{idx}'),
                        price=request.POST.get(f'new_sku_price_{idx}'),
                        stock=request.POST.get(f'new_sku_stock_{idx}'),
                        # 【新增】处理新 SKU 的图片
                        image=request.FILES.get(f'new_sku_image_{idx}')
                    )

            # 【核心修改】：如果是 AJAX 请求，返回 JSON 而不是跳转
            if request.POST.get('ajax') == '1':
                return JsonResponse({'status': 'success'})

            return redirect('merchant:product_list')

        except Exception as e:
            if request.POST.get('ajax') == '1':
                return JsonResponse({'status': 'error', 'msg': str(e)})
            return redirect('merchant:product_edit', product_id=product.id)

    return render(request, 'Merchant/product_edit.html', {
        'product': product,
        'categories': categories
    })