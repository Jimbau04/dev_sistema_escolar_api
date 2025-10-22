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

class AlumnoAll(generics.ListAPIView):
    """Lista todos los alumnos"""
    permission_classes = (permissions.AllowAny,)
    
    def get(self, request, *args, **kwargs):
        try:
            alumnos = Alumnos.objects.all().select_related('user')
            
            # Serializar manualmente
            alumnos_data = []
            for alumno in alumnos:
                alumnos_data.append({
                    'id': alumno.id,
                    'matricula': alumno.matricula,
                    'nombre_completo': f"{alumno.user.first_name} {alumno.user.last_name}",
                    'email': alumno.user.email,
                    'edad': alumno.edad,
                    'ocupacion': alumno.ocupacion,
                    'telefono': alumno.telefono,
                    'curp': alumno.curp,
                    'rfc': alumno.rfc
                })
            
            return Response({
                "count": len(alumnos_data),
                "alumnos": alumnos_data
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            return Response(
                {"error": f"Error al obtener alumnos: {str(e)}"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AlumnoView(generics.CreateAPIView):
    """Crear nuevo alumno"""
    permission_classes = (permissions.AllowAny,)
    
    @transaction.atomic
    def post(self, request, *args, **kwargs):
        try:
            print("=" * 50)
            print("DATOS RECIBIDOS EN EL BACKEND - ALUMNO:")
            print(json.dumps(request.data, indent=2, default=str))
            print("=" * 50)
            
            # Validar campos requeridos
            required_fields = ['first_name', 'last_name', 'email', 'password', 'matricula']
            for field in required_fields:
                if field not in request.data or not request.data[field]:
                    return Response(
                        {"error": f"El campo '{field}' es requerido"}, 
                        status=status.HTTP_400_BAD_REQUEST
                    )
            
            # Extraer datos
            role = request.data.get('rol', 'Alumno')
            first_name = request.data['first_name']
            last_name = request.data['last_name']
            email = request.data['email']
            password = request.data['password']
            matricula = request.data['matricula']
            
            # Validar que no exista el email
            if User.objects.filter(email=email).exists():
                return Response(
                    {"error": f"El email {email} ya está registrado"}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Validar que no exista la matrícula
            if Alumnos.objects.filter(matricula=matricula).exists():
                return Response(
                    {"error": f"La matrícula {matricula} ya está registrada"}, 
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
            
            print(f"Usuario creado: {user.id} - {user.email}")
            
            # Asignar grupo/rol
            group, created = Group.objects.get_or_create(name=role)
            group.user_set.add(user)
            print(f"Grupo asignado: {group.name}")
            
            # Procesar fecha de nacimiento
            fecha_nacimiento = request.data.get('fecha_nacimiento', None)
            if fecha_nacimiento:
                try:
                   
                        #fecha_nacimiento = fecha_nacimiento.split('T')[0]
                    fecha_nacimiento = datetime.datetime.strptime(fecha_nacimiento, '%Y-%m-%d').date()
                    
                except (ValueError, AttributeError) as e:
                    print(f"Error al procesar fecha: {e}")
                    fecha_nacimiento = None
            
            # Procesar edad
            edad = request.data.get('edad', None)
            if edad:
                try:
                    edad = int(edad)
                except (ValueError, TypeError):
                    edad = None
            
            # Crear alumno
            alumno = Alumnos.objects.create(
                user=user,
                matricula=str(matricula),
                fecha_nacimiento=fecha_nacimiento,
                curp=request.data.get('curp', '').upper(),
                rfc=request.data.get('rfc', '').upper(),
                edad=edad,
                telefono=request.data.get('telefono', ''),
                ocupacion=request.data.get('ocupacion', '')
            )
            
            print(f"Alumno creado: {alumno.id}")
            
            # Preparar respuesta
            response_data = {
                "message": "Alumno registrado exitosamente",
                "alumno_id": alumno.id,
                "data": {
                    "id": alumno.id,
                    "user": {
                        "id": user.id,
                        "first_name": user.first_name,
                        "last_name": user.last_name,
                        "email": user.email
                    },
                    "matricula": alumno.matricula,
                    "fecha_nacimiento": str(alumno.fecha_nacimiento) if alumno.fecha_nacimiento else None,
                    "curp": alumno.curp,
                    "rfc": alumno.rfc,
                    "edad": alumno.edad,
                    "telefono": alumno.telefono,
                    "ocupacion": alumno.ocupacion
                }
            }
            
            return Response(response_data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            print(f"ERROR EN REGISTRO DE ALUMNO: {str(e)}")
            import traceback
            traceback.print_exc()
            
            return Response(
                {"error": f"Error al registrar alumno: {str(e)}"}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )