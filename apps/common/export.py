import csv
from io import StringIO

from django.core.files.base import ContentFile
from django.utils import timezone
from rest_framework import serializers
from rest_framework.validators import ValidationError

from apps.administration.config import ExportStatusChoices
from apps.administration.models import Report


def export_common_csv(columns, model=None, data_for_export: list[list] = None):
    """Common function for all the other export views."""

    assert not model or not data_for_export
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(columns)

    if model:
        query_set = model.objects if hasattr(model, "objects") else model
        for _object in query_set.all().values_list(*columns):
            writer.writerow(_object)

    if data_for_export:
        for _data in data_for_export:
            writer.writerow(_data)

    output.seek(0)
    return output


def save_export_on_s3(file_content, export_record):
    """Function to save the export CSV file in S3 using an in-function serializer."""

    class _ReportSerializer(serializers.ModelSerializer):
        class Meta:
            model = Report
            fields = ["file"]

        def create(self, validated_data):
            return Report.objects.create(**validated_data)

    current_datetime = timezone.localtime(timezone.now()).strftime("%Y%m%d_%H%M%S")
    file_name = f"report_{current_datetime}.csv"
    # check if the received file content is bytesio/stringio
    if isinstance(file_content, bytes):
        content_file = ContentFile(file_content, name=file_name)
    else:
        content_file = ContentFile(file_content.getvalue().encode("utf-8"), name=file_name)
    # save using serializer
    serializer = _ReportSerializer(data={"file": content_file})
    if serializer.is_valid():
        report_file = serializer.save()
    else:
        raise ValidationError(serializer.errors)

    # Update the export record
    export_record.file = report_file
    export_record.status = ExportStatusChoices.completed
    export_record.save()

    return export_record
