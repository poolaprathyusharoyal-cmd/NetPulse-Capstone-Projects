from django.contrib import admin
from .models import Device


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
	list_display = (
		'device_id',
		'device_name',
		'device_type',
		'ip_address',
		'status',
		'location',
		'created_at',
	)
	search_fields = ('device_id', 'device_name', 'ip_address')
	list_filter = ('device_type', 'status', 'location')
	ordering = ('device_id',)
