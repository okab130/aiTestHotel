from django.contrib import admin
from .models import Hotel, RoomType, Room, Customer, Reserve, CheckInOut, ReserveHistory


@admin.register(Hotel)
class HotelAdmin(admin.ModelAdmin):
    list_display = ('bldg_no', 'postno', 'address', 'tel')
    search_fields = ('address',)


@admin.register(RoomType)
class RoomTypeAdmin(admin.ModelAdmin):
    list_display = ('type', 'description')
    search_fields = ('type',)


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_id', 'bldg_no', 'room_no', 'type', 'person', 'fee')
    list_filter = ('type', 'bldg_no')
    search_fields = ('room_no',)
    ordering = ('room_no',)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ('user', 'name', 'phone', 'age', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name', 'phone', 'user__email')


@admin.register(Reserve)
class ReserveAdmin(admin.ModelAdmin):
    list_display = ('reserve_id', 'customer', 'room', 'reserve_start_date', 'reserve_end_date', 
                    'status', 'is_payed', 'payment_method', 'get_total_fee')
    list_filter = ('status', 'is_payed', 'payment_method', 'reserve_start_date')
    search_fields = ('customer__username', 'customer__email', 'room__room_no')
    date_hierarchy = 'reserve_start_date'
    ordering = ('-reserve_date',)
    
    def get_total_fee(self, obj):
        return f'¥{obj.get_total_fee():,.0f}'
    get_total_fee.short_description = '合計料金'


@admin.register(CheckInOut)
class CheckInOutAdmin(admin.ModelAdmin):
    list_display = ('checkinout_id', 'reserve', 'customer', 'room', 'checkin_date', 'checkout_date')
    list_filter = ('checkin_date', 'checkout_date')
    search_fields = ('customer__username', 'reserve__reserve_id')
    date_hierarchy = 'checkin_date'


@admin.register(ReserveHistory)
class ReserveHistoryAdmin(admin.ModelAdmin):
    list_display = ('history_id', 'reserve', 'change_date', 'changed_by', 'old_status', 'new_status')
    list_filter = ('change_date', 'new_status')
    search_fields = ('reserve__reserve_id', 'changed_by')
    date_hierarchy = 'change_date'
    readonly_fields = ('change_date',)
