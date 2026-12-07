output "state_bucket" {
  description = "Name of the S3 bucket that stores Terraform state."
  value       = aws_s3_bucket.state.id
}

output "lock_table" {
  description = "Name of the DynamoDB table used for state locking."
  value       = aws_dynamodb_table.lock.name
}

output "lock_table_arn" {
  description = "ARN of the lock table (input for the env roots)."
  value       = aws_dynamodb_table.lock.arn
}

output "state_kms_key_arn" {
  description = "ARN of the KMS key that encrypts state (input for the env roots)."
  value       = aws_kms_key.state.arn
}

output "backend_hcl" {
  description = "Paste into terraform/envs/<env>/backend.hcl (change the key per environment)."
  value       = <<-EOT
    bucket         = "${aws_s3_bucket.state.id}"
    key            = "envs/dev/terraform.tfstate"
    region         = "${var.region}"
    dynamodb_table = "${aws_dynamodb_table.lock.name}"
    kms_key_id     = "${aws_kms_key.state.arn}"
    encrypt        = true
  EOT
}
