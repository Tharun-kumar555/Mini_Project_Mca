from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from .models import Event
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
import qrcode
from io import BytesIO
import base64
from django.utils import timezone
import uuid
from django.core.files.storage import FileSystemStorage
# Import models
from .models import Event, EventRegistration, UserProfile
from .models import Report

from django.contrib.auth.models import User
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import UserProfile

import re
import secrets
import datetime
from django.utils.crypto import get_random_string
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import UserProfile, SignupUser

PHONE_REGEX = re.compile(r"^[6-9][0-9]{9}$")
PASSWORD_REGEX = re.compile(
    r"^(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,10}$"
)
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


PHONE_REGEX = re.compile(r"^[6-9][0-9]{9}$")
PASSWORD_REGEX = re.compile(
    r"^(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,10}$"
)
EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")          # Name
        phone = request.POST.get("phone")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        # Phone validation
        if not PHONE_REGEX.fullmatch(phone or ""):
            return render(request, "signup.html", {
                "error": "Enter a valid 10‑digit phone number starting with 6, 7, 8, or 9."
            })

        # Passwords match
        if password != confirm_password:
            return render(request, "signup.html", {
                "error": "Passwords do not match."
            })

        # Password strength: 8–10 chars, 1 uppercase, 1 number, 1 special
        if not PASSWORD_REGEX.fullmatch(password or ""):
            return render(request, "signup.html", {
                "error": "Password must be 8–10 characters and include at least one uppercase letter, one number, and one special character."
            })

        # Email format
        if not EMAIL_REGEX.fullmatch(email or ""):
            return render(request, "signup.html", {
                "error": "Enter a valid email address."
            })

        # Uniqueness checks
        if User.objects.filter(username=username).exists():
            return render(request, "signup.html", {
                "error": "Username already taken."
            })

        if User.objects.filter(email=email).exists():
            return render(request, "signup.html", {
                "error": "Email already registered."
            })

        if UserProfile.objects.filter(phone=phone).exists():
            return render(request, "signup.html", {
                "error": "Phone number already registered."
            })

        # Create auth user
        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
        )

        # Create profile
        profile = UserProfile.objects.create(
            user=user,
            phone=phone,
        )

        # Save original signup data in separate table
        signup_rec = SignupUser(
            name=username,
            phone=phone,
            email=email,
        )
        signup_rec.set_password(password)
        signup_rec.save()

        # Optional: email verification
        token = get_random_string(32)
        profile.email_token = token
        profile.is_email_verified = False
        profile.save()

        verification_link = request.build_absolute_uri(
            reverse("verify_email", args=[token])
        )

        send_mail(
            subject="Verify your EventHub account",
            message=f"Hi {username},\n\nClick the link to verify your email:\n{verification_link}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[email],
            fail_silently=True,
        )

        messages.success(
            request,
            "Account created. Please check your email to verify, then login."
        )
        return redirect("login_view")

    return render(request, "signup.html")


def login_view(request):
    if request.method == 'POST':
        u = request.POST['username']
        p = request.POST['password']
        login_type = request.POST.get('login_type', '')
        
        # Check if login_type is selected
        if not login_type:
            return render(request, 'login.html', {
                'error': 'Please select your role (User or Admin)'
            })
        
        user = authenticate(username=u, password=p)
        
        if user:
            # Check if admin login is selected but user is not staff
            if login_type == 'admin' and not user.is_staff:
                return render(request, 'login.html', {
                    'error': 'Please enter valid username or password'
                })
            
            # Check if user login is selected but user is staff (admin)
            if login_type == 'user' and user.is_staff:
                return render(request, 'login.html', {
                    'error': 'Please enter valid username or password'
                })
            
            # Login successful
            login(request, user)
            return redirect('home')
        
        # Invalid credentials
        return render(request, 'login.html', {
            'error': 'Invalid username or password'
        })
    
    return render(request, 'login.html')



def logout_view(request):
    logout(request)
    return redirect('landing_page')

@login_required
def home(request):
    search_query = request.GET.get('search', '')
    category_filter = request.GET.get('category', '')

    events = Event.objects.all()  # Show all events to everyone

    if category_filter:
        events = events.filter(category=category_filter)
    if search_query:
        events = events.filter(title__icontains=search_query)

    return render(request, 'home.html', {
        'events': events,
        'search': search_query,
        'category': category_filter,
    })


def is_admin(user):
    return user.is_staff


@login_required
@user_passes_test(is_admin)
def add_event(request):
    if request.method == 'POST':
        title = request.POST['title']
        description = request.POST['description']
        date = request.POST['date']
        time = request.POST['time']
        location = request.POST['location']
        category = request.POST['category']
        amount = request.POST['amount']
        contractor_number = request.POST['contractor_number']
        status = request.POST['status']

        Event.objects.create(
            user=request.user,
            title=title,
            description=description,
            date=date,
            time=time,
            location=location,
            category=category,
            amount=amount,
            contractor_number=contractor_number,
            status=status
        )
        messages.success(request, "Event added successfully!")
        return redirect('home')

    return render(request, 'add_event.html')



def is_admin(user):
    return user.is_staff

@login_required
def create_report(request):
    if request.method == "POST":
        subject = request.POST.get("subject")
        page = request.POST.get("page")
        message_text = request.POST.get("message")

        if not subject or not message_text:
            messages.error(request, "Subject and description are required.")
            return redirect("create_report")

        Report.objects.create(
            user=request.user,
            subject=subject,
            page=page or "",
            message=message_text,
        )
        messages.success(request, "Report sent to admin successfully.")
        return redirect("home")

    return render(request, "report_create.html")

@login_required
def create_report(request):
    if request.method == "POST":
        subject = request.POST.get("subject")
        page = request.POST.get("page")
        message_text = request.POST.get("message")

        if not subject or not message_text:
            messages.error(request, "Subject and description are required.")
            return redirect("create_report")

        Report.objects.create(
            user=request.user,
            subject=subject,
            page=page or "",
            message=message_text,
        )
        messages.success(request, "Report sent to admin successfully.")
        return redirect("create_report")   # user can immediately send another

    return render(request, "report_create.html")


@login_required
@user_passes_test(is_admin)
def report_list(request):
    reports = Report.objects.select_related("user").order_by("-created_at")
    return render(request, "report_list_admin.html", {"reports": reports})

@login_required
@user_passes_test(is_admin)
def report_update(request, pk):
    report = get_object_or_404(Report, pk=pk)

    if request.method == "POST":
        report.status = request.POST.get("status", report.status)
        report.admin_response = request.POST.get("admin_response", report.admin_response)
        report.save()
        messages.success(request, "Report updated.")
        return redirect("report_list")

    return render(request, "report_detail_admin.html", {"report": report})


@login_required
@user_passes_test(is_admin)
def edit_event(request, event_id):
    if not request.user.is_staff:
        messages.error(request, "You are not authorized to edit events.")
        return redirect('home')

    event = get_object_or_404(Event, id=event_id)

    if request.method == 'POST':
        event.title = request.POST.get('title')
        event.description = request.POST.get('description')
        event.date = request.POST.get('date')
        event.time = request.POST.get('time')
        event.location = request.POST.get('location')
        event.amount = request.POST.get('amount')
        event.category = request.POST.get('category')
        event.contractor_number = request.POST.get('contractor_number')
        event.status = request.POST.get('status')
        event.save()
        messages.success(request, 'Event updated successfully!')
        return redirect('home')

    return render(request, 'edit_event.html', {'event': event})


@login_required
@user_passes_test(is_admin)
def delete_event(request, event_id):
    if not request.user.is_staff:
        messages.error(request, "You are not authorized to delete events.")
        return redirect('home')

    event = get_object_or_404(Event, id=event_id)
    event.delete()
    messages.success(request, 'Event deleted successfully!')
    return redirect('home')

from .models import Event, EventRegistration  # Add EventRegistration import

@login_required
def event_details(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    
    # Check if already registered
    existing_registration = EventRegistration.objects.filter(user=request.user, event=event).first()
    already_registered = existing_registration is not None
    payment_completed = existing_registration.payment_status == 'completed' if existing_registration else False

    return render(request, 'event_details.html', {
        'event': event,
        'already_registered': already_registered,
        'payment_completed': payment_completed
    })



@login_required
def event_payment(request, event_id):
    event = get_object_or_404(Event, id=event_id)
    
    # Check if already registered
    existing_registration = EventRegistration.objects.filter(user=request.user, event=event).first()
    
    if existing_registration:
        if existing_registration.payment_status == 'completed':
            messages.info(request, 'You have already registered and paid for this event!')
            return redirect('my_registrations')
        # If payment pending, continue to payment page
    
    # Generate UPI payment string
    upi_id = "tk8615141@ybl"  # Replace with actual UPI ID
    payee_name = "EventHub"
    amount = str(event.amount)
    transaction_note = f"Payment for {event.title}"
    
    # UPI payment URL format
    upi_string = f"upi://pay?pa={upi_id}&pn={payee_name}&am={amount}&tn={transaction_note}&cu=INR"
    
    # Generate QR code
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(upi_string)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Convert to base64 for embedding in HTML
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    img_str = base64.b64encode(buffer.getvalue()).decode()
    
    context = {
        'event': event,
        'qr_code': img_str,
        'upi_id': upi_id,
        'amount': amount,
    }
    
    return render(request, 'event_payment.html', context)


@login_required
def confirm_payment(request, event_id):
    if request.method == 'POST':
        event = get_object_or_404(Event, id=event_id)
        transaction_id = request.POST.get('transaction_id', '').strip()

        # Create or update registration for this user & event
        registration, created = EventRegistration.objects.get_or_create(
            user=request.user,
            event=event,
        )
        registration.payment_status = 'completed'
        registration.transaction_id = transaction_id or str(uuid.uuid4())[:8]
        registration.payment_date = timezone.now()
        registration.save()

        # IMPORTANT: pass context to template
        return render(
            request,
            'payment_success.html',   # match your template filename
            {
                'event': event,
                'transaction_id': registration.transaction_id,
                'registration': registration,
            },
        )

    return redirect('home')


@login_required
def payment_module(request):
    # Get all paid registrations for the user
    paid_registrations = EventRegistration.objects.filter(
        user=request.user,
        payment_status='completed'
    ).select_related('event')
    
    return render(request, 'payment_module.html', {
        'registrations': paid_registrations
    })


@login_required
def download_payment_receipt(request, registration_id):
    registration = get_object_or_404(
        EventRegistration,
        id=registration_id,
        user=request.user
    )
    
    return render(request, 'payment_receipt.html', {
        'registration': registration
    })

def landing_page(request):
    # If user is already logged in, redirect to home
    if request.user.is_authenticated:
        return redirect('home')
    return render(request, 'landing_page.html')



@login_required
def user_profile(request):
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        # Update profile
        profile.bio = request.POST.get('bio', '')
        profile.phone = request.POST.get('phone', '')
        profile.location = request.POST.get('location', '')
        
        # Handle photo upload
        if 'photo' in request.FILES:
            profile.photo = request.FILES['photo']
        
        profile.save()
        messages.success(request, 'Profile updated successfully!')
        return redirect('user_profile')
    
    return render(request, 'user_profile.html', {'profile': profile})

def verify_email(request, token):
    profile = get_object_or_404(UserProfile, email_token=token)
    profile.is_email_verified = True
    profile.email_token = ""
    profile.save()
    messages.success(request, "Email verified successfully. You can now login.")
    return redirect("login_view")


from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.shortcuts import render
from .models import EventRegistration, UserProfile   # adjust import if name differs

def is_admin(user):
    return user.is_staff

@login_required
@user_passes_test(is_admin)
def registered_users(request):
    regs = (
        EventRegistration.objects
        .select_related('user', 'event')
        .order_by('-registered_at')
    )
    return render(request, 'registered_users.html', {'regs': regs})

@login_required
@user_passes_test(is_admin)
def users_list(request):
    users = User.objects.select_related('profile').order_by('date_joined')
    return render(request, 'users_list.html', {'users': users})
import datetime
import secrets

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect
from django.utils import timezone

from .models import SignupUser


# implement this using Twilio / Fast2SMS etc.
def send_sms_otp(phone, otp):
    """
    Send OTP via SMS to the given phone number.
    Implement with your SMS provider (Twilio, Fast2SMS, etc.).
    """
    # Example structure (pseudo-code):
    # from twilio.rest import Client
    # client = Client(settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)
    # client.messages.create(
    #     body=f"Your EventHub OTP is {otp}. It is valid for 2 minutes.",
    #     from_=settings.TWILIO_PHONE_NUMBER,
    #     to=phone,
    # )
    pass
import datetime
import secrets

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.utils import timezone


def forgot_password(request):
    if request.method == "POST":
        step = request.POST.get("step")

        # STEP 1 & RESEND: send OTP (username + email must match)
        if step in ["send_otp", "resend_otp"]:
            if step == "send_otp":
                username = request.POST.get("username", "").strip()
                email = request.POST.get("contact", "").strip()
            else:  # resend_otp → read from session
                username = (request.session.get("fp_username") or "").strip()
                email = (request.session.get("fp_email") or "").strip()

            if not username or not email:
                messages.error(request, "Username and email are required.")
                return render(request, "forgot_password.html", {"step": "send_otp"})

            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                messages.error(request, "Username not found. Please enter registered username.")
                return render(request, "forgot_password.html", {"step": "send_otp"})

            if email.lower() != (user.email or "").lower():
                messages.error(request, "Entered email does not match this username.")
                return render(request, "forgot_password.html", {"step": "send_otp"})

            # simple rate limit – 60 seconds between OTPs
            last_sent_str = request.session.get("fp_last_sent")
            if last_sent_str:
                last_sent = datetime.datetime.fromisoformat(last_sent_str)
                if (timezone.now() - last_sent).total_seconds() < 60:
                    messages.error(request, "Please wait a moment before requesting another OTP.")
                    return render(
                        request,
                        "forgot_password.html",
                        {"step": "verify_otp", "username": username, "contact": email},
                    )

            # secure 6-digit OTP
            otp = secrets.randbelow(900000) + 100000

            # store in session
            request.session["fp_username"] = user.username
            request.session["fp_email"] = email
            request.session["fp_otp"] = str(otp)
            request.session["fp_otp_expiry"] = (
                timezone.now() + datetime.timedelta(minutes=2)
            ).isoformat()
            request.session["fp_last_sent"] = timezone.now().isoformat()

            # send OTP via email
            send_mail(
                subject="EventHub Password Reset OTP",
                message=f"Your OTP for password reset is: {otp}. It is valid for 2 minutes.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )  # [web:129]

            messages.success(request, "OTP sent to your registered email.")
            return render(
                request,
                "forgot_password.html",
                {
                    "step": "verify_otp",
                    "contact": email,
                    "username": username,
                },
            )

        # STEP 2: verify OTP
        elif step == "verify_otp":
            entered_otp = request.POST.get("otp", "").strip()
            session_otp = request.session.get("fp_otp")
            expiry_str = request.session.get("fp_otp_expiry")

            # format check
            if not entered_otp or not entered_otp.isdigit() or len(entered_otp) != 6:
                messages.error(request, "OTP must be a 6-digit number.")
                return render(request, "forgot_password.html", {"step": "verify_otp"})

            # session / expiry checks
            if not session_otp or not expiry_str:
                messages.error(request, "OTP session expired. Please request a new OTP.")
                return render(request, "forgot_password.html", {"step": "send_otp"})

            expiry = datetime.datetime.fromisoformat(expiry_str)
            if timezone.now() > expiry:
                messages.error(request, "OTP expired. Please request a new OTP.")
                for key in ["fp_otp", "fp_otp_expiry"]:
                    request.session.pop(key, None)
                return render(request, "forgot_password.html", {"step": "send_otp"})

            if entered_otp != session_otp:
                messages.error(request, "Invalid OTP. Please try again.")
                return render(request, "forgot_password.html", {"step": "verify_otp"})

            # OTP correct → move to password step and clear OTP
            for key in ["fp_otp", "fp_otp_expiry"]:
                request.session.pop(key, None)

            return render(request, "forgot_password.html", {"step": "set_password"})

        # STEP 3: set new password
        elif step == "set_password":
            new_password = request.POST.get("new_password", "")
            confirm_password = request.POST.get("confirm_password", "")

            if new_password != confirm_password:
                messages.error(request, "Passwords do not match.")
                return render(request, "forgot_password.html", {"step": "set_password"})

            username = request.session.get("fp_username")
            if not username:
                messages.error(request, "Session expired. Please start again.")
                return render(request, "forgot_password.html", {"step": "send_otp"})

            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                messages.error(request, "User not found. Please start again.")
                return render(request, "forgot_password.html", {"step": "send_otp"})

            try:
                validate_password(new_password, user=user)  # [web:44][web:50]
            except ValidationError as e:
                for msg in e.messages:
                    messages.error(request, msg)
                return render(request, "forgot_password.html", {"step": "set_password"})

            user.set_password(new_password)
            user.save()

            # clear all session data for this flow
            for key in ["fp_username", "fp_email", "fp_otp", "fp_otp_expiry", "fp_last_sent"]:
                request.session.pop(key, None)

            messages.success(request, "Password changed successfully. Please login.")
            return redirect("login_view")

    # GET request
    return render(request, "forgot_password.html", {"step": "send_otp"})
