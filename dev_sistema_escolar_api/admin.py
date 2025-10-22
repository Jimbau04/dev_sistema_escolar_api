from django.contrib import admin
from django.utils.html import format_html
from dev_sistema_escolar_api.models import *


@admin.register(Administradores)
class AdministradoresAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "clave_admin", "email_user", "creation", "update")
    search_fields = ("user__username", "user__email", "user__first_name", "user__last_name", "clave_admin")
    list_filter = ("creation", "update")
    
    def email_user(self, obj):
        return obj.user.email
    email_user.short_description = 'Email'


@admin.register(Alumnos)
class AlumnosAdmin(admin.ModelAdmin):
    list_display = ("id", "matricula", "nombre_completo", "email_user", "edad", "ocupacion", "creation")
    search_fields = ("user__username", "user__email", "user__first_name", "user__last_name", "matricula", "curp", "rfc")
    list_filter = ("edad", "ocupacion", "creation", "update")
    readonly_fields = ("creation", "update")
    
    fieldsets = (
        ('Información del Usuario', {
            'fields': ('user',)
        }),
        ('Datos del Alumno', {
            'fields': ('matricula', 'fecha_nacimiento', 'edad', 'curp', 'rfc')
        }),
        ('Contacto', {
            'fields': ('telefono', 'ocupacion')
        }),
        ('Fechas', {
            'fields': ('creation', 'update'),
            'classes': ('collapse',)
        }),
    )
    
    def nombre_completo(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"
    nombre_completo.short_description = 'Nombre Completo'
    
    def email_user(self, obj):
        return obj.user.email
    email_user.short_description = 'Email'


@admin.register(Maestros)
class MaestrosAdmin(admin.ModelAdmin):
    list_display = ("id", "id_trabajador", "nombre_completo", "email_user", "area_investigacion", "cubiculo", "creation")
    search_fields = ("user__username", "user__email", "user__first_name", "user__last_name", "id_trabajador", "rfc")
    list_filter = ("area_investigacion", "creation", "update")
    readonly_fields = ("creation", "update")
    
    fieldsets = (
        ('Información del Usuario', {
            'fields': ('user',)
        }),
        ('Datos del Maestro', {
            'fields': ('id_trabajador', 'fecha_nacimiento', 'telefono', 'rfc')
        }),
        ('Información Académica', {
            'fields': ('cubiculo', 'area_investigacion', 'materias_json')
        }),
        ('Fechas', {
            'fields': ('creation', 'update'),
            'classes': ('collapse',)
        }),
    )
    
    def nombre_completo(self, obj):
        return f"{obj.user.first_name} {obj.user.last_name}"
    nombre_completo.short_description = 'Nombre Completo'
    
    def email_user(self, obj):
        return obj.user.email
    email_user.short_description = 'Email'