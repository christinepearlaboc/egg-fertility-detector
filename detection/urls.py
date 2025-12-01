from django.urls import path
from . import views

app_name = 'detection'

urlpatterns = [
    # Root redirects to login
    path('', views.login_view, name='root'),
    
    # Main app pages (protected)
    path('home/', views.home, name='home'),
    path('upload/', views.upload_image, name='upload'),
    path('result/<uuid:image_id>/', views.result, name='result'),
    path('history/', views.history, name='history'),
    path('api/predict/', views.api_predict, name='api_predict'),
    
    # Authentication URLs
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup, name='signup'),
    path('logout/', views.logout_view, name='logout'),
]