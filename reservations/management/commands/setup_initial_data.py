from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from reservations.models import Hotel, RoomType, Room, Customer


class Command(BaseCommand):
    help = '初期データを投入します'

    def handle(self, *args, **options):
        self.stdout.write('初期データを投入します...')
        
        # ホテルマスタ
        hotel, created = Hotel.objects.get_or_create(
            bldg_no=1,
            defaults={
                'postno': '100-0001',
                'address': '東京都千代田区千代田1-1-1',
                'tel': '03-1234-5678'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'ホテル作成: {hotel}'))
        
        # 部屋タイプマスタ
        room_types_data = [
            ('シングル', 'シングルベッド1台、1名様向け'),
            ('ダブル', 'ダブルベッド1台、2名様向け'),
            ('ツイン', 'シングルベッド2台、2名様向け'),
            ('スイート', '広々とした高級客室、4名様まで対応'),
        ]
        
        for type_name, description in room_types_data:
            room_type, created = RoomType.objects.get_or_create(
                type=type_name,
                defaults={'description': description}
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'部屋タイプ作成: {room_type}'))
        
        # 部屋マスタ
        rooms_data = [
            # シングル (101-105)
            (101, 'シングル', 1, 8000),
            (102, 'シングル', 1, 8000),
            (103, 'シングル', 1, 8000),
            (104, 'シングル', 1, 8000),
            (105, 'シングル', 1, 8000),
            # ダブル (201-203)
            (201, 'ダブル', 2, 12000),
            (202, 'ダブル', 2, 12000),
            (203, 'ダブル', 2, 12000),
            # ツイン (301-303)
            (301, 'ツイン', 2, 15000),
            (302, 'ツイン', 2, 15000),
            (303, 'ツイン', 2, 15000),
            # スイート (401-402)
            (401, 'スイート', 4, 30000),
            (402, 'スイート', 4, 30000),
        ]
        
        for room_no, type_name, person, fee in rooms_data:
            room_type = RoomType.objects.get(type=type_name)
            room, created = Room.objects.get_or_create(
                bldg_no=hotel,
                room_no=room_no,
                defaults={
                    'type': room_type,
                    'person': person,
                    'fee': fee
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'部屋作成: {room}'))
        
        # 管理者ユーザー作成
        if not User.objects.filter(username='admin@hotel.com').exists():
            admin_user = User.objects.create_superuser(
                username='admin@hotel.com',
                email='admin@hotel.com',
                password='admin123'
            )
            self.stdout.write(self.style.SUCCESS(f'管理者ユーザー作成: {admin_user.username}'))
            self.stdout.write(self.style.WARNING('パスワード: admin123'))
        
        # テスト用スタッフユーザー作成
        if not User.objects.filter(username='staff@hotel.com').exists():
            staff_user = User.objects.create_user(
                username='staff@hotel.com',
                email='staff@hotel.com',
                password='staff123',
                is_staff=True
            )
            Customer.objects.create(
                user=staff_user,
                name='スタッフ　太郎',
                phone='090-0000-0001'
            )
            self.stdout.write(self.style.SUCCESS(f'スタッフユーザー作成: {staff_user.username}'))
            self.stdout.write(self.style.WARNING('パスワード: staff123'))
        
        # テスト用顧客ユーザー作成
        if not User.objects.filter(username='customer@example.com').exists():
            customer_user = User.objects.create_user(
                username='customer@example.com',
                email='customer@example.com',
                password='customer123'
            )
            Customer.objects.create(
                user=customer_user,
                name='顧客　花子',
                phone='090-1111-1111',
                age=30,
                address='東京都渋谷区渋谷1-1-1'
            )
            self.stdout.write(self.style.SUCCESS(f'顧客ユーザー作成: {customer_user.username}'))
            self.stdout.write(self.style.WARNING('パスワード: customer123'))
        
        self.stdout.write(self.style.SUCCESS('\n初期データの投入が完了しました！'))
        self.stdout.write('\n以下のアカウントでログインできます：')
        self.stdout.write('  管理者: admin@hotel.com / admin123')
        self.stdout.write('  スタッフ: staff@hotel.com / staff123')
        self.stdout.write('  顧客: customer@example.com / customer123')
