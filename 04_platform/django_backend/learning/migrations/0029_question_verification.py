from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('learning', '0028_misconceptions'),
    ]

    operations = [
        migrations.AddField(
            model_name='question',
            name='verification_status',
            field=models.CharField(choices=[('unverified', 'Unverified'), ('checked', 'Passed automatic checks'), ('needs_review', 'Needs a person to review'), ('verified', 'Verified by a person'), ('rejected', 'Rejected')], db_index=True, default='unverified', max_length=14),
        ),
        migrations.AddField(
            model_name='question',
            name='verification_note',
            field=models.CharField(blank=True, max_length=300),
        ),
        migrations.AddField(
            model_name='question',
            name='verified_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='question',
            name='verified_by',
            field=models.CharField(blank=True, max_length=60),
        ),
    ]
