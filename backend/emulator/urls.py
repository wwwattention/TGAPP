from django.urls import path

from . import views

urlpatterns = [
    path("init-data/", views.InitDataView.as_view()),
    path("invoices/<slug:code>/", views.InvoiceView.as_view()),
    path("transfers/<slug:code>/", views.TransferView.as_view()),
    path("messages/", views.MessagesView.as_view()),
]
