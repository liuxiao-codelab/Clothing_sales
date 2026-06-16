from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from core.models import Shop

@login_required(login_url='user:login')
def shop_setting_view(request):
    """商家店铺基本信息设置"""
    if request.user.role != 1:
        return redirect('user:index')

    shop = request.user.shop

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()
        logo = request.FILES.get('logo')

        if not name:
            messages.error(request, "店铺名称不能为空！")
            return redirect('merchant:shop_setting')

        # 【核心校验】：检查修改后的店铺名是否与其他人的店铺重名（需排除自己当前的店铺）
        if Shop.objects.filter(name=name).exclude(id=shop.id).exists():
            messages.error(request, "该店铺名称已被其他商家注册，请换一个试试！")
            return redirect('merchant:shop_setting')

        # 更新数据
        shop.name = name
        shop.description = description
        if logo:
            shop.logo = logo
        shop.save()

        messages.success(request, "🎉 店铺信息已成功更新！")
        return redirect('merchant:shop_setting')

    return render(request, 'Merchant/shop_settings.html', {'shop': shop})