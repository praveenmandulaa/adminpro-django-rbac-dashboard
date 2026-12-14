from pathlib import Path
root=Path(__file__).resolve().parent

def append(path, marker, code):
    p=root/path
    s=p.read_text(encoding='utf-8-sig')
    if marker not in s: p.write_text(s.rstrip()+'\n\n'+code+'\n',encoding='utf-8')

append('apps/accounts/models.py','from .profile_models import','from .profile_models import ProfilePreference, LoginEvent\nfrom . import profile_signals')
append('apps/accounts/urls.py','name="profile"','from . import profile_views\nurlpatterns += [\n    path("profile/", profile_views.profile, name="profile"),\n    path("profile/picture/remove/", profile_views.remove_picture, name="profile_remove_picture"),\n]')
p=root/'templates/partials/topbar.html'
s=p.read_text(encoding='utf-8-sig')
if "accounts:profile" not in s:
    import re
    match=re.search(r'<a\b[^>]*>\s*(?:<[^>]+>\s*)*My Profile\s*</a>',s,re.I)
    if match:
        a=match.group(); a=re.sub(r'href\s*=\s*([\"\']).*?\1', 'href="{% url \'accounts:profile\' %}"',a,count=1); s=s[:match.start()]+a+s[match.end():]
    else:
        match=re.search(r'<(?:div|nav|ul)\b[^>]*\bid=[\"\']profileMenu[\"\'][^>]*>',s)
        if match:
            link='<a href="{% url \'accounts:profile\' %}">My Profile &amp; Security</a>'
            if match.group().startswith('<ul'): link='<li>'+link+'</li>'
            s=s[:match.end()]+link+s[match.end():]
        else: print('Topbar not recognized; add profile link manually.')
    p.write_text(s,encoding='utf-8')
print('Integration applied. Run makemigrations and migrate.')
