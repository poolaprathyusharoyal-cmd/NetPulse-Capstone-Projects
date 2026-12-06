from django.contrib import admin
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from .models import Device


def make_device(device_id, name, device_type='Router', status='Online', location='Chennai', ip='192.168.10.1'):
	return Device.objects.create(
		device_id=device_id,
		device_name=name,
		device_type=device_type,
		ip_address=ip,
		status=status,
		location=location,
	)


class DeviceModelTests(TestCase):
	def test_device_can_be_created(self):
		device = make_device('RTR-001', 'Chennai Core Router')
		self.assertEqual(device.device_id, 'RTR-001')
		self.assertEqual(device.ip_address, '192.168.10.1')
		self.assertIsNotNone(device.created_at)

	def test_device_id_must_be_unique(self):
		make_device('RTR-001', 'First Router')
		with self.assertRaises(IntegrityError):
			with transaction.atomic():
				make_device('RTR-001', 'Duplicate Router', ip='192.168.10.2')

	def test_status_defaults_to_online(self):
		device = Device.objects.create(
			device_id='RTR-002',
			device_name='Branch Router',
			device_type=Device.DeviceType.ROUTER,
			ip_address='192.168.10.3',
			location='Bengaluru',
		)
		self.assertEqual(device.status, Device.Status.ONLINE)

	def test_string_representation_contains_id_and_name(self):
		device = make_device('RTR-003', 'Edge Router')
		self.assertEqual(str(device), 'RTR-003 - Edge Router')

	def test_device_type_and_status_choices(self):
		self.assertEqual(Device.DeviceType.values, ['Router', 'Switch', 'Server'])
		self.assertEqual(Device.Status.values, ['Online', 'Offline'])


class DeviceAdminTests(TestCase):
	def test_device_is_registered_with_expected_admin_columns(self):
		self.assertIn(Device, admin.site._registry)
		model_admin = admin.site._registry[Device]
		self.assertEqual(
			model_admin.list_display,
			('device_id', 'device_name', 'device_type', 'ip_address', 'status', 'location', 'created_at'),
		)
		self.assertEqual(model_admin.search_fields, ('device_id', 'device_name', 'ip_address'))
		self.assertEqual(model_admin.list_filter, ('device_type', 'status', 'location'))

	def test_add_device_admin_route_redirects_to_login(self):
		response = self.client.get(reverse('admin:devices_device_add'))
		self.assertEqual(response.status_code, 302)
		self.assertIn('/admin/login/', response.url)


class DashboardViewTests(TestCase):
	def test_dashboard_returns_200_and_uses_dashboard_template(self):
		response = self.client.get(reverse('devices:dashboard'))
		self.assertEqual(response.status_code, 200)
		self.assertTemplateUsed(response, 'devices/dashboard.html')

	def test_empty_database_displays_zero_counts(self):
		response = self.client.get(reverse('devices:dashboard'))
		self.assertEqual(response.context['total_devices'], 0)
		self.assertEqual(response.context['online_devices'], 0)
		self.assertEqual(response.context['offline_devices'], 0)
		self.assertEqual(response.context['location_count'], 0)
		self.assertContains(response, 'No devices registered')

	def test_dashboard_counts_devices_status_and_distinct_locations(self):
		make_device('RTR-001', 'Chennai Router', status='Online', location='Chennai')
		make_device('SW-001', 'Chennai Switch', 'Switch', 'Offline', 'Chennai', '192.168.10.2')
		make_device('SRV-001', 'Mumbai Server', 'Server', 'Online', 'Mumbai', '192.168.10.3')
		response = self.client.get(reverse('devices:dashboard'))
		self.assertEqual(response.context['total_devices'], 3)
		self.assertEqual(response.context['online_devices'], 2)
		self.assertEqual(response.context['offline_devices'], 1)
		self.assertEqual(response.context['location_count'], 2)


class DeviceInventoryTests(TestCase):
	@classmethod
	def setUpTestData(cls):
		make_device('RTR-801', 'Chennai Core Router', 'Router', 'Online', 'Chennai', '192.168.81.11')
		make_device('SW-801', 'Bengaluru Access Switch', 'Switch', 'Offline', 'Bengaluru', '10.81.81.21')
		make_device('SRV-801', 'Mumbai App Server', 'Server', 'Online', 'Mumbai', '172.16.81.31')
		make_device('RTR-802', 'Chennai Edge Router', 'Router', 'Offline', 'Chennai', '192.168.81.12')

	def get_inventory(self, query=None):
		return self.client.get(reverse('devices:device_list'), query or {})

	def assert_device_ids(self, response, expected_ids):
		self.assertEqual(
			list(response.context['devices'].values_list('device_id', flat=True)),
			expected_ids,
		)

	def test_inventory_page_and_records(self):
		response = self.get_inventory()
		self.assertEqual(response.status_code, 200)
		self.assertTemplateUsed(response, 'devices/device_list.html')
		self.assertContains(response, 'Chennai Core Router')
		self.assertContains(response, 'RTR-801')

	def test_empty_state_is_displayed(self):
		Device.objects.all().delete()
		response = self.get_inventory()
		self.assertContains(response, 'Your inventory is empty')

	def test_search_by_device_name(self):
		self.assert_device_ids(self.get_inventory({'q': 'access switch'}), ['SW-801'])

	def test_search_by_device_id(self):
		self.assert_device_ids(self.get_inventory({'q': 'RTR-802'}), ['RTR-802'])

	def test_search_by_ip_address(self):
		self.assert_device_ids(self.get_inventory({'q': '172.16.81.31'}), ['SRV-801'])

	def test_search_by_location(self):
		self.assert_device_ids(self.get_inventory({'q': 'Bengaluru'}), ['SW-801'])

	def test_search_with_no_match(self):
		response = self.get_inventory({'q': 'not-present'})
		self.assert_device_ids(response, [])
		self.assertContains(response, 'No matching devices')

	def test_online_and_offline_filters(self):
		self.assert_device_ids(self.get_inventory({'status': 'Online'}), ['RTR-801', 'SRV-801'])
		self.assert_device_ids(self.get_inventory({'status': 'Offline'}), ['RTR-802', 'SW-801'])

	def test_router_switch_and_server_filters(self):
		self.assert_device_ids(self.get_inventory({'type': 'Router'}), ['RTR-801', 'RTR-802'])
		self.assert_device_ids(self.get_inventory({'type': 'Switch'}), ['SW-801'])
		self.assert_device_ids(self.get_inventory({'type': 'Server'}), ['SRV-801'])

	def test_location_filter(self):
		self.assert_device_ids(self.get_inventory({'location': 'Chennai'}), ['RTR-801', 'RTR-802'])

	def test_search_and_filters_combine(self):
		response = self.get_inventory({
			'q': 'Chennai',
			'type': 'Router',
			'status': 'Online',
			'location': 'Chennai',
		})
		self.assert_device_ids(response, ['RTR-801'])
		self.assertEqual(response.context['selected_type'], 'Router')
		self.assertEqual(response.context['selected_status'], 'Online')
		self.assertEqual(response.context['selected_location'], 'Chennai')

	def test_clear_filters_restores_all_devices(self):
		response = self.get_inventory({'q': 'Mumbai', 'status': 'Online'})
		self.assert_device_ids(response, ['SRV-801'])
		self.assert_device_ids(self.get_inventory(), ['RTR-801', 'RTR-802', 'SRV-801', 'SW-801'])

	def test_invalid_filter_values_are_ignored(self):
		response = self.get_inventory({'type': 'Unknown', 'status': 'Unknown', 'location': 'Unknown'})
		self.assert_device_ids(response, ['RTR-801', 'RTR-802', 'SRV-801', 'SW-801'])
		self.assertEqual(response.context['selected_type'], '')
