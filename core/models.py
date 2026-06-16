from django.db import models
from django.contrib.auth.models import AbstractUser


# ==========================================
# 一、 账号与权限系统
# ==========================================

class User(AbstractUser):
    """自定义用户表"""
    ROLE_CHOICES = (
        (0, '普通买家'),
        (1, '入驻商家'),
        (2, '平台管理员'),
    )

    phone = models.CharField(max_length=11, unique=True, null=True, blank=True, verbose_name="手机号")
    role = models.SmallIntegerField(choices=ROLE_CHOICES, default=0, verbose_name="角色")
    avatar = models.ImageField(upload_to='users/avatars/', null=True, blank=True, verbose_name="头像")

    class Meta:
        verbose_name = "用户"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"

class Address(models.Model):
    """收货地址表"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='addresses', verbose_name="归属用户")
    receiver_name = models.CharField(max_length=50, verbose_name="收件人姓名")
    receiver_phone = models.CharField(max_length=11, verbose_name="收件人手机号")
    province = models.CharField(max_length=50, verbose_name="省份")
    city = models.CharField(max_length=50, verbose_name="城市")
    district = models.CharField(max_length=50, verbose_name="区/县")
    detail_address = models.CharField(max_length=255, verbose_name="详细地址")
    is_default = models.BooleanField(default=False, verbose_name="是否默认")

    class Meta:
        verbose_name = "收货地址"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.receiver_name} - {self.province}{self.city}{self.district}"


# ==========================================
# 二、 店铺与商家系统
# ==========================================

class Shop(models.Model):
    """店铺表"""
    STATUS_CHOICES = (
        (0, '待审核'),
        (1, '营业中'),
        (2, '已封禁'),
        (3, '审核驳回'),
    )

    owner = models.OneToOneField(User, on_delete=models.CASCADE, related_name='shop', verbose_name="店长")
    name = models.CharField(max_length=100, unique=True, verbose_name="店铺名称")
    description = models.TextField(null=True, blank=True, verbose_name="店铺简介")
    logo = models.ImageField(upload_to='shops/logos/', null=True, blank=True, verbose_name="店铺Logo")
    status = models.SmallIntegerField(choices=STATUS_CHOICES, default=0, verbose_name="营业状态")
    audit_reason = models.CharField(max_length=255, null=True, blank=True, verbose_name="审核意见")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="开店时间")

    class Meta:
        verbose_name = "店铺"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name


# ==========================================
# 三、 商品管理系统
# ==========================================

class Category(models.Model):
    """商品分类表"""
    name = models.CharField(max_length=50, verbose_name="分类名称")
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children',
                               verbose_name="父级分类")

    class Meta:
        verbose_name = "商品分类"
        verbose_name_plural = verbose_name

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} -> {self.name}"
        return self.name


class Product(models.Model):
    """商品主表 (SPU)"""
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='products', verbose_name="归属店铺")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products', verbose_name="所属分类")
    name = models.CharField(max_length=200, verbose_name="商品标题")
    description = models.TextField(null=True, blank=True, verbose_name="图文详情")
    main_image = models.ImageField(upload_to='products/main/', verbose_name="商品主图")
    is_active = models.BooleanField(default=True, verbose_name="是否上架")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        verbose_name = "商品"
        verbose_name_plural = verbose_name

    def __str__(self):
        return self.name


class ProductSKU(models.Model):
    """商品规格表 (SKU)"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='skus', verbose_name="归属商品")
    color = models.CharField(max_length=50, verbose_name="颜色")
    size = models.CharField(max_length=20, verbose_name="尺码")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="单价")
    stock = models.IntegerField(default=0, verbose_name="库存量")
    image = models.ImageField(upload_to='products/skus/', null=True, blank=True, verbose_name="规格预览图")

    class Meta:
        verbose_name = "商品规格"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.product.name} ({self.color} - {self.size})"


# ==========================================
# 四、 交易与订单系统
# ==========================================

class CartItem(models.Model):
    """购物车表"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cart_items', verbose_name="买家")
    sku = models.ForeignKey(ProductSKU, on_delete=models.CASCADE, verbose_name="商品规格")
    quantity = models.PositiveIntegerField(default=1, verbose_name="加购数量")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="加入时间")

    class Meta:
        verbose_name = "购物车记录"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.user.username} 的购物车: {self.sku} x {self.quantity}"


class Order(models.Model):
    """订单主表"""
    STATUS_CHOICES = (
        (1, '待支付'),
        (2, '待发货'),
        (3, '已发货'),
        (4, '已完成'),
        (5, '已取消'),
    )

    order_number = models.CharField(max_length=50, unique=True, verbose_name="订单流水号")
    user = models.ForeignKey(User, on_delete=models.PROTECT, related_name='orders', verbose_name="买家")
    shop = models.ForeignKey(Shop, on_delete=models.PROTECT, related_name='orders', verbose_name="卖出店铺")
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="订单总金额")
    status = models.SmallIntegerField(choices=STATUS_CHOICES, default=1, verbose_name="订单状态")
    shipping_address = models.TextField(verbose_name="收货地址快照")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="下单时间")
    paid_at = models.DateTimeField(null=True, blank=True, verbose_name="支付时间")

    class Meta:
        verbose_name = "订单"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"订单号: {self.order_number} ({self.get_status_display()})"


class OrderItem(models.Model):
    """订单明细表"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items', verbose_name="归属订单")
    sku = models.ForeignKey(ProductSKU, on_delete=models.PROTECT, verbose_name="购买规格")
    price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="购买时单价")
    quantity = models.PositiveIntegerField(default=1, verbose_name="购买数量")

    class Meta:
        verbose_name = "订单明细"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.order.order_number} - {self.sku}"


# ==========================================
# 五、 评价互动系统 【全新升级版】
# ==========================================

class ProductReview(models.Model):
    """商品评价与评分表"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="评价用户")
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='reviews', verbose_name="评价商品")
    order = models.ForeignKey('Order', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="关联订单")

    # 【修改】：将评分改为 DecimalField，支持 4.5 这种半星
    rating = models.DecimalField(max_digits=2, decimal_places=1, default=5.0, verbose_name="评分(1-5星)")
    content = models.TextField(verbose_name="评价内容")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="评价时间")
    is_visible = models.BooleanField(default=True, verbose_name="是否在前端显示")
    # 【新增】：商家回复系统
    reply_content = models.TextField(null=True, blank=True, verbose_name="商家回复")
    reply_at = models.DateTimeField(null=True, blank=True, verbose_name="回复时间")

    class Meta:
        verbose_name = "商品评价"
        verbose_name_plural = verbose_name

    def __str__(self):
        return f"{self.user.username} 评价了 {self.product.name} ({self.rating}星)"