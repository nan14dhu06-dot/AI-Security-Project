resource "aws_s3_bucket" "my_secret_data" {
  bucket = "my-company-secret-files-123"
  acl    = "public-read"
}
