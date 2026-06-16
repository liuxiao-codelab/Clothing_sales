from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from core.models import Address  # 【新增】引入地址表模型


@login_required(login_url='user:login')
def profile_view(request):
    """处理个人信息展示、修改资料、修改密码和地址管理的逻辑"""
    user = request.user

    if request.method == 'POST':
        action = request.POST.get('action')

        # ================== 1. 修改基本信息 ==================
        if action == 'update_info':
            new_username = request.POST.get('username')
            new_phone = request.POST.get('phone')
            new_email = request.POST.get('email')

            # 校验一：检查新用户名是否被【其他人】占用
            from core.models import User  # 确保顶部引入了 User
            if User.objects.filter(username=new_username).exclude(id=user.id).exists():
                messages.error(request, "该昵称(用户名)已被别人抢注啦，换一个吧！")
                return redirect('user:profile')

            # 校验二：检查新手机号是否被【其他人】绑定
            if User.objects.filter(phone=new_phone).exclude(id=user.id).exists():
                messages.error(request, "该手机号已绑定其他账号，无法修改！")
                return redirect('user:profile')

            # 校验通过，更新保存
            user.username = new_username
            user.phone = new_phone
            user.email = new_email
            user.save()
            messages.success(request, "个人资料更新成功！")
            return redirect('user:profile')

        elif action == 'change_password':
            old_pwd = request.POST.get('old_password')
            new_pwd = request.POST.get('new_password')
            confirm_pwd = request.POST.get('confirm_password')

            if not user.check_password(old_pwd):
                messages.error(request, "原密码输入错误，请重试！")
            elif new_pwd != confirm_pwd:
                messages.error(request, "两次输入的新密码不一致！")
            else:
                user.set_password(new_pwd)
                user.save()
                update_session_auth_hash(request, user)
                messages.success(request, "密码修改成功，账号更安全啦！")
            return redirect('user:profile')

        # ================== 【新增】处理地址逻辑 ==================
        elif action == 'add_address':
            Address.objects.create(
                user=user,
                receiver_name=request.POST.get('receiver_name'),
                receiver_phone=request.POST.get('receiver_phone'),
                province=request.POST.get('province'),
                city=request.POST.get('city'),
                district=request.POST.get('district'),
                detail_address=request.POST.get('detail_address'),
                # 如果这是该用户的第一个地址，自动设为默认
                is_default=not user.addresses.exists()
            )
            messages.success(request, "新收货地址添加成功！")
            return redirect('user:profile')

        elif action == 'delete_address':
            address_id = request.POST.get('address_id')
            # 加上 user=user 安全校验，防止恶意用户删除别人的地址
            Address.objects.filter(id=address_id, user=user).delete()
            messages.success(request, "地址已成功删除！")
            return redirect('user:profile')

    # 【新增】获取当前用户的所有地址，传给前端渲染
    addresses = user.addresses.all()

    # 将 addresses 传入模板上下文
    return render(request, 'User/profile.html', {'addresses': addresses})