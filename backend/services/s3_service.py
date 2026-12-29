import boto3
import tempfile

S3_BUCKET = "papermind-pdf-storage-2026-bucket"

s3_client = boto3.client("s3", region_name="eu-north-1")


def upload_pdf(file_path, document_id):
    s3_client.upload_file(
        str(file_path),
        S3_BUCKET,
        f"documents/{document_id}.pdf"
    )


def download_pdf(document_id):
    temp_file = tempfile.NamedTemporaryFile(
        suffix=".pdf",
        delete=False
    )
    temp_file.close()

    s3_client.download_file(
        S3_BUCKET,
        f"documents/{document_id}.pdf",
        temp_file.name
    )

    return temp_file.name


def delete_pdf(document_id):
    s3_client.delete_object(
        Bucket=S3_BUCKET,
        Key=f"documents/{document_id}.pdf"
    )
