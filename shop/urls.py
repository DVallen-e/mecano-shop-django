"""Named routes for storefront, checkout, Stripe callbacks, and authentication."""

from django.urls import path
from . import views

urlpatterns = [
    # Checkout is split into an authenticated order action, user return page,
    # and a server-to-server webhook endpoint.
    path("", views.index, name="index"),
    path("product=/<slug:slug>/", views.product_detail, name="product_detail"),
    path("category/<slug:slug>/",views.category_detail,name="category_detail"),
    path("cart/", views.cart, name="cart"),
    path("cart/add/<slug:slug>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<slug:slug>/", views.remove_from_cart, name="remove_from_cart"),
    path("orders/<int:order_id>/pay/",views.create_checkout_session,name="create_checkout_session",),
    path("payments/return/", views.payment_return, name="payment_return"),
    path("payments/webhook/stripe/", views.stripe_webhook, name="stripe_webhook"),
    path("login/", views.login_page, name="login"),
    path("register/",views.register_page,name="register"),
    path("profile/", views.profile, name="profile"),
    path("auth/google/", views.google_login, name="google_login"),
    path("auth/google/callback/",views.google_callback,name="google_callback",),
    path("auth/logout/", views.logout_view, name="logout"),
    path("contact/", views.contact, name="contact"),
    path('verify-email/', views.verify_email, name='verify_email'),
    path('reset-password/', views.reset_password, name='reset_password'),
    path('reset-password-confirm/<uidb64>/<token>/',views.password_reset_confirm,name='password_reset_confirm'),
    path('profile/update/', views.update_profile, name='update_profile'),

]