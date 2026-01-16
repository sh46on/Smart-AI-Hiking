from django.conf import settings
from django.db import models
from django.utils import timezone



class UserProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    display_name = models.CharField(max_length=120, blank=True)
    bio = models.TextField(blank=True)      # add with login
    emergency_contact = models.CharField(max_length=20, blank=True)
    preferred_distance_unit = models.CharField(max_length=10, default='km')
    created_at = models.DateTimeField(auto_now_add=True)
    dob = models.DateField(null=True, blank=True)
    place = models.TextField(blank=True, null=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    profile_photo = models.ImageField(upload_to="profile_photos/", blank=True, null=True)


    def __str__(self):
        return self.display_name or self.user.username


class Trail(models.Model):
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    difficulty = models.CharField(
        max_length=30,
        choices=(
            ('easy', 'Easy'),
            ('moderate', 'Moderate'), 
            ('hard', 'Hard'),
        )
    )
    length_km = models.FloatField(null=True, blank=True)
    elevation_gain_m = models.IntegerField(null=True, blank=True)
    image = models.ImageField(upload_to="trails/", blank=True, null=True)
    path = models.JSONField(null=True, blank=True)

    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    @property
    def latitude(self):
        if self.path and 'path' in self.path and 'latitude' in self.path['path']:
            return self.path['path']['latitude']
        return None

    @property
    def longitude(self):
        if self.path and 'path' in self.path and 'longitude' in self.path['path']:
            return self.path['path']['longitude']
        return None
    @property
    def path_name(self):
        if self.path and 'path' in self.path and 'name' in self.path['path']:
            return self.path['path']['name']
        return self.name





class HazardReport(models.Model):
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    trail = models.ForeignKey(Trail, on_delete=models.CASCADE, related_name='hazards')
    description = models.TextField()
    severity = models.IntegerField(default=1)  # 1–5
    is_resolved = models.BooleanField(default=False)

    # latitude = models.FloatField()
    # longitude = models.FloatField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Hazard on {self.trail.name} by {self.reporter}"


class Review(models.Model):
    trail = models.ForeignKey(Trail, on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    rating = models.PositiveSmallIntegerField(default=5)
    title = models.CharField(max_length=200, blank=True)
    body = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        return f"{self.rating} - {self.trail.name}"


class HikePlan(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='plans')
    trail = models.ForeignKey(Trail, on_delete=models.CASCADE)
    planned_start = models.DateTimeField()
    planned_end = models.DateTimeField(null=True, blank=True)
    attendees = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='attending_plans', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    approved = models.BooleanField(default=True)
    reason = models.TextField(blank=True, null=True)


    def is_upcoming(self):
        return self.planned_start > timezone.now()
    




class ChecklistItem(models.Model):
    plan = models.ForeignKey(HikePlan, on_delete=models.CASCADE, related_name='checklist')
    name = models.CharField(max_length=200)
    checked = models.BooleanField(default=False)


class SOSLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    message = models.TextField(blank=True)

    location = models.ForeignKey(Trail, on_delete=models.SET_NULL, null=True, blank=True)

    sent_at = models.DateTimeField(auto_now_add=True)
    handled = models.BooleanField(default=False)

    def __str__(self):
        return f"SOS from {self.user} at {self.sent_at}"


class WildlifeRisk(models.Model):
    species = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    level = models.IntegerField(default=1)  # 1–5
    updated_at = models.DateTimeField(auto_now=True)
    category = models.CharField( max_length=50,choices=[ 
        ("animal", "Animal"),
        ("insect", "Insect"),
        ("reptile", "Reptile"),
        ("plant", "Dangerous Plant"),
        ("other", "Other"), ], default="animal")
    trail = models.ForeignKey(Trail, on_delete=models.CASCADE, blank=True, null=True, related_name="wildlife_risks")
    frequency = models.CharField( max_length=50, choices=[
        ("rare", "Rare"),
        ("uncommon", "Uncommon"),
        ("common", "Common"),
        ("frequent", "Frequent"), ], default="rare" )   
    image = models.ImageField(upload_to="wildlife/", blank=True, null=True)
    safe_distance_m = models.IntegerField(null=True, blank=True)
    precautions = models.TextField(blank=True, null=True,)
    first_aid = models.TextField(blank=True, null=True,)
    report_count = models.PositiveIntegerField(default=0, blank=True, null=True,)
    ai_detected = models.BooleanField(default=False)



    def __str__(self):
        return f"{self.species} (risk {self.level})"


class WildlifeScan(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    wildlife = models.ForeignKey(WildlifeRisk, on_delete=models.CASCADE)
    image = models.ImageField(upload_to="wildlife_scans/")
    scanned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "wildlife")  #no duplicates

    def __str__(self):
        return f"{self.user} scanned {self.wildlife.species}"




class Achievement(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    awarded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user} - {self.title}"



class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    read = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification for {self.user}"



class User_query(models.Model):
    user = models.CharField(max_length=150, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Query by {self.user} at {self.created_at}"
    

class GalleryImage(models.Model):
    image = models.ImageField(upload_to="trail_gallery/")
    caption = models.CharField(max_length=200, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Image for {self.trail.name}"