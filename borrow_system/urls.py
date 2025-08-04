# borrow_system/urls.py

from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # URL สำหรับสมัครสมาชิกและเข้าสู่ระบบ/ออกจากระบบ
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='homepage'), name='logout'),

    # URL ของระบบยืม-คืน
    path('', views.homepage, name='homepage'),
    path('request-loan/<int:item_id>/', views.request_loan, name='request_loan'),
    path('return/<int:loan_id>/', views.return_item, name='return_item'),
    path('my-loans/', views.my_loans, name='my_loans'),
    
    # URL สำหรับแดชบอร์ดผู้ดูแลระบบ
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/approve/<int:loan_id>/', views.approve_loan, name='approve_loan'),
    path('admin/reject/<int:loan_id>/', views.reject_loan, name='reject_loan'),
]
