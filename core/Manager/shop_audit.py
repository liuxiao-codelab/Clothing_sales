from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from core.models import Shop


@login_required(login_url='manager:login')
def shop_audit_view(request):
    if request.user.role != 2:
        return redirect('user:index')

    if request.method == 'POST':
        action = request.POST.get('action')
        shop_id = request.POST.get('shop_id')
        audit_reason = request.POST.get('audit_reason', '').strip()  # 获取前端弹窗填写的理由

        shop = get_object_or_404(Shop, id=shop_id)

        if action == 'approve':
            shop.status = 1
            shop.audit_reason = audit_reason or '符合平台规范，同意入驻，祝生意兴隆！'
            shop.save()

            shop.owner.role = 1
            shop.owner.save()
            messages.success(request, f"已通过【{shop.name}】的申请！")

        elif action == 'reject':
            # 【核心修改】不再删除！改为状态 3，并保存驳回原因
            shop.status = 3
            shop.audit_reason = audit_reason or '店铺信息不符合规范，请修改后重新提交。'
            shop.save()
            messages.success(request, f"已驳回【{shop.name}】的申请。")

        return redirect('manager:shop_audit')

    pending_shops = Shop.objects.filter(status=0).order_by('-created_at')
    return render(request, 'Manager/shop_audit.html', {'pending_shops': pending_shops})