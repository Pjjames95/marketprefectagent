from django.urls import path
from . import views

urlpatterns = [
    path('generate-plan/', views.generate_financial_plan, name='generate-plan'),
    path('plan/<uuid:goal_id>/', views.get_financial_plan, name='get-plan'),
    path('user-plans/<str:user_session>/', views.user_financial_plans, name='user-plans'),
]