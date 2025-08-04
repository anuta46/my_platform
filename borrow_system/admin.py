# borrow_system/admin.py

from django.contrib import admin
from django.utils import timezone
from .models import CustomUser, Organization, Category, Item, Loan

# --- Actions สำหรับอนุมัติ/ไม่อนุมัติการยืมใน Admin Panel ---

@admin.action(description="อนุมัติคำขอยืมที่เลือก")
def approve_loan(modeladmin, request, queryset):
    """ตั้งค่าสถานะการยืมเป็น 'อนุมัติแล้ว'"""
    # กรองเฉพาะรายการที่ยังรอการอนุมัติอยู่
    pending_loans = queryset.filter(status='pending')
    if pending_loans.exists():
        pending_loans.update(status='approved', approved_by=request.user)
        modeladmin.message_user(request, f"{pending_loans.count()} รายการถูกอนุมัติแล้ว", level='success')
    else:
        modeladmin.message_user(request, "ไม่พบรายการยืมที่รอการอนุมัติ", level='warning')

@admin.action(description="ไม่อนุมัติคำขอยืมที่เลือก")
def reject_loan(modeladmin, request, queryset):
    """ตั้งค่าสถานะการยืมเป็น 'ไม่อนุมัติ'"""
    # กรองเฉพาะรายการที่ยังรอการอนุมัติอยู่
    pending_loans = queryset.filter(status='pending')
    if pending_loans.exists():
        for loan in pending_loans:
            loan.status = 'rejected'
            # คืนสถานะสิ่งของให้ว่างอีกครั้งเมื่อคำขอถูกปฏิเสธ
            loan.item.is_available = True
            loan.item.save()
            loan.save()
        modeladmin.message_user(request, f"{pending_loans.count()} รายการถูกไม่อนุมัติแล้ว", level='success')
    else:
        modeladmin.message_user(request, "ไม่พบรายการยืมที่รอการอนุมัติ", level='warning')

# --- Admin Models ---

class CustomUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'organization', 'is_staff')
    list_filter = ('organization', 'is_staff')
    search_fields = ('username', 'email')
    
class LoanAdmin(admin.ModelAdmin):
    # เพิ่ม is_overdue เข้ามาใน list_display อีกครั้ง
    list_display = ('item', 'borrower', 'loan_date', 'due_date', 'status', 'is_overdue', 'approved_by')
    list_filter = ('status', 'organization', 'loan_date', 'due_date')
    search_fields = ('item__name', 'borrower__username')
    actions = [approve_loan, reject_loan] # เพิ่ม Actions สำหรับการอนุมัติ/ไม่อนุมัติ

    # สร้างเมธอด is_overdue เพื่อตรวจสอบว่าเกินกำหนดหรือไม่
    def is_overdue(self, obj):
        if obj.return_date:
            return False
        return obj.due_date < timezone.now()
    is_overdue.boolean = True
    is_overdue.short_description = 'เกินกำหนด'

# --- การลงทะเบียนโมเดล ---

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(Organization)
admin.site.register(Category)
admin.site.register(Item)
admin.site.register(Loan, LoanAdmin)
