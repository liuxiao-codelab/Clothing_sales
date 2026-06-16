import json
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count
from core.models import User, Shop, Order


@login_required(login_url='user:login')
def index_view(request):
    """平台管理员后台首页 (Dashboard) - 绝美数据可视化版"""

    # 【最高权限校验】：如果 role 不是 2 (管理员)，踢回首页
    if request.user.role != 2:
        return redirect('user:index')

    # ================= 1. 抓取平台大盘核心指标 =================
    pending_shops_count = Shop.objects.filter(status=0).count()
    active_shops_count = Shop.objects.filter(status=1).count()
    buyers_count = User.objects.filter(role__in=[0, 1]).count()  # 只要注册了就算买家
    total_orders = Order.objects.count()

    # 【新增】：计算平台总流水（只要是 待发货、已发货、已完成 的订单，都算作已支付的流水）
    total_revenue_dict = Order.objects.filter(status__in=[2, 3, 4]).aggregate(total=Sum('total_amount'))
    total_revenue = total_revenue_dict['total'] if total_revenue_dict['total'] else 0.00

    # ================= 2. 准备数据可视化图表数据 (非时间类) =================

    # 图表A: 订单状态占比 (统计各个状态下的订单数量)
    order_status_data = list(Order.objects.values('status').annotate(count=Count('id')))
    status_map = dict(Order.STATUS_CHOICES)
    # 格式化为 ECharts 要求的格式: [{'name': '已完成', 'value': 120}, ...]
    chart_order_data = [
        {'name': status_map.get(item['status'], '未知状态'), 'value': item['count']}
        for item in order_status_data
    ]

    # 图表B: 店铺生态分布 (统计正常、封禁、待审、驳回的店铺数量)
    shop_status_data = list(Shop.objects.values('status').annotate(count=Count('id')))
    shop_status_map = dict(Shop.STATUS_CHOICES)
    chart_shop_data = [
        {'name': shop_status_map.get(item['status'], '未知状态'), 'value': item['count']}
        for item in shop_status_data
    ]

    context = {
        'pending_shops_count': pending_shops_count,
        'active_shops_count': active_shops_count,
        'buyers_count': buyers_count,
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        # 使用 json.dumps 转成标准 JSON 字符串，防止前端 JS 解析单引号报错
        'chart_order_data': json.dumps(chart_order_data),
        'chart_shop_data': json.dumps(chart_shop_data),
    }

    return render(request, 'Manager/index.html', context)