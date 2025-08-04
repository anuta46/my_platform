# borrow_system/forms.py

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from .models import Loan, Organization # Import only the models needed directly

# ใช้ get_user_model() เพื่ออ้างอิงถึงโมเดล User ที่กำหนดเองอย่างถูกต้อง
User = get_user_model()

class LoanRequestForm(forms.ModelForm):
    """
    ฟอร์มสำหรับการยื่นคำขอยืมสิ่งของ
    """
    class Meta:
        model = Loan
        # ไม่จำเป็นต้องมี fields เนื่องจาก view จะจัดการข้อมูลเอง
        fields = []

class RegistrationForm(UserCreationForm):
    """
    ฟอร์มสำหรับการลงทะเบียนผู้ใช้ใหม่
    เพิ่ม fields 'email' และ 'organization'
    """
    # Use ModelChoiceField for the organization
    organization = forms.ModelChoiceField(
        queryset=Organization.objects.all(),
        empty_label="Select an Organization",
        required=True
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email', 'organization',)
