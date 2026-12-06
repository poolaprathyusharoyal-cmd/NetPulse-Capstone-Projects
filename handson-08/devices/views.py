from django.db.models import Q
from django.shortcuts import render
from .models import Device


def dashboard(request):
	context = {
		'total_devices': Device.objects.count(),
		'online_devices': Device.objects.filter(status=Device.Status.ONLINE).count(),
		'offline_devices': Device.objects.filter(status=Device.Status.OFFLINE).count(),
		'location_count': Device.objects.values('location').distinct().count(),
		'recent_devices': Device.objects.order_by('device_id')[:5],
	}
	return render(request, 'devices/dashboard.html', context)


def device_list(request):
	devices = Device.objects.all()
	search_query = request.GET.get('q', '').strip()
	device_type = request.GET.get('type', '')
	status = request.GET.get('status', '')
	location = request.GET.get('location', '')

	if search_query:
		devices = devices.filter(
			Q(device_name__icontains=search_query)
			| Q(device_id__icontains=search_query)
			| Q(ip_address__icontains=search_query)
			| Q(location__icontains=search_query)
		)

	valid_types = Device.DeviceType.values
	valid_statuses = Device.Status.values
	locations = Device.objects.order_by('location').values_list('location', flat=True).distinct()

	if device_type in valid_types:
		devices = devices.filter(device_type=device_type)
	else:
		device_type = ''

	if status in valid_statuses:
		devices = devices.filter(status=status)
	else:
		status = ''

	if location in locations:
		devices = devices.filter(location=location)
	else:
		location = ''

	context = {
		'devices': devices.order_by('device_id'),
		'search_query': search_query,
		'selected_type': device_type,
		'selected_status': status,
		'selected_location': location,
		'device_types': Device.DeviceType.choices,
		'statuses': Device.Status.choices,
		'locations': locations,
	}
	return render(request, 'devices/device_list.html', context)
