from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .views.bootstrap import VersionView
from dev_sistema_escolar_api.views import administradores
from dev_sistema_escolar_api.views import alumnos
from dev_sistema_escolar_api.views import maestros
from dev_sistema_escolar_api.views import bootstrap
from dev_sistema_escolar_api.views import auth


urlpatterns = [
   # ==================== ADMINISTRADORES ====================
    path('admin/', administradores.AdminView.as_view(), name='admin-create'),
    path('lista-admins/', administradores.AdminAll.as_view(), name='admin-list'),
    
    # ==================== MAESTROS ====================
    path('maestros/', maestros.MaestroView.as_view(), name='maestro-create'),
    path('lista-maestros/', maestros.MaestroAll.as_view(), name='maestro-list'),
    #('maestros/<int:pk>/', users.MaestroDetailView.as_view(), name='maestro-detail'),

    # ==================== ALUMNOS ====================
    path('alumnos/', alumnos.AlumnoView.as_view(), name='alumno-create'),
    path('lista-alumnos/', alumnos.AlumnoAll.as_view(), name='alumno-list'),
    #path('alumnos/<int:pk>/', users.AlumnoDetailView.as_view(), name='alumno-detail')
    
    # ==================== OTROS ====================
    path("api-auth/", include("rest_framework.urls")),
    path("api/version/", VersionView.as_view(), name="api-version"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
