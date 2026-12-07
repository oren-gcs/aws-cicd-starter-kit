variable "project" {
  description = "Short project name. Used as a prefix for the state bucket, lock table and KMS alias."
  type        = string

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,20}$", var.project))
    error_message = "project must be 2-21 chars: lowercase letters, digits and hyphens, starting with a letter."
  }
}

variable "region" {
  description = "AWS region that holds the Terraform state."
  type        = string
  default     = "us-east-1"
}

variable "noncurrent_state_days" {
  description = "Days to keep old versions of the state file before they expire."
  type        = number
  default     = 90
}
