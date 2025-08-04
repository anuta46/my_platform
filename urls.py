"""
my_platform URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # URL ของแอปพลิเคชัน borrow_system
    # การใส่ URL ของแอปฯ นี้ก่อน admin จะช่วยแก้ปัญหาความขัดแย้งของ URL
    path('', include('borrow_system.urls')),
    
    # URL ของระบบ Admin หลักของ Django
    path('admin/', admin.site.urls),
]

# การตั้งค่าสำหรับ media files ในโหมด DEBUG
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
