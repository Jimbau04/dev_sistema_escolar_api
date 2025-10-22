import datetime
import json
from django.db.models import *
from django.db import transaction
from dev_sistema_escolar_api.serializers import UserSerializer
from dev_sistema_escolar_api.serializers import *
from dev_sistema_escolar_api.models import *
from rest_framework import permissions
from rest_framework import generics
from rest_framework import status
from rest_framework.response import Response
from django.contrib.auth.models import Group

class MaestroAll(generics.ListAPIView):
    """Lista todos los maestros"""
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = MaestroSerializer
    
    def get_queryset(self):
        return Maestros.objects.all().select_related('user')
    
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            "count": queryset.count(),
            "maestros": serializer.data
        }, status=status.HTTP_200_OK)


class MaestroView(generics.CreateAPIView):
    """Crear nuevo maestro"""
    
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        # Validar datos del usuario
        user_data = {
            'first_name': request.data.get('first_name'),
            'last_name': request.data.get('last_name'),
            'email': request.data.get('email')
        }
        user_serializer = UserSerializer(data=user_data)
        
        if not user_serializer.is_valid():
            return Response(user_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        # Extraer datos
        role = request.data.get('rol', 'Maestro')
        first_name = request.data['first_name']
        last_name = request.data['last_name']
        email = request.data['email']
        password = request.data['password']
        id_trabajador = request.data['id_trabajador']
        
        # Validar que no exista el email
        if User.objects.filter(email=email).exists():
            return Response(
                {"error": f"El email {email} ya está registrado"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Validar que no exista el id_trabajador
        if Maestros.objects.filter(id_trabajador=id_trabajador).exists():
            return Response(
                {"error": f"El ID de trabajador {id_trabajador} ya está registrado"}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Crear usuario
        user = User.objects.create(
            username=email,
            email=email,
            first_name=first_name,
            last_name=last_name,
            is_active=True
        )
        user.set_password(password)
        user.save()
        
        # Asignar grupo/rol
        group, created = Group.objects.get_or_create(name=role)
        group.user_set.add(user)
        
        # Procesar fecha de nacimiento
        fecha_nacimiento = request.data.get('fecha_nacimiento')
        if fecha_nacimiento:
            try:
                fecha_nacimiento = datetime.datetime.strptime(fecha_nacimiento, '%Y-%m-%d').date()
            except ValueError:
                fecha_nacimiento = None
        
        # Procesar materias
        materias_json = request.data.get('materias_json', [])
        if isinstance(materias_json, str):
            import json
            try:
                materias_json = json.loads(materias_json)
            except:
                materias_json = []
        
        # Crear maestro
        maestro = Maestros.objects.create(
            user=user,
            id_trabajador=id_trabajador,
            fecha_nacimiento=fecha_nacimiento,
            telefono=request.data.get('telefono', ''),
            rfc=request.data.get('rfc', '').upper(),
            cubiculo=request.data.get('cubiculo', ''),
            area_investigacion=request.data.get('area_investigacion', ''),
            materias_json=materias_json
        )
        
        serializer = MaestroSerializer(maestro)
        return Response({
            "message": "Maestro registrado exitosamente",
            "maestro_id": maestro.id,
            "data": serializer.data
        }, status=status.HTTP_201_CREATED)