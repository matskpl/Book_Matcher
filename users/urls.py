from django.urls import path
from django.contrib.auth import views as auth_views 
from . import views 

urlpatterns = [
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),

    path('login/', auth_views.LoginView.as_view(
        template_name='users/login.html'
    ), name='login'),

    path('logout/', auth_views.LogoutView.as_view(
        template_name='users/logout.html'
    ), name='logout'),
    path('my-books/', views.user_books, name='user_books'),
    path('tinder/', views.tinder, name='tinder'),
    path('swipe/<int:book_id>/', views.swipe_book, name='swipe_book'),
    path('match/<int:user_id>/', views.match_info, name='match'),
    path('all-matches/', views.all_matches, name='all_matches'),
    path('user/<int:user_id>/', views.user_profile, name='user_profile'),
    path('chat/<int:user_id>/', views.chat_view, name='chat'),
    path('admin/chat/<int:user_id>/<int:user2_id>/', views.chat_view, name='admin_chat_view'),
        path('chat/<int:user_id>/send/', views.send_message_ajax, name='send_message_ajax'),
    path('chat/<int:user_id>/messages/', views.get_messages_ajax, name='get_messages_ajax'),
    path('add-friend/<int:user_id>/', views.add_friend, name='add_friend'),
    path('accept-friend/<int:request_id>/', views.accept_friend, name='accept_friend'),
    path('admin-reports/', views.admin_reports, name='admin_reports'),
    path('resolve-report/<int:report_id>/', views.resolve_report, name='resolve_report'),
    path('block/<int:user_id>/', views.toggle_block_user, name='block_user'),
    path('punishment/', views.punishment_page, name='punishment_page'),
    path('punish/<int:user_id>/', views.punish_user, name='punish_user'),
    path('lift-punishment/<int:user_id>/', views.lift_punishment, name='lift_punishment'),
<<<<<<< HEAD
    path('support/', views.support_page, name='support'),
=======
    path('admin/book/<int:book_id>/', views.admin_book_view, name='admin_book_view'),
    path('admin/delete-book/<int:book_id>/', views.admin_delete_book, name='admin_delete_book'),
    
>>>>>>> origin/main
]