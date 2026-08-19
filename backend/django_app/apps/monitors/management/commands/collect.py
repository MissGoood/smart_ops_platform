from django.core.management.base import BaseCommand
from apps.monitors.collector import collect_and_save
import time


class Command(BaseCommand):
    help = '采集真实系统指标数据'

    def add_arguments(self, parser):
        parser.add_argument(
            '--interval', type=int, default=5,
            help='采集间隔（秒），默认5秒'
        )
        parser.add_argument(
            '--count', type=int, default=0,
            help='采集次数（0=无限），默认无限'
        )

    def handle(self, *args, **options):
        interval = options['interval']
        count = options['count']

        self.stdout.write(self.style.SUCCESS(f'开始采集（间隔{interval}秒）'))

        i = 0
        try:
            while count == 0 or i < count:
                i += 1
                self.stdout.write(f'\n--- 第{i}次采集 ---')
                data = collect_and_save()
                self.stdout.write(str(data))

                if count == 0 or i < count:
                    time.sleep(interval)

        except KeyboardInterrupt:
            self.stdout.write(self.style.WARNING('\n采集已停止'))