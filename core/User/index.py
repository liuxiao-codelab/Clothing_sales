from django.shortcuts import render
from django.db.models import Min, Q
from core.models import Product


def index_view(request):
    """处理 index.html (商城首页) 的逻辑 - 支持全局搜索与分类筛选"""

    # 1. 基础查询：抓取所有已上架的商品，并计算起售价
    products = Product.objects.filter(is_active=True).select_related('shop').annotate(
        min_price=Min('skus__price')
    ).order_by('-created_at')

    # 2. 接收前端传来的 GET 筛选参数
    query = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    is_new = request.GET.get('new', '')

    # 定义动态展现的模块标题
    section_title = "全新上市"
    section_subtitle = "Recommended"

    # 3. 逻辑分发：搜索 vs 分类 vs 新品
    if query:
        # 【核心增强】：扩展搜索范围，加入 distinct() 去重防止多表 Join 导致重复
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query) |  # 子分类名
            Q(category__parent__name__icontains=query) |  # 父分类名
            Q(shop__name__icontains=query)  # 卖出的店铺名
        ).distinct()

        section_title = f'搜索结果: "{query}"'
        section_subtitle = "Search Results"

    elif category:
        # 【分类】：匹配子分类名称，或者父级分类名称
        products = products.filter(
            Q(category__name__icontains=category) | Q(category__parent__name__icontains=category)).distinct()
        section_title = f"{category} 专区"
        section_subtitle = "Category Collection"

    elif is_new:
        # 【新品】：取最近上架的 20 件商品
        products = products[:20]
        section_title = "新品首发"
        section_subtitle = "New Arrivals"
    else:
        # 默认首页不带参数时，展示最新的 12 个商品
        products = products[:12]

    return render(request, 'User/index.html', {
        'products': products,
        'section_title': section_title,
        'section_subtitle': section_subtitle,
    })