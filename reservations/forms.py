from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from .models import Customer, Reserve


class SignUpForm(UserCreationForm):
    """顧客登録フォーム"""
    email = forms.EmailField(
        required=True,
        label='メールアドレス',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'example@email.com'})
    )
    name = forms.CharField(
        max_length=100,
        required=True,
        label='氏名',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    phone = forms.CharField(
        max_length=20,
        required=True,
        label='電話番号',
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '09012345678'})
    )
    age = forms.IntegerField(
        required=False,
        label='年齢',
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )
    address = forms.CharField(
        max_length=200,
        required=False,
        label='住所',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ('email', 'password1', 'password2', 'name', 'phone', 'age', 'address')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs['class'] = 'form-control'
        self.fields['password1'].label = 'パスワード'
        self.fields['password2'].widget.attrs['class'] = 'form-control'
        self.fields['password2'].label = 'パスワード（確認）'

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data['email']
        user.email = self.cleaned_data['email']
        
        if commit:
            user.save()
            # 顧客情報を作成
            Customer.objects.create(
                user=user,
                name=self.cleaned_data['name'],
                phone=self.cleaned_data['phone'],
                age=self.cleaned_data.get('age'),
                address=self.cleaned_data.get('address', '')
            )
        return user


class RoomSearchForm(forms.Form):
    """空室検索フォーム"""
    reserve_start_date = forms.DateField(
        required=True,
        label='予約開始日',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    reserve_end_date = forms.DateField(
        required=True,
        label='予約終了日',
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    room_type = forms.CharField(
        required=False,
        label='部屋タイプ',
        widget=forms.Select(attrs={'class': 'form-select'}, choices=[('', 'すべて')])
    )
    guests = forms.IntegerField(
        required=False,
        label='宿泊人数',
        initial=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': '1'})
    )

    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('reserve_start_date')
        end_date = cleaned_data.get('reserve_end_date')

        if start_date and end_date:
            # 予約開始日が当日以降かチェック
            from datetime import date
            if start_date < date.today():
                raise forms.ValidationError('予約開始日は当日以降を指定してください')
            
            # 予約終了日が開始日より後かチェック
            if end_date <= start_date:
                raise forms.ValidationError('予約終了日は予約開始日より後を指定してください')
            
            # 予約期間が30日以内かチェック
            days = (end_date - start_date).days
            if days > 30:
                raise forms.ValidationError('予約期間は最長30日間までです')

        return cleaned_data


class ReservationForm(forms.ModelForm):
    """予約フォーム"""
    payment_method = forms.ChoiceField(
        choices=Reserve.PAYMENT_METHOD_CHOICES,
        required=True,
        label='支払い方法',
        widget=forms.RadioSelect()
    )

    class Meta:
        model = Reserve
        fields = ['payment_method']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['payment_method'].initial = 'credit_card'


class StaffReservationForm(forms.ModelForm):
    """スタッフ用予約フォーム（電話予約受付）"""
    customer_name = forms.CharField(
        max_length=100,
        required=True,
        label='顧客名',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    customer_phone = forms.CharField(
        max_length=20,
        required=True,
        label='電話番号',
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    customer_email = forms.EmailField(
        required=False,
        label='メールアドレス',
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    memo = forms.CharField(
        required=False,
        label='予約メモ',
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 3})
    )

    class Meta:
        model = Reserve
        fields = ['customer_name', 'customer_phone', 'customer_email', 'memo']
