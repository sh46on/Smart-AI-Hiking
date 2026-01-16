"""
URL configuration for smart_hiking project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from HikingApp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.home,name='home'),
    path('about/',views.about,name='about'),
    path('contact/',views.contact,name='contact'),
    path('blog/',views.blog,name='blog'),
    path('gallery/',views.gallery,name='gallery'),
    path('single_post/',views.single_post,name='single_post'),

    path('register/', views.auth_page, name='registration'),
    path('logouts/', views.logouts, name='logouts'),

#admin
    path('admin_home/', views.admin_home, name='admin_home'),
    path('user_management/', views.user_management, name='user_management'),
 
    path('emergency_logs/', views.emergency_logs, name='emergency_logs'),

    path('admin_enquiries/', views.admin_enquiries, name='admin_enquiries'),
    
    path('trails/', views.add_trails, name='trails'),
    path('trails/edit/<int:trail_id>/', views.edit_trail, name='edit_trail'),
    path('trails/delete/<int:trail_id>/', views.delete_trail, name='delete_trail'),

    path('manage_achievements/', views.manage_achievements, name='manage_achievements'),
    path('manage_achievements/delete/<int:achievement_id>/', views.delete_achievement, name='delete_achievement'),

    path('approve_user/<int:user_id>/', views.user_approve, name='approve_user'),
    path('reject_user/<int:user_id>/', views.user_reject, name='reject_user'),

    path('reviews_hazardreports/', views.reviews_hazardreports, name='reviews_hazardreports'),
    path('delete_review/<int:review_id>/', views.delete_review, name='delete_review'),
    path('delete_hazardreport/<int:hazard_id>/', views.delete_hazardreport, name='delete_hazardreport'),
    path('approve_review/<int:review_id>/', views.approve_review, name='approve_review'),
    path('solve_hazard/<int:hazard_id>/', views.solve_hazard, name='solve_hazard'),

    path('sos/', views.admin_sos_list, name='admin_sos_list'),
    path('sos/handled/<int:pk>/', views.mark_sos_handled, name='mark_sos_handled'),


    path('edit_user/<int:user_id>/', views.edit_user, name='edit_user'),
    path('delete_user/<int:user_id>/', views.delete_user, name='delete_user'),


    path("wildlife/manage/", views.wildlife_risk_dashboard, name="wildlife_risk_dashboard"),
    path("wildlife/edit/<int:pk>/", views.edit_wildlife_risk, name="edit_wildlife_risk"),
    path("wildlife/delete/<int:pk>/", views.delete_wildlife_risk, name="delete_wildlife_risk"),
    path('send_notification/', views.send_notification, name='send_notification'),

    path('manage_gallery/', views.manage_gallery, name='manage_gallery'),
    path('admingallery/delete/<int:image_id>/', views.delete_gallery_image, name='delete_gallery_image'),

    path('trail-bookings/', views.manage_trail_bookings, name='manage_trail_bookings'),
    path('trail-bookings/approve/<int:plan_id>/', views.approve_trail_request, name='approve_trail_request'),
    path('trail-bookings/decline/<int:plan_id>/', views.decline_trail_request, name='decline_trail_request'),





#user
    path('login_home/', views.login_home, name='login_home'),
    path('user_home/', views.user_home, name='user_home'),
    path("save-location/", views.save_location_ajax, name="save_location_ajax"),

    path('plan/create/<int:trail_id>/', views.create_plan, name='create_plan'),
    path('plan/checklist/<int:trail_id>/', views.add_checklist, name='add_checklist'),

    path('edit_profile/', views.edit_profile, name='edit_profile'),

    path('view_achievements/', views.view_achievements, name='view_achievements'),

    path('view_sos_logs/', views.view_sos_logs, name='view_sos_logs'),
    path('view_trek_history/', views.view_trek_history, name='view_trek_history'),

    path('view_notifications/', views.view_notifications, name='view_notifications'),
    path('trail_dashboard/', views.trail_dashboard, name='trail_dashboard'),

    path('view_trail/<int:trail_id>/', views.view_trail, name='view_trail'),

    path('save-checklist/<int:plan_id>/', views.save_checklist, name='save_checklist'),


    path('view_booked_trails/', views.view_booked_trails, name='view_booked_trails'),
    path('delete_bookings/<int:plan_id>/', views.delete_bookings, name='delete_bookings'),


    path("wildlife/camera/<int:trail_id>/", views.wildlife_camera, name="wildlife_camera"),


    path("go-hiking/<int:hikeplan_id>/", views.go_hiking, name="go_hiking"),
    path("alerts/<int:trail_id>/", views.hiking_alerts, name="hiking_alerts"),

    path("first_aid", views.first_aid, name="first_aid"),
    path("user_reviews/<int:trail_id>/", views.user_reviews, name="user_reviews"),

    path("request_privateTrail_access/<int:trail_id>/", views.request_privateTrail_access, name="request_privateTrail_access"),





]

from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)



# project running command:    (for treking using ai only)
# daphne -p 8000 smart_hiking.asgi:application
