from HikingApp.models import SOSLog  # update model import as needed

def unread_sos_count(request):
    count = SOSLog.objects.filter(handled=False).count()

    return {'unread_sos_count': count}

