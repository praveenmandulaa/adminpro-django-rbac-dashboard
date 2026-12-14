from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import serializers
from rest_framework.generics import ListAPIView
from django.utils import timezone
from django.shortcuts import get_object_or_404
from .models import Notification
from .views import owned

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model=Notification
        fields=('id','title','message','kind','priority','read_at','created_at')
        read_only_fields=fields

class Listing(ListAPIView):
    permission_classes=[IsAuthenticated]
    serializer_class=NotificationSerializer
    filter_backends=[]
    def get_queryset(self): return owned(self.request.user)

class State(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request,pk):
        item=get_object_or_404(owned(request.user),pk=pk)
        state=request.data.get('state','read')
        if state not in ('read','unread'): return Response({'detail':'Invalid state'},status=400)
        item.read_at=timezone.now() if state=='read' else None
        item.save(update_fields=['read_at'])
        return Response(NotificationSerializer(item).data)

class AllRead(APIView):
    permission_classes=[IsAuthenticated]
    def post(self,request):
        return Response({'updated':owned(request.user).filter(read_at__isnull=True).update(read_at=timezone.now())})
