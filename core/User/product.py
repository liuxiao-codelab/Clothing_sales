import json
from django.shortcuts import render, get_object_or_404
from core.models import Product


def product_detail_view(request, product_id):
    """商品详情页逻辑"""
    # 抓取商品，确保它是上架状态
    product = get_object_or_404(Product, id=product_id, is_active=True)

    # 抓取该商品所有的 SKU
    skus = product.skus.all()

    # 提取所有不重复的颜色和尺码，供前端渲染按钮
    colors = list(set(sku.color for sku in skus))
    sizes = list(set(sku.size for sku in skus))

    # 【核心逻辑】：将 SKU 数据打包成 JSON，方便前端 JS 动态切换价格和库存
    sku_data = []
    for sku in skus:
        sku_data.append({
            'id': sku.id,
            'color': sku.color,
            'size': sku.size,
            'price': float(sku.price),  # Decimal 不能直接转 JSON，需转为 float
            'stock': sku.stock,
            'image_url': sku.image.url if sku.image else product.main_image.url
        })

    sku_json = json.dumps(sku_data)

    # 抓取该商品的评价 (按时间倒序)
    reviews = product.reviews.filter(is_visible=True).order_by('-created_at')

    context = {
        'product': product,
        'colors': colors,
        'sizes': sizes,
        'sku_json': sku_json,
        'reviews': reviews,
    }

    return render(request, 'User/product_detail.html', context)