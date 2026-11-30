from django.urls import path
from . import views

from django.urls import path
from . import views

urlpatterns = [
    path("sample/submit", views.submit_sample),
    path("sample/<str:sample_id>", views.lookup_sample),
]