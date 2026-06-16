from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from core.models import Shop


@login_required(login_url='user:login')
def apply_shop_view(request):
    user = request.user

    if user.role == 1:
        return redirect('merchant:index')
    elif user.role == 2:
        return redirect('manager:index')

    # 获取用户关联的店铺（如果他提交过的话）
    shop = getattr(user, 'shop', None)

    if request.method == 'POST':
        shop_name = request.POST.get('name')
        description = request.POST.get('description')
        logo = request.FILES.get('logo')

        if shop:
            if shop.status == 0:
                messages.warning(request, "您的申请正在审核中，请耐心等待！")
            elif shop.status == 3:
                # 【驳回状态下】：允许用户修改信息并重新提交
                if Shop.objects.filter(name=shop_name).exclude(id=shop.id).exists():
                    messages.error(request, "店铺名称已被占用！")
                    return redirect('user:apply_shop')

                shop.name = shop_name
                shop.description = description
                if logo:
                    shop.logo = logo
                shop.status = 0  # 重新变为待审核
                shop.audit_reason = ''  # 清空旧的驳回原因
                shop.save()
                messages.success(request, "已修改并重新提交申请，请等待审核！")
            return redirect('user:apply_shop')

        else:
            # 第一次全新申请
            if Shop.objects.filter(name=shop_name).exists():
                messages.error(request, "店铺名称已被占用！")
                return redirect('user:apply_shop')

            Shop.objects.create(
                owner=user, name=shop_name, description=description, logo=logo, status=0
            )
            messages.success(request, "开店申请提交成功！请耐心等待平台审核。")
            return redirect('user:apply_shop')

    # 将 shop 对象传给前端，前端根据状态渲染不同界面
    return render(request, 'User/apply_shop.html', {'shop': shop})