from HikingApp.models import *
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth import login, authenticate, logout
from .models import UserProfile
from django.http import HttpResponse
from django.db.models import Count
from django.utils.timezone import now
from django.db.models.functions import TruncMonth
from django.db.models import Func, IntegerField
from django.http import JsonResponse
from django.core.files.base import ContentFile
import base64
import json
import traceback
from django.conf import settings
from openai import OpenAI
from HikingApp.ai_utils import *
import random
from datetime import datetime
import requests
from HikingApp.ai_recommender import generate_ai_suggestions
from django.db.models import Q
from django.contrib import messages
from django.core.cache import cache
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.utils.text import slugify
import requests
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.contrib.auth.decorators import login_required
from django.utils import timezone


def home(request):
    gallery1 = GalleryImage.objects.all()[:4]
    gallery2 = GalleryImage.objects.all()[4:8]
    trails = Trail.objects.filter(is_public=True)[:6]

    context = {'gallery1':gallery1,'gallery2':gallery2,'trails': trails}
    return render(request,'index.html',context)

def about(request):
    return render(request,'about.html')

def blog(request):
    return render(request,'blog.html')

def contact(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        subject = request.POST.get('subject')
        message = request.POST.get('message')

        User_query.objects.create(
            user=name,
            email=email,
            website=subject,
            message=message,
            phone = phone,
            created_at=timezone.now()
        )

        messages.success(request, "Your message has been sent successfully!")
        return redirect('contact')
    return render(request,'contact.html')


def admin_enquiries(request):
    enquiries = User_query.objects.all().order_by('-created_at')
    return render(request,'administrator/enquiries.html',{'enquiries':enquiries})



def gallery(request):
    gallery = GalleryImage.objects.all()
    return render(request,'gallery.html',{'gallery':gallery})

def single_post(request):
    return render(request,'single-post.html')



def auth_page(request):
    if request.method == "POST":
        
        # ------------------ REGISTRATION ------------------
        if "register" in request.POST:
            username = request.POST.get('username')
            email = request.POST.get('email')
            fname = request.POST.get('fname')
            lname = request.POST.get('lname')
            password = request.POST.get('password')
            password2 = request.POST.get('password2')
            place = request.POST.get('place')
            phone = request.POST.get('phone')
            dob = request.POST.get('dob')

            # VALIDATION
            if password != password2:
                messages.error(request, "Passwords do not match.")
                # return redirect("registration")
                return HttpResponse("""
                    <script>
                        alert('Passwords do not match');
                        window.location.href = '/register/';
                    </script>
                """)                

            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already exists.")
                # return redirect("registration")
                return HttpResponse("""
                    <script>
                        alert('Username already exists');
                        window.location.href = '/register/';
                    </script>
                """)                

            if User.objects.filter(email=email).exists():
                messages.error(request, "Email already exists.")
                # return redirect("registration")
                return HttpResponse("""
                    <script>
                        alert('Email already exists');
                        window.location.href = '/register/';
                    </script>
                """)                

            # CREATE USER
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=fname,
                last_name=lname,
            )

            # CREATE PROFILE
            UserProfile.objects.create(
                user=user,
                emergency_contact=phone,
                dob=dob,
                place=place,
                display_name = fname + " " + lname,

            )

            # AUTO LOGIN
            login(request, user)
            messages.success(request, "Registration successful! Welcome.")
            # return redirect("home")
            return HttpResponse("""
                    <script>
                        alert('Registration successful');
                        window.location.href = '/';
                    </script>
                """)  

        # ------------------ LOGIN ------------------
        if "login_btn" in request.POST:
            username = request.POST.get("username")
            password = request.POST.get("password")

            user = authenticate(username=username, password=password)
            print('///',user)
            if user is None:
                messages.error(request, "Invalid username or password.")
                # return redirect("registration")
                return HttpResponse("""
                        <script>
                            alert('Invalid username or password');
                            window.location.href = '/register/';
                        </script>
                    """)  
                

            login(request, user)
            if user.is_superuser:
                return redirect('admin_home')
            elif user.is_active and not user.is_superuser:
                return redirect('login_home')
            else:
                # return redirect("home")
                return HttpResponse("""
                        <script>
                            alert('Account not approved yet.');
                            window.location.href = '/';
                        </script>
                    """)

    return render(request, "registration.html")


def logouts(request):
    logout(request)
    return redirect('/')



#admin


class SQLiteMonth(Func):
    function = "strftime"
    template = "%(function)s('%%m', %(expressions)s)"
    output_field = IntegerField()

class SQLiteYear(Func):
    function = "strftime"
    template = "%(function)s('%%Y', %(expressions)s)"
    output_field = IntegerField()


def admin_home(request):

    # Trending Trails (based on number of HikePlans)
    trending_trails = (
        Trail.objects.annotate(plan_count=Count("hikeplan"))
        .order_by("-plan_count")[:5]
    )

    # Hazards per Trail
    hazard_per_trail = (
        Trail.objects.annotate(hazard_count=Count("hazards"))
        .order_by("-hazard_count")
    )

    # SOS logs per month
    sos_monthly = (
        SOSLog.objects
            .annotate(
                month=SQLiteMonth("sent_at"),
                year=SQLiteYear("sent_at")
            )
            .values("year", "month")
            .annotate(count=Count("id"))
            .order_by("year", "month")
    )

    unread_sos_count = SOSLog.objects.filter(handled=False).count()


    # Wildlife Risk Chart
    risk_distribution = WildlifeRisk.objects.values("level").annotate(
        count=Count("id")
    )

    # Achievements per user (top 5)
    achievement_top_users = (
        Achievement.objects.values("user__username")
        .annotate(count=Count("id"))
        .order_by("-count")[:5]
    )

    # Reviews by rating
    review_distribution = (
        Review.objects.values("rating")
        .annotate(count=Count("id"))
        .order_by("rating")
    )

    context = {
        "trending_trails": trending_trails,
        "hazard_per_trail": hazard_per_trail,
        "sos_monthly": list(sos_monthly),
        "risk_distribution": list(risk_distribution),
        "achievement_top_users": list(achievement_top_users),
        "review_distribution": list(review_distribution),
        'unread_sos_count': unread_sos_count,

    }

    return render(request, "administrator/dashboard.html", context)


def admin_sos_list(request):
    sos_logs = SOSLog.objects.select_related('location').order_by('-sent_at')

    context = {
        'sos_logs': sos_logs
    }
    return render(request, 'administrator/admin_sos_list.html', context)


def mark_sos_handled(request, pk):
    sos = get_object_or_404(SOSLog, pk=pk)
    sos.handled = True   # or sos.handled = True
    sos.save()

    return redirect('admin_sos_list')



def send_notification(request):
    users = User.objects.all()  # Fetch all users for dropdown

    if request.method == "POST":
        message_text = request.POST.get("messages")
        send_to = request.POST.get("send_to")   # 'all' or 'selected'
        selected_users = request.POST.getlist("users")  # list of IDs

        if send_to == "all":
            for user in users:
                Notification.objects.create(
                    user=user,
                    message=message_text,
                    read=False
                )
        else:
            for user_id in selected_users:
                user = User.objects.get(id=user_id)
                Notification.objects.create(
                    user=user,
                    message=message_text,
                    read=False
                )

        messages.success(request, "Notification sent successfully!")
        return redirect("send_notification")

    return render(request, "administrator/notification.html", {"users": users})


def manage_gallery(request):
    gallery = GalleryImage.objects.all().order_by('-uploaded_at')

    if request.method == "POST":
        image = request.FILES.get('image')
        caption = request.POST.get('caption')

        if image:
            GalleryImage.objects.create(
                image=image,
                caption=caption
            )
        return redirect('manage_gallery')

    return render(request, 'administrator/manage_gallery.html', {
        'gallery': gallery
    })



def delete_gallery_image(request, image_id):
    image = get_object_or_404(GalleryImage, id=image_id)
    image.delete()
    return redirect('manage_gallery')



def wildlife_risk_dashboard(request):
    trails = Trail.objects.all()
    risks = WildlifeRisk.objects.select_related("trail").order_by("-updated_at")

    # ------------------------
    # CREATE NEW ENTRY
    # ------------------------
    if request.method == "POST" and "create_wildlife" in request.POST:
        species = request.POST.get("species")
        description = request.POST.get("description")
        level = request.POST.get("level")
        category = request.POST.get("category")
        frequency = request.POST.get("frequency")
        safe_distance = request.POST.get("safe_distance")
        precautions = request.POST.get("precautions")
        first_aid = request.POST.get("first_aid")
        trail_id = request.POST.get("trail")

        image = request.FILES.get("image")

        trail = Trail.objects.get(id=trail_id) if trail_id else None

        WildlifeRisk.objects.create(
            species=species,
            description=description,
            level=level,
            category=category,
            frequency=frequency,
            safe_distance_m=safe_distance,
            precautions=precautions,
            first_aid=first_aid,
            trail=trail,
            image=image
        )

        messages.success(request, "Wildlife risk added successfully!")
        return redirect("wildlife_risk_dashboard")

    return render(request, "administrator/wildlife_data.html", {
        "trails": trails,
        "risks": risks
    })


def edit_wildlife_risk(request, pk):
    risk = get_object_or_404(WildlifeRisk, pk=pk)
    trails = Trail.objects.all()

    if request.method == "POST":
        risk.species = request.POST.get("species")
        risk.description = request.POST.get("description")
        risk.level = request.POST.get("level")
        risk.category = request.POST.get("category")
        risk.frequency = request.POST.get("frequency")
        risk.safe_distance_m = request.POST.get("safe_distance")
        risk.precautions = request.POST.get("precautions")
        risk.first_aid = request.POST.get("first_aid")

        trail_id = request.POST.get("trail")
        risk.trail = Trail.objects.get(id=trail_id) if trail_id else None

        if "image" in request.FILES:
            risk.image = request.FILES["image"]

        risk.save()
        messages.success(request, "Wildlife risk updated successfully!")
        return redirect("wildlife_risk_dashboard")

    return render(request, "administrator/edit_wildlife_risk.html", {
        "risk": risk,
        "trails": trails
    })


def delete_wildlife_risk(request, pk):
    risk = get_object_or_404(WildlifeRisk, pk=pk)
    risk.delete()
    messages.success(request, "Wildlife risk deleted!")
    return redirect("wildlife_risk_dashboard")










def user_management(request):
    user = User.objects.all()
    UserProfiles = UserProfile.objects.filter(user__in=user, user__is_superuser=False)#

    context = {'UserProfiles': UserProfiles, 'user': user}
    return render(request,'administrator/user_approval.html',context)


def user_approve(request, user_id):
    user_profile = get_object_or_404(UserProfile, user=user_id)
    user_profile.user.is_active = True
    user_profile.user.save()
    return redirect('user_management')

def user_reject(request, user_id):
    user_profile = get_object_or_404(UserProfile, user=user_id)
    user_profile.user.is_active = False
    user_profile.user.save()
    return redirect('user_management')

def edit_user(request, user_id):
    user_profile = get_object_or_404(UserProfile, user=user_id)

    if request.method == 'POST':
        display_name = request.POST.get('display_name')
        emergency_contact = request.POST.get('emergency_contact')
        dob = request.POST.get('dob')
        place = request.POST.get('place')

        user_profile.display_name = display_name
        user_profile.emergency_contact = emergency_contact
        user_profile.dob = dob
        user_profile.place = place
        user_profile.save()

        return redirect('user_management')

    context = {'user_profile': user_profile}
    return render(request, 'administrator/edit_user.html', context)


def delete_user(request, user_id):
    user_profile = get_object_or_404(UserProfile, user=user_id)
    user_profile.user.delete()
    return redirect('user_management')





def add_trails(request):

    if request.method == 'POST':
        print("POST REQUEST RECEIVED")

        # Extract inputs
        name = request.POST.get('name')
        description = request.POST.get('description')
        difficulty = request.POST.get('difficulty')  # already lowercase in HTML
        length_km = request.POST.get('length_km')
        elevation_gain_m = request.POST.get('elevation_gain_m')
        is_public = request.POST.get('is_public') == 'on'
        path_raw = request.POST.get('path')
        image = request.FILES.get('image')

        # TEMP print BEFORE parsing
        print("NAME:", name)
        print("DIFFICULTY:", difficulty)
        print("LENGTH:", length_km)
        print("ELEVATION:", elevation_gain_m)
        print("IS PUBLIC:", is_public)
        print("PATH RAW:", path_raw)

        # Validate path
        if not path_raw:
            messages.error(request, "You must click a location on the map.")
            return redirect('trails')

        # JSON parsing
        try:
            path_json = json.loads(path_raw)
        except Exception as e:
            print("JSON ERROR:", e)
            messages.error(request, "Invalid map path data.")
            return redirect('trails')

        # Slug generation
        base_slug = slugify(name)
        slug = base_slug
        counter = 1
        while Trail.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1

        print("FINAL SLUG:", slug)
        print("FINAL PATH JSON:", path_json)

        # Create trail
        try:
            Trail.objects.create(
                name=name,
                slug=slug,
                description=description,
                difficulty=difficulty,
                length_km=length_km,
                elevation_gain_m=elevation_gain_m,
                is_public=is_public,
                path=path_json,
                image = image
            )
            print("TRAIL SAVED SUCCESSFULLY")

        except Exception as e:
            print("ERROR SAVING TRAIL:", e)
            messages.error(request, "Error saving trail.")
            return redirect('trails')

        messages.success(request, "Trail added!")
        return redirect('trails')

    trails = Trail.objects.all()
    return render(request, 'administrator/trails.html', {'trails': trails})


def edit_trail(request, trail_id):
    trail = get_object_or_404(Trail, id=trail_id)

    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        difficulty = request.POST.get('difficulty')  # already lowercase in HTML
        length_km = request.POST.get('length_km')
        elevation_gain_m = request.POST.get('elevation_gain_m')
        is_public = request.POST.get('is_public') == 'on'
        path_raw = request.POST.get('path')
        image = request.FILES.get('image')
        print(image,'////')


        # ----------- Basic validation -----------
        if not name:
            messages.error(request, "Trail name is required.")
            return redirect('edit_trail', trail_id=trail.id)
            

        # ----------- Parse JSON safely -----------
        try:
            path_json = json.loads(path_raw) if path_raw else None
        except json.JSONDecodeError:
            messages.error(request, "Invalid map path data.")
            return redirect('edit_trail', trail_id=trail.id)

        # ----------- Update trail fields -----------
        trail.name = name
        trail.slug = slugify(name)
        trail.description = description
        trail.difficulty = difficulty
        trail.length_km = length_km if length_km else None
        trail.elevation_gain_m = elevation_gain_m if elevation_gain_m else None
        trail.is_public = is_public
        trail.path = path_json
        if image:
            trail.image = image

        trail.save()
        messages.success(request, "Trail updated successfully!")
        return redirect('trails')  

    # ---------------- GET REQUEST -----------------
    context = {'trail': trail}
    return render(request, 'administrator/edit_trail.html', context)




def delete_trail(request, trail_id):
    trail = get_object_or_404(Trail, id=trail_id)
    trail.delete()
    messages.success(request, "Trail deleted successfully!")
    return redirect('trails')
    
    

def manage_trail_bookings(request):
    trail_type = request.GET.get('trail_type', 'public')  # default = public
    hike_plans = HikePlan.objects.select_related('user', 'trail')
    if trail_type == 'public':
        hike_plans = hike_plans.filter(trail__is_public=True)
    else:
        hike_plans = hike_plans.filter(trail__is_public=False, approved=False)

    hike_plans = hike_plans.order_by('-planned_start')
    context = {
        'hike_plans': hike_plans,
        'trail_type': trail_type,
    }
    return render(request, 'administrator/manage_trail_bookings.html', context)
    

def approve_trail_request(request, plan_id):
    plan = get_object_or_404(HikePlan, id=plan_id)
    plan.approved = True
    plan.save()
    messages.success(request, "Trail request approved")
    return redirect('manage_trail_bookings')


def decline_trail_request(request, plan_id):
    plan = get_object_or_404(HikePlan, id=plan_id)
    plan.delete()
    messages.error(request, "Trail request declined")
    return redirect('manage_trail_bookings')








def reviews_hazardreports(request):
    widgets = Review.objects.all()
    hazards = HazardReport.objects.all()
    context = {'widgets': widgets, 'hazards': hazards}
    return render(request,'administrator/reviews_hazardreports.html', context)

def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id)
    review.delete()
    messages.success(request, "Review deleted successfully!")
    return redirect('reviews_hazardreports')

def delete_hazardreport(request, hazard_id):
    hazard = get_object_or_404(HazardReport, id=hazard_id)
    hazard.delete()
    messages.success(request, "Hazard report deleted successfully!")
    return redirect('reviews_hazardreports')


def approve_review(request, review_id):
    review = get_object_or_404(Review, id=review_id)
    review.approved = True
    review.save()
    messages.success(request, "Review approved successfully!")
    return redirect('reviews_hazardreports')

def solve_hazard(request, hazard_id):
    hazard = get_object_or_404(HazardReport, id=hazard_id)
    hazard.is_resolved = True
    hazard.save()
    messages.success(request, "Hazard marked as resolved!")
    # messages.
    return redirect('reviews_hazardreports')




def emergency_logs(request):
    return render(request,'administrator/emergency_logs.html')


# def trails(request):
#     return render(request,'administrator/trails.html')


from HikingApp.achievments_generator import acheivmanage 
def manage_achievements(request):
    data = acheivmanage()
    achievements = Achievement.objects.select_related('user').order_by('-awarded_at')
    context = {'achievements': achievements}


    return render(request,'administrator/manage_achievements.html', data)


def delete_achievement(request, achievement_id):    
    acheivmanage()
    achievement = get_object_or_404(Achievement, id=achievement_id)
    achievement.delete()
    messages.success(request, "Achievement deleted successfully!")
    
    return redirect('manage_achievements')

    











#user


@login_required
def user_home(request):

    user = request.user
    user_profile = UserProfile.objects.get(user=user)

    # ------------------------------
    # TIME-BASED GREETING
    # ------------------------------
    now = datetime.now()
    current_hour = now.hour

    if 5 <= current_hour < 12:
        greeting = "Good Morning"
    elif 12 <= current_hour < 17:
        greeting = "Good Afternoon"
    elif 17 <= current_hour < 21:
        greeting = "Good Evening"
    else:
        greeting = "Good Night"

    # ------------------------------
    # WEATHER API (BY CITY NAME)
    # ------------------------------
    weather = {}
    try:
        if user_profile.place:
            from dotenv import load_dotenv
            import os
            load_dotenv()
            api_key = os.getenv("OPENWeather_API_KEY")  # replace with your key
            city = user_profile.place
            lat = user_profile.latitude
            lon = user_profile.longitude

            url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&units=metric&appid={api_key}"

            response = requests.get(url)
            print(response,'////')

            if response.status_code == 200:
                data = response.json()
                weather = {
                    "temp": data["main"]["temp"],
                    "description": data["weather"][0]["description"].title(),
                    "icon": f"http://openweathermap.org/img/wn/{data['weather'][0]['icon']}@2x.png",
                    "city": city,
                }
    except Exception as e:
        print("Weather API error:", e)

    # ------------------------------
    # HIKE PLANS
    # ------------------------------
    hikeplan_user = HikePlan.objects.filter(user=user)

    # Upcoming plans
    # upcoming_plans = (
    #     hikeplan_user.filter(planned_start__gt=timezone.now())
    #     .order_by("planned_start")
    # )
    upcoming_plans = (
    HikePlan.objects.filter(user=user).filter(Q(planned_end__isnull=True) | Q(planned_end__gte=timezone.now()))
    .order_by("-planned_start")
    )   

    # Completed hikes (only where planned_end is NOT null)
    completed_hikes = (
        hikeplan_user.filter(
            planned_end__isnull=False,
            planned_end__lt=timezone.now(),
        )
        .order_by("-planned_end")
    )

    completed_count = completed_hikes.count()

    # ------------------------------
    # MONTHLY HIKE STATISTICS
    # ------------------------------
  

    latest_data = (
        HikePlan.objects.filter(user=user, planned_end__isnull=False)
        .annotate(month=TruncMonth("planned_end"))
        .values("month")
        .annotate(count=Count("id"))
        .order_by("-month")
        .first()
    )

    # If no data found — provide empty chart
    if latest_data is None:
        labels = []
        counts = []
    else:
        labels = [latest_data["month"].strftime("%b %Y")]
        counts = [latest_data["count"]]
    # <-- This returns the latest month only


    # labels = [latest_data["month"].strftime("%b %Y")]
    # counts = [latest_data["count"]]

    sos = SOSLog.objects.filter(handled=False)
    print(sos,'/////')


    # ------------------------------
    # CONTEXT
    # ------------------------------
    print('/////USER upcoming_plans',upcoming_plans)
    context = {
        "user_profile": user_profile,
        "greeting": greeting,
        "weather": weather,
        "labels": labels,
        "counts": counts,
        "upcoming_plans": upcoming_plans,
        "completed_hikes": completed_hikes,
        "completed_count": completed_count,
        "soslog":sos,
    }

    return render(request, "user/dashboard.html", context)



@login_required
def save_location_ajax(request):
    if request.method == "POST":
        data = json.loads(request.body)
        lat = data.get("latitude")
        lon = data.get("longitude")

        user_profile = UserProfile.objects.get(user=request.user)
        user_profile.latitude = lat
        user_profile.longitude = lon
        user_profile.save()

        return JsonResponse({"status": "success"})


from django.db.models import Avg, Count

def login_home(request):
    trails = (
        Trail.objects
        .filter(is_public=True)
        .annotate(
            avg_rating=Avg('reviews__rating'),
            review_count=Count('reviews')
        )
    )

    context = {
        'trails': trails,
    }
    return render(request, 'user/index.html', context)



def view_trek_history(request):
    hike_plans = HikePlan.objects.filter(user=request.user).order_by('-planned_start')
    context = {'hike_plans': hike_plans}
    return render(request, 'user/view_trek_history.html', context)


@login_required
def create_plan(request, trail_id):
    trail = get_object_or_404(Trail, id=trail_id)

    if request.method == "POST":
        start = request.POST.get("planned_start")
        end = request.POST.get("planned_end")

        if not start:
            messages.error(request, "Start time is required.")
            return redirect(request.path)

        # Convert to datetime
        planned_start = datetime.fromisoformat(start)
        planned_end = datetime.fromisoformat(end) if end else None

        plan = HikePlan.objects.create(
            user=request.user,
            trail=trail,
            planned_start=planned_start,
            planned_end=planned_end,
        )

        messages.success(request, "Hike Plan created successfully!")
        return redirect("add_checklist", trail_id=trail.id)

    return render(request, "user/create_plan.html", {"trail": trail})


@login_required
def add_checklist(request, trail_id):
    trail = get_object_or_404(Trail, id=trail_id)

    # Get latest plan for this trail by the user
    plan = HikePlan.objects.filter(user=request.user, trail=trail).order_by('-created_at').first()

    if not plan:
        messages.error(request, "Please create a hike plan first.")
        return redirect("create_plan", trail_id=trail.id)

    # Add new checklist item
    if request.method == "POST":
        item_name = request.POST.get("item_name")
        if item_name:
            ChecklistItem.objects.create(plan=plan, name=item_name)
            messages.success(request, "Item added to checklist!")
            return redirect(request.path)

        # Update check/uncheck status
        for item in plan.checklist.all():
            checked = request.POST.get(f"check_{item.id}")
            item.checked = True if checked == "on" else False
            item.save()

        messages.success(request, "Checklist updated!")
        return redirect('user_home')

    context = {
        "trail": trail,
        "plan": plan,
        "checklist": plan.checklist.all(),
    }
    return render(request, "user/add_checklist.html", context)



def edit_profile(request):
    user_profile = get_object_or_404(UserProfile, user=request.user)
    user = request.user

    if request.method == 'POST':
        display_name = request.POST.get('display_name')
        emergency_contact = request.POST.get('emergency_contact')
        dob = request.POST.get('dob')
        place = request.POST.get('place')
        bio = request.POST.get('bio')
        username = request.POST.get('username')
        email = request.POST.get('email')

        # Assign normal text fields
        user_profile.display_name = display_name
        user_profile.emergency_contact = emergency_contact
        user_profile.dob = dob
        user_profile.place = place
        user_profile.bio = bio

        # Handle profile photo if uploaded
        if request.FILES.get('profile_photo'):
            user_profile.profile_photo = request.FILES['profile_photo']

        user_profile.save()
        if username:
            user.username = username
        if email:
            user.email = email

        user.save()

        messages.success(request, "Profile updated successfully!")
        return redirect('edit_profile')


    context = {'user_profile': user_profile, 'user': user}
    return render(request, 'user/edit_profile.html', context)

from HikingApp.achievments_generator import *
def view_achievements(request):
    acheivmanage()
    achievements = Achievement.objects.filter(user=request.user).order_by('-awarded_at')
    context = {'achievements': achievements}
    return render(request, 'user/view_achievements.html', context)





def view_sos_logs(request):
    if request.method == 'POST':
        location = request.POST.get('location')
        message = request.POST.get('message')
        SOSLog.objects.create(
            user=request.user,
            location=Trail.objects.get(id=location),    
            message=message,
            sent_at=timezone.now(),
            handled=False
        )
        messages.success(request, "SOS sent successfully!")
        return redirect('view_sos_logs')

    else:
        sos_logs = SOSLog.objects.all().order_by('-sent_at')
        trails = Trail.objects.all()

        context = {
            'sos_logs': sos_logs,
            'trails': trails
        }
        return render(request, 'user/view_sos_logs.html', context)
    


def view_notifications(request):
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')

    # Mark all as read
    notifications.update(read=True)

    context = {'notifications': notifications}
    return render(request, 'user/view_notifications.html', context)




def trail_dashboard(request):
    search_query = request.GET.get('q', '')

    public_trails = Trail.objects.filter(is_public=True)
    private_trails = Trail.objects.filter(is_public=False)

    ai_suggestions = []
    ai_error = None

    if request.user.is_authenticated:
        cache_key = f"ai_suggestions_{request.user.id}"
        ai_suggestions = cache.get(cache_key)

        if not ai_suggestions:
            try:
                ai_suggestions = generate_ai_suggestions(request.user)
                cache.set(cache_key, ai_suggestions, timeout=60)  # cache 1 minute
            except Exception as e:
                ai_error = "AI suggestion service is currently unavailable. Please try again later."
                messages.warning(request, ai_error)

    #  Search filter
    if search_query:
        filters = (
            Q(name__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(difficulty__icontains=search_query)
        )
        public_trails = public_trails.filter(filters)
        private_trails = private_trails.filter(filters)

    return render(request, 'user/trail_dashboard.html', {
        "public_trails": public_trails,
        "private_trails": private_trails,
        "ai_suggestions": ai_suggestions,
        "search_query": search_query,
        "ai_error": ai_error
    })




def view_trail(request, trail_id):
    trail = get_object_or_404(Trail, id=trail_id)
    return render(request, 'user/view_trail.html', {'trail': trail})


def view_booked_trails(request):
    hike_plans = HikePlan.objects.filter(
        user=request.user
    ).filter(
        Q(planned_end__isnull=True) | Q(planned_end__gte=timezone.now())
    ).order_by('-planned_start')
    checkedlists = ChecklistItem.objects.filter(plan__in=hike_plans)
    return render(request, 'user/view_booked_trails.html', {'hike_plans': hike_plans, 'checklists': checkedlists})




@login_required
def save_checklist(request, plan_id):
    plan = get_object_or_404(HikePlan, id=plan_id, user=request.user)

    if request.method == "POST":
        selected_items = request.POST.getlist('checklist_items')

        # Uncheck all items for this plan
        ChecklistItem.objects.filter(plan=plan).update(checked=False)

        # Check only selected items
        ChecklistItem.objects.filter(
            plan=plan,
            id__in=selected_items
        ).update(checked=True)

    return redirect('view_booked_trails')


def delete_bookings(request, plan_id):
    hike_plan = get_object_or_404(HikePlan, id=plan_id, user=request.user)
    hike_plan.delete()
    messages.success(request, "Your booking has been deleted.")
    return redirect('view_booked_trails')





# def go_hiking(request, trail_id):
#     hikeplan = get_object_or_404(HikePlan, id=trail_id)
#     trail_details = hikeplan.trail
#     checklist_items = ChecklistItem.objects.filter(plan=hikeplan).order_by("-checked")

#     user = request.user
#     try:
#         user_profile = UserProfile.objects.get(user=user)
#     except UserProfile.DoesNotExist:
#         # Create a default user profile if it doesn't exist
#         user_profile = UserProfile.objects.create(user=user)
#         user_profile.place = "Unknown"
#         user_profile.latitude = 0
#         user_profile.longitude = 0
#         user_profile.save()

#     # ------------------------------
#     # TIME-BASED GREETING
#     # ------------------------------
#     now = datetime.now()
#     current_hour = now.hour

#     if 5 <= current_hour < 12:
#         greeting = "Good Morning"
#     elif 12 <= current_hour < 17:
#         greeting = "Good Afternoon"
#     elif 17 <= current_hour < 21:
#         greeting = "Good Evening"
#     else:
#         greeting = "Good Night"

#     # ------------------------------
#     # WEATHER API (BY CITY NAME)
#     # ------------------------------
#     weather = {}
#     try:
#         if user_profile.place and user_profile.latitude and user_profile.longitude:
#             api_key = "f32e20a42c53d4059e87fb95d6c9f001"
#             lat = user_profile.latitude
#             lon = user_profile.longitude

#             url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&units=metric&appid={api_key}"

#             response = requests.get(url)
#             print(f"Weather API Response Status: {response.status_code}")

#             if response.status_code == 200:
#                 data = response.json()
#                 weather = {
#                     "temp": data["main"]["temp"],
#                     "description": data["weather"][0]["description"].title(),
#                     "icon": f"http://openweathermap.org/img/wn/{data['weather'][0]['icon']}@2x.png",
#                     "city": user_profile.place,
#                 }
#                 print(f"Weather data retrieved: {weather}")
#             else:
#                 print(f"Weather API Error: {response.status_code}")
#                 # Provide default weather data
#                 weather = {
#                     "temp": 25.0,
#                     "description": "Sunny",
#                     "icon": "http://openweathermap.org/img/wn/01d@2x.png",
#                     "city": user_profile.place,
#                 }
#     except Exception as e:
#         print("Weather API error:", e)
#         # Provide default weather data on error
#         weather = {
#             "temp": 25.0,
#             "description": "Sunny",
#             "icon": "http://openweathermap.org/img/wn/01d@2x.png",
#             "city": user_profile.place if hasattr(user_profile, 'place') else "Unknown",
#         }

#     # Print debug info to console
#     print(f"DEBUG: Greeting = {greeting}")
#     print(f"DEBUG: Weather = {weather}")
#     print(f"DEBUG: User Profile Place = {user_profile.place}")

#     context = {
#         "hike_plan": hikeplan,
#         "trail_details": trail_details,
#         "checklist": checklist_items,
#         "greetings": greeting,
#         "weather": weather,
#         "user": request.user,
#     }
    
#     return render(request, "user/go_hiking.html", context)


from datetime import datetime
import requests
from django.shortcuts import render, get_object_or_404
from .models import HikePlan, ChecklistItem, UserProfile
from django.conf import settings


def go_hiking(request, hikeplan_id):
    hikeplan = get_object_or_404(HikePlan, id=hikeplan_id)
    trail_details = hikeplan.trail
    checklist_items = ChecklistItem.objects.filter(plan=hikeplan).order_by("-checked")

    # Get or create profile
    user = request.user
    user_profile, created = UserProfile.objects.get_or_create(user=user)

    if created:
        user_profile.place = "Unknown"
        user_profile.latitude = None
        user_profile.longitude = None
        user_profile.save()

    # Greeting
    hour = datetime.now().hour
    if 5 <= hour < 12:
        greeting = "Good Morning"
    elif 12 <= hour < 17:
        greeting = "Good Afternoon"
    elif 17 <= hour < 21:
        greeting = "Good Evening"
    else:
        greeting = "Good Night"

    # Weather API
    weather = {}
    try:
        if (
            user_profile.place
            and user_profile.latitude is not None
            and user_profile.longitude is not None
        ):
            api_key = settings.OPENWEATHER_API_KEY
            lat = user_profile.latitude
            lon = user_profile.longitude

            url = (
                f"https://api.openweathermap.org/data/2.5/weather?"
                f"lat={lat}&lon={lon}&units=metric&appid={api_key}"
            )

            response = requests.get(url)

            if response.status_code == 200:
                data = response.json()
                weather = {
                    "temp": data["main"]["temp"],
                    "description": data["weather"][0]["description"].title(),
                    "icon": f"http://openweathermap.org/img/wn/{data['weather'][0]['icon']}@2x.png",
                    "city": user_profile.place,
                }
            else:
                weather = default_weather(user_profile.place)

        else:
            weather = default_weather(user_profile.place)

    except Exception as e:
        print("Weather API error:", e)
        weather = default_weather(user_profile.place)

    context = {
        "hike_plan": hikeplan,
        "trail_details": trail_details,
        "checklist": checklist_items,
        "greetings": greeting,
        "weather": weather,
        "user": request.user,
    }

    return render(request, "user/go_hiking.html", context)


def default_weather(city):
    return {
        "temp": 25.0,
        "description": "Sunny",
        "icon": "http://openweathermap.org/img/wn/01d@2x.png",
        "city": city or "Unknown",
    }



def hiking_alerts(request, trail_id):
    alerts = []

    b = battery_risk(25, 3)
    if b: alerts.append(b)

    e = emergency_check(0.1, 25)
    if e: alerts.append(e)

    return JsonResponse({"alerts": alerts})









@login_required
def request_privateTrail_access(request, trail_id):
    trail = get_object_or_404(Trail, id=trail_id, is_public=False)

    # SHOW FORM
    if request.method == "GET":
        return render(request, "user/request_access.html", {
            "trail": trail
        })

    # HANDLE FORM SUBMISSION
    if request.method == "POST":
        reason = request.POST.get('reason')
        planned_start = request.POST.get('planned_start')
        planned_end = request.POST.get('planned_end')

        # Prevent duplicate requests
        existing_request = HikePlan.objects.filter(
            user=request.user,
            trail=trail,
            approved=False
        ).first()

        if existing_request:
            messages.info(
                request,
                "You have already requested access to this trail. Please wait for approval."
            )
            return redirect('trail_dashboard')

        # Create access request
        HikePlan.objects.create(
            user=request.user,
            trail=trail,
            planned_start=planned_start or timezone.now(),
            planned_end=planned_end or timezone.now(),
            reason=reason,
            approved=False,
        )

        messages.success(
            request,
            "Access request submitted! You will be notified upon approval."
        )
        return redirect("add_checklist", trail_id=trail.id)





#####################################################################################################################





client = OpenAI(api_key=settings.OPENAI_API_KEY)


# ------------ AI DETECTION -------------
def ai_detect(image_file):
    try:
        image_file.seek(0)
        image_bytes = image_file.read()
        image_b64 = base64.b64encode(image_bytes).decode("utf-8")

        response = client.chat.completions.create(
            model="gpt-4o-mini",      # Vision supported model
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text":
                            (
                                "Identify the wildlife in this image. "
                                "Return ONLY valid JSON (no markdown, no explanation): "
                                "{"
                                "species: 'Name', "
                                "category: 'animal/reptile/insect/plant/other', "
                                "danger_level: 1-5, "
                                "precautions: 'short safety advice', "
                                "first_aid: 'short first aid instructions'"
                                "}"
                            )
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{image_b64}"
                            }
                        }
                    ]
                }
            ],
            temperature=0
        )

        raw = response.choices[0].message.content.strip()

        # safety: remove markdown wrapping if any
        if raw.startswith("```"):
            raw = raw.strip("```json").strip("```")

        return json.loads(raw)

    except Exception as e:
        print("OPENAI ERROR:", e)
        traceback.print_exc()
        return None



# ------------ MAIN VIEW -------------
@login_required
def wildlife_camera(request, trail_id):

    trail = get_object_or_404(Trail, id=trail_id)

    # -------- GET → show camera page --------
    if request.method == "GET":
        return render(request, "user/wildlife_camera.html", {"trail_id": trail_id})


    # -------- POST → detect + save --------
    image_file = None

    # Camera Image (Base64)
    if request.POST.get("captured_image"):
        try:
            format, imgstr = request.POST["captured_image"].split(";base64,")
            image_file = ContentFile(base64.b64decode(imgstr), name="camera.png")
        except:
            return JsonResponse({"error": "Camera image invalid"}, status=400)

    # Uploaded Image
    elif "image" in request.FILES:
        image_file = request.FILES["image"]

    if not image_file:
        return JsonResponse({"error": "No image provided"}, status=400)


    # -------- AI DETECTION --------
    ai = ai_detect(image_file)

    if not ai:
        return JsonResponse({"error": "AI detection failed"}, status=500)


    species = ai.get("species", "Unknown")
    category = ai.get("category", "other")
    level = ai.get("danger_level", 2)
    precautions = ai.get("precautions", "")
    first_aid = ai.get("first_aid", "")


    # -------- CHECK IF ALREADY EXISTS --------
    existing = WildlifeRisk.objects.filter(
        species__iexact=species,
        trail=trail
    ).first()

    if existing:
        #  Found in DB → do NOT save again, just return result
        return JsonResponse({
            "detected": existing.species,
            "category": existing.category,
            "risk": existing.level,
            "frequency": existing.frequency,
            "precautions": existing.precautions,
            "first_aid": existing.first_aid,
            "image_url": existing.image.url if existing.image else None,
            "found": True,
            "already_saved": True
        })


    # -------- OTHERWISE → SAVE NEW WildlifeRisk --------
    wildlife = WildlifeRisk.objects.create(
        species=species,
        description="Identified using AI",
        category=category,
        level=level,
        frequency="rare",
        ai_detected=True,
        report_count=1,
        precautions=precautions,
        first_aid=first_aid,
        trail=trail
    )


    # -------- SAVE Wildlife Scan History (optional) --------
    WildlifeScan.objects.create(
        user=request.user,
        wildlife=wildlife,
        image=image_file
    )


    # -------- RESPONSE --------
    return JsonResponse({
        "detected": wildlife.species,
        "category": wildlife.category,
        "risk": wildlife.level,
        "frequency": wildlife.frequency,
        "precautions": wildlife.precautions,
        "first_aid": wildlife.first_aid,
        "image_url": wildlife.image.url if wildlife.image else None,
        "found": True,
        "already_saved": False
    })




def first_aid(request):
    return render(request, 'user/first_aid.html')




def user_reviews(request, trail_id):
    trail = get_object_or_404(Trail, id=trail_id)

    if request.method == 'POST':
        rating = request.POST.get('rating')
        title = request.POST.get('title')
        body = request.POST.get('body')

        Review.objects.create(
            user=request.user,
            trail=trail,
            rating=rating,
            title=title,
            body=body,
            created_at=timezone.now()
        )

        messages.success(request, "Your review has been submitted and is pending approval.")
        return redirect('user_reviews', trail_id=trail.id)

    # Show reviews of THIS TRAIL only
    reviews = Review.objects.filter(trail=trail).order_by('-created_at')

    context = {
        "trail": trail,
        "reviews": reviews,
    }
    return render(request, "user/user_reviews.html", context)

