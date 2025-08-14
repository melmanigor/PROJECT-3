from django.utils import timezone
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib.auth.hashers import check_password
from django.utils.decorators import method_decorator
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.db import connection

from rest_framework.views import APIView
from rest_framework import permissions

from .serializers import (
    LoginSerializer,
    LoginResponseSerializer,
    UsersTotalSerializer,
    LikesTotalSerializer,
    VacationsStatsSerializer,
    LikeDistributionItemSerializer
)

T_USERS="user_user"
T_ROLES="user_role"
T_VACS="vacation_vacation"
T_LIKES="vacation_like"
T_COUNTRIES="vacation_country"


def fetchone_val(q:str,params=None, default=0):
    with connection.cursor() as cur:
        cur.execute(q,params or [])
        row=cur.fetchone()
        return row[0] if row else default
        
def fetchall_dicts(q:str,params=None):
    with connection.cursor() as cur:
        cur.execute(q,params or [])
        cols=[col[0] for col in cur.description]
        return [dict(zip(cols,r)) for r in cur.fetchall()]

def user_is_admin(user_id:int)->bool:
    if bool(fetchone_val(f"SELECT is_staff FROM {T_USERS} WHERE id=%s",[user_id],0)):
        return True
    role=fetchone_val(f"""
                      SELECT LOWER(r.role_name) 
                      FROM {T_USERS} u JOIN {T_ROLES} r ON r.id=u.role_id
                      WHERE u.id=%s
                      LIMIT 1
                      """,[user_id],None)
    return role=="admin"

class IsAdminUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.session.get("is_admin") is True

class CsrfView(APIView):
    permission_classes=[permissions.AllowAny]
    
    @method_decorator(ensure_csrf_cookie)
    def get(self, request):
        return Response({"detail": "CSRF cookie set"})
 
class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    def post(self, request):
        in_ser=LoginSerializer(data=request.data)
        in_ser.is_valid(raise_exception=True)
        email=in_ser.validated_data["email"].strip()
        password=in_ser.validated_data["password"]
        
        rows=fetchall_dicts(
             f"SELECT id, email, password, first_name, last_name FROM {T_USERS} WHERE email=%s LIMIT 1",
            [email],
        )
        if not rows or not check_password(password, rows[0]["password"]):
            return Response({"detail": "Invalid credentials"}, status=400)
        
        user_id=rows[0]["id"]
        if not user_is_admin(user_id):
            return Response({"detail": "Admin Only"}, status=403)
        
        request.session["user_id"]=user_id
        request.session["email"]=rows[0]["email"]
        request.session["is_admin"]=True
        
        out=LoginResponseSerializer({
            "detail": "Logged in",
            "email": rows[0]["email"],
            "isAdmin":True
        })
        return Response(out.data, status=200)


class LogoutView(APIView):
    permission_classes = [IsAdminUser]
    def post(self, request):
        request.session.flush()
        return Response({"detail": "Logged out"},status=200)
    
class VacationsStatsView(APIView):
    permission_classes=[IsAdminUser]
    def get(self,request):
        today=timezone.localdate()
        
        data={
            "pastVacations": int(
                fetchone_val(
                    f"SELECT COUNT(*) FROM {T_VACS} WHERE end_date < %s",[today],0)
                ),
            "ongoingVacations": int(
                fetchone_val(
                    f"SELECT COUNT(*) FROM {T_VACS} WHERE start_date <= %s AND end_date >= %s",
                    [today,today],0)
                ),
            "futureVacations": int(
                fetchone_val(
                    f"SELECT COUNT(*) FROM {T_VACS} WHERE start_date > %s",[today],0)
            )
        }
        return Response(VacationsStatsSerializer(data).data)
class UsersTotalView(APIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        total = int(fetchone_val(f"SELECT COUNT(*) FROM {T_USERS}"))
        return Response(UsersTotalSerializer({"totalUsers": total}).data)
class LikesTotalView(APIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        total = int(fetchone_val(f"SELECT COUNT(*) FROM {T_LIKES}"))
        return Response(LikesTotalSerializer({"totalLikes": total}).data)

    
class LikesDistributionView(APIView):
    permission_classes = [IsAdminUser]
    def get(self, request):
        q = f"""
            SELECT c.name AS destination, COUNT(l.id) AS likes
            FROM {T_LIKES} l
            JOIN {T_VACS} v ON v.id = l.vacation_id
            JOIN {T_COUNTRIES} c ON c.id = v.country_id
            GROUP BY c.name
            ORDER BY likes DESC, destination ASC
        """
        rows = fetchall_dicts(q)
        return Response(LikeDistributionItemSerializer(rows, many=True).data)