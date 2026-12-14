from django import template
from apps.business.views import MODULES,allowed
from apps.business.models import Project
register=template.Library()
@register.inclusion_tag('business/overview.html',takes_context=True)
def business_overview(context):
    user=context['request'].user
    cards=[{'label':key.title(),'value':model.objects.count()} for key,(model,_,_) in MODULES.items() if allowed(user,model,'view')]
    chart=[{'label':label,'count':Project.objects.filter(status=status).count()} for status,label in [('planned','Planned'),('active','Active'),('completed','Completed')]] if allowed(user,Project,'view') else []
    return {'cards':cards,'chart':chart,'chart_max':max(1,sum(x['count'] for x in chart))}
