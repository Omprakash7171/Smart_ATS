from django.core.management.base import BaseCommand
from applications.models import Application
from ai_engine.services import analyze_resume

class Command(BaseCommand):
    help = 'Re-analyze applications that have no AI score'

    def add_arguments(self, parser):
        parser.add_argument(
            '--all',
            action='store_true',
            help='Re-analyze all applications, even those with existing scores',
        )

    def handle(self, *args, **options):
        qs = Application.objects.filter(ai_score__isnull=True)
        if options['all']:
            qs = Application.objects.all()

        total = qs.count()
        if total == 0:
            self.stdout.write('No applications to analyze.')
            return

        self.stdout.write(f'Analyzing {total} application(s)...')
        for idx, app in enumerate(qs, 1):
            try:
                analyze_resume(app.id)
                self.stdout.write(f'  [{idx}/{total}] Application #{app.id} - {app.candidate.username} -> {app.job.title}')
            except Exception as e:
                self.stdout.write(self.style.ERROR(f'  [{idx}/{total}] Failed: {e}'))

        self.stdout.write(self.style.SUCCESS(f'Done. Analyzed {total} application(s).'))
