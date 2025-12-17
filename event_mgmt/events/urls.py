from django.urls import path
from . import views

urlpatterns = [
    path('', views.landing_page, name='landing_page'),
    path('login/', views.login_view, name='login_view'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),

    # password / auth helpers
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path("verify-email/<str:token>/", views.verify_email, name="verify_email"),

    # main event pages
    path('home/', views.home, name='home'),
    path('add/', views.add_event, name='add_event'),
    path('edit/<int:event_id>/', views.edit_event, name='edit_event'),
    path('delete/<int:event_id>/', views.delete_event, name='delete_event'),
    path('event/<int:event_id>/', views.event_details, name='event_details'),

    # payment flows
    path('event/<int:event_id>/payment/', views.event_payment, name='event_payment'),
    path('event/<int:event_id>/confirm-payment/', views.confirm_payment, name='confirm_payment'),
    path('payment-module/', views.payment_module, name='payment_module'),
    path('confirm-payment/', views.confirm_payment, name='confirm_payment'),  # if you need a generic confirm
    path('payment-receipt/<int:registration_id>/', views.download_payment_receipt, name='download_receipt'),

    # profile
    path('profile/', views.user_profile, name='user_profile'),

    # reports
    path('reports/submit/', views.create_report, name='create_report'),
    path('reports/admin/', views.report_list, name='report_list'),
    path('reports/admin/<int:pk>/', views.report_update, name='report_update'),

    # admin-only user lists
    path('registered-users/admin/', views.registered_users, name='registered_users'),
    path('users-list/admin/', views.users_list, name='users_list'),
]
