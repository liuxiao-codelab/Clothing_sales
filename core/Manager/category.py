from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import ProtectedError
from core.models import Category


@login_required(login_url='manager:login')
def category_view(request):
    """商品类目管理 (全局规则设定)"""

    if request.user.role != 2:
        return redirect('user:index')

    if request.method == 'POST':
        action = request.POST.get('action')

        # 1. 添加新类目
        if action == 'add':
            name = request.POST.get('name').strip()
            parent_id = request.POST.get('parent_id')

            if name:
                if parent_id:  # 如果选择了父级，说明是添加二级子类目
                    parent_category = get_object_or_404(Category, id=parent_id)
                    Category.objects.create(name=name, parent=parent_category)
                    messages.success(request, f"成功添加子类目：【{parent_category.name} -> {name}】")
                else:  # 否则是添加一级主类目
                    Category.objects.create(name=name)
                    messages.success(request, f"成功创建了一级类目：【{name}】")
            else:
                messages.error(request, "类目名称不能为空！")

            return redirect('manager:category')

        # 2. 删除类目
        elif action == 'delete':
            cat_id = request.POST.get('category_id')
            category = get_object_or_404(Category, id=cat_id)
            cat_name = category.name

            try:
                # 如果这个类目下面已经有商品了，Django 的 PROTECT 机制会抛出错误拦截
                category.delete()
                messages.success(request, f"已彻底删除类目：【{cat_name}】")
            except ProtectedError:
                messages.error(request, f"删除失败！【{cat_name}】下已经有关联的商品了，严禁强制删除！")

            return redirect('manager:category')

    # GET 请求：只抓取所有【没有父级】的一级类目，同时预加载它们的子类目，减少数据库查询次数
    parent_categories = Category.objects.filter(parent__isnull=True).prefetch_related('children')

    return render(request, 'Manager/category.html', {
        'parent_categories': parent_categories
    })