from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import *


admin.site.register(Trail)
admin.site.register(Review)
admin.site.register(HazardReport)
admin.site.register(HikePlan)
admin.site.register(ChecklistItem)
admin.site.register(SOSLog)
admin.site.register(WildlifeRisk)
admin.site.register(Achievement)
admin.site.register(UserProfile)