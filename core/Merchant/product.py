from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction  # 引入事务控制
from core.models import Product, ProductSKU, Category


@login_required(login_url='user:login')
def product_publish_view(request):
    """商家发布商品：同时保存 SPU 和 多个 SKU"""

    if request.user.role != 1:
        return redirect('user:index')

    shop = request.user.shop

    if request.method == 'POST':
        try:
            # 开启数据库事务：确保商品主表和规格表要么同时成功，要么同时回滚
            with transaction.atomic():
                # ================= 1. 保存商品主表 (SPU) =================
                category_id = request.POST.get('category_id')
                name = request.POST.get('name')
                description = request.POST.get('description')
                main_image = request.FILES.get('main_image')

                category = Category.objects.get(id=category_id)

                # 创建主商品记录
                product = Product.objects.create(
                    shop=shop,
                    category=category,
                    name=name,
                    description=description,
                    main_image=main_image,
                    is_active=True  # 默认直接上架开卖
                )

                # ================= 2. 循环保存规格表 (SKU) =================
                # 前端会传过来一个包含了所有动态规格行索引的数组，比如 ['1', '2', '3']
                sku_indexes = request.POST.getlist('sku_index[]')

                if not sku_indexes:
                    raise ValueError("至少需要添加一个商品规格！")

                for idx in sku_indexes:
                    color = request.POST.get(f'sku_color_{idx}')
                    size = request.POST.get(f'sku_size_{idx}')
                    price = request.POST.get(f'sku_price_{idx}')
                    stock = request.POST.get(f'sku_stock_{idx}')
                    # 对应的规格图片（可选）
                    sku_image = request.FILES.get(f'sku_image_{idx}')

                    # 基础校验防错
                    if not all([color, size, price, stock]):
                        raise ValueError(f"规格行的颜色、尺码、价格和库存都必须填写！")

                    ProductSKU.objects.create(
                        product=product,
                        color=color,
                        size=size,
                        price=price,
                        stock=stock,
                        image=sku_image
                    )

            # 事务顺利完成，没有任何报错
            messages.success(request, f"🎉 商品【{name}】发布成功，已上架开卖！表单已为您清空，可继续发布。")
            return redirect('merchant:product_publish')

        except Exception as e:
            # 发生任何错误，数据库会自动回滚，不会产生脏数据
            messages.error(request, f"商品发布失败：{str(e)}")
            return redirect('merchant:product_publish')

    # GET 请求：抓取所有的【二级类目】供商家选择 (只允许发布在最底层的叶子节点上)
    leaf_categories = Category.objects.filter(parent__isnull=False).select_related('parent')

    return render(request, 'Merchant/product_publish.html', {
        'categories': leaf_categories
    })