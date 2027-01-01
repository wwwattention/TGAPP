from django.urls import path

from . import views

urlpatterns = [
    path("products/", views.ProductListView.as_view()),
    path("products/<slug:slug>/chapters/", views.ChapterListView.as_view()),
    path("tonconnect-manifest.json", views.TonConnectManifestView.as_view()),
    path("orders/", views.OrderListView.as_view()),
    path("orders/<slug:code>/", views.OrderView.as_view()),
    path("bot/pre-checkout/", views.PreCheckoutView.as_view()),
    path("bot/payments/", views.PaymentView.as_view()),
    path("bot/refunds/", views.RefundView.as_view()),
]
