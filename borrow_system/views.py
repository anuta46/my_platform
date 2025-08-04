# borrow_system/views.py

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.contrib import messages
from .models import Item, Loan
from .forms import RegistrationForm # Import RegistrationForm
from django.contrib.auth import get_user_model

# Use get_user_model() to reference the custom User model
User = get_user_model()

# View for the homepage
def homepage(request):
    """
    Displays a list of all available items for the user's organization.
    """
    items = Item.objects.none() # Initialize an empty queryset
    is_in_organization = False
    
    if request.user.is_authenticated and request.user.organization:
        # If the user is logged in and has an organization, display items specific to that organization.
        items = Item.objects.filter(
            is_available=True, 
            organization=request.user.organization
        ).order_by('name')
        is_in_organization = True
    elif request.user.is_authenticated and not request.user.organization:
        # If the user is logged in but has no organization, display no items.
        is_in_organization = False
    else:
        # If the user is not logged in, display no items and suggest logging in.
        is_in_organization = False

    context = {
        'items': items,
        'is_in_organization': is_in_organization
    }
    return render(request, 'borrow_system/homepage.html', context)


# View to submit a loan request
@login_required
def request_loan(request, item_id):
    """
    Handles the submission of a loan request.
    """
    item = get_object_or_404(Item, pk=item_id)
    
    # Check if the user is in the same organization as the item.
    if not request.user.organization or item.organization != request.user.organization:
        messages.error(request, "ไม่สามารถยืมสิ่งของนี้ได้ เนื่องจากไม่ได้อยู่ในองค์กรเดียวกัน")
        return redirect('homepage')

    if not item.is_available:
        messages.warning(request, "ไม่สามารถยืมสิ่งของนี้ได้ สิ่งของไม่พร้อมใช้งาน")
        return redirect('homepage')

    if request.method == 'POST':
        loan = Loan.objects.create(
            item=item,
            borrower=request.user,
            organization=item.organization,
            due_date=timezone.now() + timezone.timedelta(days=7) # Set due date to 7 days from now
        )
        item.is_available = False
        item.save()
        messages.success(request, f"ยื่นคำขอยืม '{item.name}' สำเร็จ! กรุณารอผู้ดูแลระบบอนุมัติ")
        return redirect('my_loans')
    
    context = {
        'item': item,
    }
    return render(request, 'borrow_system/request_loan.html', context)


# View to return an item
@login_required
def return_item(request, loan_id):
    """
    Handles the return of a borrowed item.
    """
    loan = get_object_or_404(Loan, pk=loan_id, borrower=request.user)
    if request.method == 'POST':
        loan.status = 'returned'
        loan.return_date = timezone.now()
        loan.save()
        
        loan.item.is_available = True
        loan.item.save()
        
        messages.success(request, f"คืนสิ่งของ '{loan.item.name}' สำเร็จ!")
        return redirect('my_loans')
    
    messages.error(request, "คำขอไม่ถูกต้อง")
    return redirect('my_loans')


# View to display my loan history
@login_required
def my_loans(request):
    """
    Displays the user's complete loan history.
    """
    my_loans = Loan.objects.filter(borrower=request.user).order_by('-loan_date')
    context = {
        'my_loans': my_loans,
    }
    return render(request, 'borrow_system/my_loans.html', context)


# View for user registration
def register(request):
    """
    Handles new user registration.
    """
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.organization = None # Assign no organization on registration
            user.save()
            messages.success(request, "สมัครสมาชิกสำเร็จ! กรุณาเข้าสู่ระบบ")
            return redirect('login')
    else:
        form = RegistrationForm()
    
    context = {
        'form': form,
    }
    return render(request, 'registration/register.html', context)


# View for the admin dashboard
@login_required
def admin_dashboard(request):
    """
    Displays the admin dashboard, showing pending loan requests,
    all items, and all loan history for the user's organization.
    """
    if not request.user.is_staff or not request.user.organization:
        messages.warning(request, "คุณไม่มีสิทธิ์เข้าถึงหน้านี้ หรือไม่มีองค์กรสังกัด")
        return redirect('homepage')
        
    user_organization = request.user.organization
    
    pending_loans = Loan.objects.filter(
        status='pending', 
        organization=user_organization
    ).order_by('loan_date')
    
    all_items = Item.objects.filter(
        organization=user_organization
    ).order_by('name')
    
    all_loans = Loan.objects.filter(
        organization=user_organization
    ).order_by('-loan_date')
    
    context = {
        'pending_loans': pending_loans,
        'all_items': all_items,
        'all_loans': all_loans,
    }
    return render(request, 'borrow_system/admin_dashboard.html', context)


# View to approve a loan
@login_required
def approve_loan(request, loan_id):
    """
    Handles the approval of a loan request.
    """
    if not request.user.is_staff or not request.user.organization:
        messages.warning(request, "คุณไม่มีสิทธิ์ดำเนินการนี้")
        return redirect('homepage')
    
    if request.method == 'POST':
        loan = get_object_or_404(Loan, pk=loan_id, status='pending', organization=request.user.organization)
        loan.status = 'approved'
        loan.save()
        messages.success(request, f"อนุมัติคำขอยืมของ '{loan.item.name}' สำเร็จ!")
    
    return redirect('admin_dashboard')


# View to reject a loan
@login_required
def reject_loan(request, loan_id):
    """
    Handles the rejection of a loan request.
    """
    if not request.user.is_staff or not request.user.organization:
        messages.warning(request, "คุณไม่มีสิทธิ์ดำเนินการนี้")
        return redirect('homepage')
        
    if request.method == 'POST':
        loan = get_object_or_404(Loan, pk=loan_id, status='pending', organization=request.user.organization)
        loan.status = 'rejected'
        loan.item.is_available = True
        loan.item.save()
        loan.save()
        messages.success(request, f"ปฏิเสธคำขอยืมของ '{loan.item.name}' สำเร็จ!")
        
    return redirect('admin_dashboard')
