from HikingApp.models import *
from django.contrib import messages
from django.contrib.auth.models import User


def acheivmanage():

    achievements = Achievement.objects.select_related('user').order_by('-awarded_at')
    users = User.objects.all()
    profiles = UserProfile.objects.select_related('user').all()
    sos_logs = SOSLog.objects.all()
    hazard_reports = HazardReport.objects.all()

    for user in users:

        # --------------------------
        #   TOTAL HIKES COMPLETED
        # --------------------------
        hike_count = HikePlan.objects.filter(user=user).count()

        hike_achievements = [
            (100, "Centurion Hiker 🏅", "Awarded for completing more than 100 hike plans."),
            (50, "Ace Hiker 🏅", "Awarded for completing more than 50 hike plans."),
            (20, "20 Hikes Completed 🏅", "Awarded for completing more than 20 hike plans."),
            (10, "Silver Hiker 🏅", "Awarded for completing more than 10 hike plans."),
        ]

        for threshold, title, desc in hike_achievements:
            if hike_count >= threshold:
                if not Achievement.objects.filter(user=user, title=title).exists():
                    Achievement.objects.create(
                        user=user,
                        title=title,
                        description=desc
                    )
                break  # stop after highest achievement


        # --------------------------
        #  SOS ALERTS ACHIEVEMENTS
        # --------------------------
        sos_count = SOSLog.objects.filter(user=user).count()

        sos_achievements = [
            (10, "Frequent SOS Reporter 🏅", "User triggered more than 10 SOS alerts."),
            (5, "SOS Responder 🏅", "User triggered more than 5 SOS alerts."),
            (1, "First SOS Alert 🏅", "User triggered first SOS alert."),
        ]

        for threshold, title, desc in sos_achievements:
            if sos_count >= threshold:
                if not Achievement.objects.filter(user=user, title=title).exists():
                    Achievement.objects.create(
                        user=user,
                        title=title,
                        description=desc
                    )
                break


        # --------------------------
        #  HAZARD REPORT ACHIEVEMENTS
        # --------------------------
        hazard_count = HazardReport.objects.filter(reporter=user).count()

        hazard_achievements = [
            (20, "Hazard Guardian 🏅", "Reported more than 20 trail hazards."),
            (10, "Safety Scout 🏅", "Reported more than 10 trail hazards."),
            (1, "First Hazard Report 🏅", "Submitted first hazard report."),
        ]

        for threshold, title, desc in hazard_achievements:
            if hazard_count >= threshold:
                if not Achievement.objects.filter(user=user, title=title).exists():
                    Achievement.objects.create(
                        user=user,
                        title=title,
                        description=desc
                    )
                break

    return {
        'achievements': achievements,
        'users': users,
        'profile': profiles,
        'sos': sos_logs,
        'hazard_reporting': hazard_reports
    }
 

