from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('jobs', '0001_initial'),
    ]

    operations = [
        migrations.RunSQL(
            [
                "ALTER TABLE jobs ADD COLUMN company_name varchar(255)",
                "UPDATE jobs SET company_name = companies.name"
                " FROM companies WHERE jobs.company_id = companies.id",
                "ALTER TABLE jobs DROP COLUMN company_id",
                "ALTER TABLE jobs RENAME COLUMN company_name TO company",
            ],
            migrations.RunSQL.noop,
            state_operations=[
                migrations.AlterField(
                    model_name='job',
                    name='company',
                    field=models.CharField(blank=True, max_length=255, null=True),
                ),
            ],
        ),
    ]
