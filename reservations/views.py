from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView, PasswordResetView
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from datetime import datetime, timedelta, date
from decimal import Decimal
import logging

from .models import Room, Reserve, Customer, ReserveHistory, RoomType
from .forms import SignUpForm, RoomSearchForm, ReservationForm, StaffReservationForm

logger = logging.getLogger(__name__)


# ユーティリティ関数
def is_staff_user(user):
    """スタッフ権限チェック"""
    return user.is_staff


def send_email_notification(email_type, context):
    """メール送信（擬似的な実装 - ログ出力のみ）"""
    logger.info(f"[メール送信] タイプ: {email_type}")
    logger.info(f"[メール内容] {context}")
    print(f"\n{'='*50}")
    print(f"[擬似メール送信] タイプ: {email_type}")
    for key, value in context.items():
        print(f"  {key}: {value}")
    print(f"{'='*50}\n")


def create_reserve_history(reserve, changed_by, old_status, new_status, description):
    """予約履歴を作成"""
    ReserveHistory.objects.create(
        reserve=reserve,
        changed_by=changed_by,
        old_status=old_status,
        new_status=new_status,
        change_description=description
    )


# トップページ
def home(request):
    """トップページ"""
    return render(request, 'reservations/home.html')


# 顧客登録（サインイン）
def signup(request):
    """顧客登録"""
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, '会員登録が完了しました。ログインしてください。')
            return redirect('login')
    else:
        form = SignUpForm()
    
    return render(request, 'reservations/signup.html', {'form': form})


# ログイン
class CustomLoginView(LoginView):
    """カスタムログインビュー"""
    template_name = 'reservations/login.html'
    
    def form_invalid(self, form):
        messages.error(self.request, 'メールアドレスまたはパスワードが正しくありません')
        return super().form_invalid(form)


# パスワードリセット
class CustomPasswordResetView(PasswordResetView):
    """カスタムパスワードリセットビュー"""
    template_name = 'reservations/password_reset.html'
    email_template_name = 'reservations/password_reset_email.html'
    success_url = '/login/'
    
    def form_valid(self, form):
        messages.success(self.request, 'パスワードリセット用のリンクをメールで送信しました')
        return super().form_valid(form)


# 空室検索
@login_required
def room_search(request):
    """空室検索・一覧画面"""
    rooms = []
    search_params = {}
    
    # 部屋タイプの選択肢を取得
    room_types = RoomType.objects.all()
    
    if request.method == 'GET' and 'reserve_start_date' in request.GET:
        form = RoomSearchForm(request.GET)
        
        # フォームに部屋タイプの選択肢を動的に設定
        choices = [('', 'すべて')] + [(rt.type, rt.type) for rt in room_types]
        form.fields['room_type'].widget.choices = choices
        
        if form.is_valid():
            start_date = form.cleaned_data['reserve_start_date']
            end_date = form.cleaned_data['reserve_end_date']
            room_type = form.cleaned_data.get('room_type')
            guests = form.cleaned_data.get('guests')
            
            search_params = {
                'start_date': start_date,
                'end_date': end_date,
                'nights': (end_date - start_date).days
            }
            
            # 空室を検索
            rooms = Room.objects.all()
            
            # 部屋タイプでフィルタ
            if room_type:
                rooms = rooms.filter(type=room_type)
            
            # 人数でフィルタ
            if guests:
                rooms = rooms.filter(person__gte=guests)
            
            # 予約済みの部屋を除外
            reserved_rooms = Reserve.objects.filter(
                Q(reserve_start_date__lt=end_date) & Q(reserve_end_date__gt=start_date),
                status__in=['confirmed', 'pending'],
                is_delete=False
            ).values_list('room_id', flat=True)
            
            rooms = rooms.exclude(room_id__in=reserved_rooms)
            
            # 各部屋の合計料金を追加
            for room in rooms:
                room.total_fee = room.fee * search_params['nights']
    else:
        form = RoomSearchForm()
        # フォームに部屋タイプの選択肢を動的に設定
        choices = [('', 'すべて')] + [(rt.type, rt.type) for rt in room_types]
        form.fields['room_type'].widget.choices = choices
    
    context = {
        'form': form,
        'rooms': rooms,
        'search_params': search_params
    }
    
    return render(request, 'reservations/room_search.html', context)


# 部屋詳細
@login_required
def room_detail(request, room_id):
    """部屋詳細画面"""
    room = get_object_or_404(Room, room_id=room_id)
    
    # セッションから検索パラメータを取得
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')
    
    context = {
        'room': room,
        'start_date': start_date_str,
        'end_date': end_date_str,
    }
    
    if start_date_str and end_date_str:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        nights = (end_date - start_date).days
        total_fee = room.fee * nights
        
        context.update({
            'start_date_obj': start_date,
            'end_date_obj': end_date,
            'nights': nights,
            'total_fee': total_fee
        })
    
    return render(request, 'reservations/room_detail.html', context)


# 予約確認
@login_required
def reservation_confirm(request):
    """予約内容確認画面"""
    room_id = request.GET.get('room_id')
    start_date_str = request.GET.get('start_date')
    end_date_str = request.GET.get('end_date')
    
    if not all([room_id, start_date_str, end_date_str]):
        messages.error(request, '予約情報が不足しています')
        return redirect('room_search')
    
    room = get_object_or_404(Room, room_id=room_id)
    start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
    end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
    nights = (end_date - start_date).days
    total_fee = room.fee * nights
    
    if request.method == 'POST':
        form = ReservationForm(request.POST)
        if form.is_valid():
            # 予約を作成
            reserve = Reserve.objects.create(
                customer=request.user,
                room=room,
                reserve_start_date=start_date,
                reserve_end_date=end_date,
                status='confirmed',
                is_payed=True,
                payment_method=form.cleaned_data['payment_method'],
                payment_date=timezone.now()
            )
            
            # 予約履歴を作成
            create_reserve_history(
                reserve=reserve,
                changed_by=request.user.username,
                old_status='',
                new_status='confirmed',
                description='オンライン予約で新規作成'
            )
            
            # 予約完了メール送信（擬似）
            send_email_notification('reservation_complete', {
                '宛先': request.user.email,
                '予約番号': f'RES-{reserve.reserve_id:06d}',
                '部屋': f'{room.room_no}（{room.type}）',
                '期間': f'{start_date} 〜 {end_date}',
                '合計金額': f'¥{total_fee:,.0f}'
            })
            
            # スタッフへ通知メール送信（擬似）
            send_email_notification('new_reservation_staff', {
                '宛先': 'staff@hotel.example.com',
                '予約番号': f'RES-{reserve.reserve_id:06d}',
                '顧客': request.user.username,
                '部屋': f'{room.room_no}（{room.type}）',
                '期間': f'{start_date} 〜 {end_date}'
            })
            
            messages.success(request, '予約が完了しました')
            return redirect('reservation_complete', reserve_id=reserve.reserve_id)
    else:
        form = ReservationForm()
    
    context = {
        'room': room,
        'start_date': start_date,
        'end_date': end_date,
        'nights': nights,
        'total_fee': total_fee,
        'form': form
    }
    
    return render(request, 'reservations/reservation_confirm.html', context)


# 予約完了
@login_required
def reservation_complete(request, reserve_id):
    """予約完了画面"""
    reserve = get_object_or_404(Reserve, reserve_id=reserve_id, customer=request.user)
    
    context = {
        'reserve': reserve,
        'nights': reserve.get_nights(),
        'total_fee': reserve.get_total_fee()
    }
    
    return render(request, 'reservations/reservation_complete.html', context)


# 予約一覧
@login_required
def my_reservations(request):
    """自身の予約一覧画面"""
    reserves = Reserve.objects.filter(
        customer=request.user,
        is_delete=False
    ).select_related('room', 'room__type')
    
    context = {
        'reserves': reserves
    }
    
    return render(request, 'reservations/my_reservations.html', context)


# 予約詳細・キャンセル
@login_required
def reservation_detail(request, reserve_id):
    """予約詳細・キャンセル画面"""
    reserve = get_object_or_404(Reserve, reserve_id=reserve_id, customer=request.user)
    
    # キャンセル期限を計算（予約開始日の24時間前）
    cancel_deadline = datetime.combine(reserve.reserve_start_date, datetime.min.time()) - timedelta(days=1)
    can_cancel = timezone.now() < timezone.make_aware(cancel_deadline) and reserve.status == 'confirmed'
    
    if request.method == 'POST' and 'cancel' in request.POST:
        if can_cancel:
            old_status = reserve.status
            reserve.status = 'canceled'
            reserve.save()
            
            # 予約履歴を作成
            create_reserve_history(
                reserve=reserve,
                changed_by=request.user.username,
                old_status=old_status,
                new_status='canceled',
                description='顧客によるキャンセル'
            )
            
            # キャンセル通知メール送信（擬似）
            send_email_notification('reservation_canceled', {
                '宛先': request.user.email,
                '予約番号': f'RES-{reserve.reserve_id:06d}',
                '部屋': f'{reserve.room.room_no}（{reserve.room.type}）',
                '期間': f'{reserve.reserve_start_date} 〜 {reserve.reserve_end_date}'
            })
            
            messages.success(request, '予約をキャンセルしました')
            return redirect('my_reservations')
        else:
            messages.error(request, 'キャンセル期限を過ぎています')
    
    context = {
        'reserve': reserve,
        'nights': reserve.get_nights(),
        'total_fee': reserve.get_total_fee(),
        'can_cancel': can_cancel,
        'cancel_deadline': cancel_deadline
    }
    
    return render(request, 'reservations/reservation_detail.html', context)


# スタッフ用ビュー
@login_required
@user_passes_test(is_staff_user)
def staff_reservations(request):
    """電話予約受付画面（スタッフ用）"""
    # 実装は次のステップで追加
    return render(request, 'reservations/staff_reservations.html')


@login_required
@user_passes_test(is_staff_user)
def staff_all_reservations(request):
    """全予約一覧画面（スタッフ用）"""
    # フィルタパラメータを取得
    status_filter = request.GET.get('status', '')
    date_filter = request.GET.get('date', '')
    
    # 全予約を取得
    reserves = Reserve.objects.select_related('customer', 'room', 'room__type').order_by('-reserve_date')
    
    # ステータスでフィルタ
    if status_filter:
        reserves = reserves.filter(status=status_filter)
    
    # 日付でフィルタ
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, '%Y-%m-%d').date()
            reserves = reserves.filter(reserve_start_date=filter_date)
        except ValueError:
            pass
    
    # 論理削除されていないものだけ表示
    reserves = reserves.filter(is_delete=False)
    
    context = {
        'reserves': reserves,
        'status_filter': status_filter,
        'date_filter': date_filter,
    }
    
    return render(request, 'reservations/staff_all_reservations.html', context)
