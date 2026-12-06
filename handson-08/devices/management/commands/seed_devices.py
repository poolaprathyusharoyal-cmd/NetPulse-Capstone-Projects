from django.core.management.base import BaseCommand
from devices.models import Device


SAMPLE_DEVICES = [
    {'device_id': 'RTR-801', 'device_name': 'Chennai Core Router', 'device_type': 'Router', 'ip_address': '192.168.81.11', 'status': 'Online', 'location': 'Chennai'},
    {'device_id': 'RTR-802', 'device_name': 'Bengaluru Edge Router', 'device_type': 'Router', 'ip_address': '192.168.81.12', 'status': 'Online', 'location': 'Bengaluru'},
    {'device_id': 'RTR-803', 'device_name': 'Hyderabad Branch Router', 'device_type': 'Router', 'ip_address': '192.168.81.13', 'status': 'Offline', 'location': 'Hyderabad'},
    {'device_id': 'RTR-804', 'device_name': 'Coimbatore Core Router', 'device_type': 'Router', 'ip_address': '192.168.81.14', 'status': 'Online', 'location': 'Coimbatore'},
    {'device_id': 'RTR-805', 'device_name': 'Mumbai Edge Router', 'device_type': 'Router', 'ip_address': '192.168.81.15', 'status': 'Offline', 'location': 'Mumbai'},
    {'device_id': 'SW-801', 'device_name': 'Chennai Access Switch', 'device_type': 'Switch', 'ip_address': '10.81.81.21', 'status': 'Online', 'location': 'Chennai'},
    {'device_id': 'SW-802', 'device_name': 'Bengaluru Core Switch', 'device_type': 'Switch', 'ip_address': '10.81.81.22', 'status': 'Online', 'location': 'Bengaluru'},
    {'device_id': 'SW-803', 'device_name': 'Hyderabad Floor Switch', 'device_type': 'Switch', 'ip_address': '10.81.81.23', 'status': 'Offline', 'location': 'Hyderabad'},
    {'device_id': 'SW-804', 'device_name': 'Coimbatore Lab Switch', 'device_type': 'Switch', 'ip_address': '10.81.81.24', 'status': 'Online', 'location': 'Coimbatore'},
    {'device_id': 'SW-805', 'device_name': 'Mumbai Access Switch', 'device_type': 'Switch', 'ip_address': '10.81.81.25', 'status': 'Online', 'location': 'Mumbai'},
    {'device_id': 'SRV-801', 'device_name': 'Chennai App Server', 'device_type': 'Server', 'ip_address': '172.16.81.31', 'status': 'Online', 'location': 'Chennai'},
    {'device_id': 'SRV-802', 'device_name': 'Bengaluru Database Server', 'device_type': 'Server', 'ip_address': '172.16.81.32', 'status': 'Online', 'location': 'Bengaluru'},
    {'device_id': 'SRV-803', 'device_name': 'Hyderabad Backup Server', 'device_type': 'Server', 'ip_address': '172.16.81.33', 'status': 'Offline', 'location': 'Hyderabad'},
    {'device_id': 'SRV-804', 'device_name': 'Coimbatore File Server', 'device_type': 'Server', 'ip_address': '172.16.81.34', 'status': 'Online', 'location': 'Coimbatore'},
    {'device_id': 'SRV-805', 'device_name': 'Mumbai Monitoring Server', 'device_type': 'Server', 'ip_address': '172.16.81.35', 'status': 'Online', 'location': 'Mumbai'},
]


class Command(BaseCommand):
    help = 'Add the 15 sample devices without changing existing records.'

    def handle(self, *args, **options):
        created_count = 0
        existing_count = 0

        for sample in SAMPLE_DEVICES:
            _, created = Device.objects.get_or_create(
                device_id=sample['device_id'],
                defaults={
                    'device_name': sample['device_name'],
                    'device_type': sample['device_type'],
                    'ip_address': sample['ip_address'],
                    'status': sample['status'],
                    'location': sample['location'],
                },
            )
            if created:
                created_count += 1
            else:
                existing_count += 1

        self.stdout.write(f'Created: {created_count}')
        self.stdout.write(f'Existing: {existing_count}')
        self.stdout.write(f'Current total: {Device.objects.count()}')