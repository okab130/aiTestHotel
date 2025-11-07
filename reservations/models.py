from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.utils import timezone


class Hotel(models.Model):
    """ホテルマスタ"""
    bldg_no = models.IntegerField(primary_key=True, verbose_name='建物番号')
    postno = models.CharField(max_length=10, verbose_name='郵便番号', blank=True)
    address = models.CharField(max_length=200, verbose_name='住所', blank=True)
    tel = models.CharField(max_length=20, verbose_name='電話番号', blank=True)

    class Meta:
        verbose_name = 'ホテル'
        verbose_name_plural = 'ホテル'

    def __str__(self):
        return f'建物番号: {self.bldg_no}'


class RoomType(models.Model):
    """部屋タイプマスタ"""
    type = models.CharField(max_length=50, primary_key=True, verbose_name='部屋タイプ名')
    description = models.TextField(verbose_name='説明', blank=True)

    class Meta:
        verbose_name = '部屋タイプ'
        verbose_name_plural = '部屋タイプ'

    def __str__(self):
        return self.type


class Room(models.Model):
    """部屋マスタ"""
    room_id = models.BigAutoField(primary_key=True, verbose_name='部屋ID')
    bldg_no = models.ForeignKey(Hotel, on_delete=models.CASCADE, verbose_name='建物番号')
    room_no = models.IntegerField(verbose_name='部屋番号')
    type = models.ForeignKey(RoomType, on_delete=models.PROTECT, verbose_name='部屋タイプ')
    person = models.IntegerField(verbose_name='宿泊可能人数', validators=[MinValueValidator(1)])
    fee = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='料金（1泊）')

    class Meta:
        verbose_name = '部屋'
        verbose_name_plural = '部屋'
        unique_together = ['bldg_no', 'room_no']

    def __str__(self):
        return f'部屋{self.room_no}（{self.type}）'


class Customer(models.Model):
    """顧客マスタ（Django標準Userモデルの拡張）"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True, verbose_name='ユーザー')
    name = models.CharField(max_length=100, verbose_name='顧客名')
    age = models.IntegerField(verbose_name='年齢', null=True, blank=True)
    address = models.CharField(max_length=200, verbose_name='住所', blank=True)
    phone = models.CharField(max_length=20, verbose_name='電話番号')
    is_active = models.BooleanField(default=True, verbose_name='有効フラグ')

    class Meta:
        verbose_name = '顧客'
        verbose_name_plural = '顧客'

    def __str__(self):
        return self.name


class Reserve(models.Model):
    """予約トラン"""
    STATUS_CHOICES = [
        ('confirmed', '確定'),
        ('pending', '保留中'),
        ('canceled', 'キャンセル'),
    ]
    
    PAYMENT_METHOD_CHOICES = [
        ('credit_card', 'クレジットカード'),
        ('e-money', '電子マネー'),
    ]

    reserve_id = models.BigAutoField(primary_key=True, verbose_name='予約ID')
    customer = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name='顧客')
    room = models.ForeignKey(Room, on_delete=models.PROTECT, verbose_name='部屋')
    reserve_start_date = models.DateField(verbose_name='予約開始日')
    reserve_end_date = models.DateField(verbose_name='予約終了日')
    reserve_date = models.DateField(auto_now_add=True, verbose_name='予約登録日')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='予約状態')
    is_payed = models.BooleanField(default=False, verbose_name='支払い済みフラグ')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, verbose_name='支払い方法', blank=True)
    payment_date = models.DateTimeField(verbose_name='支払い日時', null=True, blank=True)
    is_delete = models.BooleanField(default=False, verbose_name='論理削除フラグ')

    class Meta:
        verbose_name = '予約'
        verbose_name_plural = '予約'
        ordering = ['-reserve_date']

    def __str__(self):
        return f'予約#{self.reserve_id} - {self.customer.username} - 部屋{self.room.room_no}'

    def get_nights(self):
        """宿泊泊数を計算"""
        return (self.reserve_end_date - self.reserve_start_date).days

    def get_total_fee(self):
        """合計料金を計算"""
        return self.room.fee * self.get_nights()


class CheckInOut(models.Model):
    """チェックインアウト実績トラン"""
    checkinout_id = models.BigAutoField(primary_key=True, verbose_name='実績ID')
    reserve = models.ForeignKey(Reserve, on_delete=models.PROTECT, verbose_name='予約')
    customer = models.ForeignKey(User, on_delete=models.PROTECT, verbose_name='顧客')
    room = models.ForeignKey(Room, on_delete=models.PROTECT, verbose_name='部屋')
    checkin_date = models.DateField(verbose_name='チェックイン日')
    checkout_date = models.DateField(verbose_name='チェックアウト日', null=True, blank=True)

    class Meta:
        verbose_name = 'チェックイン・アウト'
        verbose_name_plural = 'チェックイン・アウト'

    def __str__(self):
        return f'実績#{self.checkinout_id} - 予約#{self.reserve.reserve_id}'


class ReserveHistory(models.Model):
    """予約履歴"""
    history_id = models.BigAutoField(primary_key=True, verbose_name='履歴ID')
    reserve = models.ForeignKey(Reserve, on_delete=models.CASCADE, verbose_name='予約')
    change_date = models.DateTimeField(auto_now_add=True, verbose_name='変更日時')
    changed_by = models.CharField(max_length=100, verbose_name='変更者')
    old_status = models.CharField(max_length=20, verbose_name='変更前の状態', blank=True)
    new_status = models.CharField(max_length=20, verbose_name='変更後の状態')
    change_description = models.TextField(verbose_name='変更内容説明', blank=True)

    class Meta:
        verbose_name = '予約履歴'
        verbose_name_plural = '予約履歴'
        ordering = ['-change_date']

    def __str__(self):
        return f'履歴#{self.history_id} - 予約#{self.reserve.reserve_id}'
