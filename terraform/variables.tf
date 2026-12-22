variable "name" {
  description = "Name used for all resources."
  type        = string
  default     = "secure-deploy-demo"
}

variable "region" {
  description = "AWS region."
  type        = string
  default     = "eu-west-1"
}

variable "instance_type" {
  description = "EC2 instance type (x86_64)."
  type        = string
  default     = "t3.micro"
}

variable "admin_cidr" {
  description = "Your own public IP in CIDR form, for example 203.0.113.10/32. Only this address can use SSH."
  type        = string

  validation {
    condition     = can(cidrhost(var.admin_cidr, 0)) && can(regex("/32$", var.admin_cidr))
    error_message = "Use a single IPv4 address ending in /32, so SSH is never open to a wide range."
  }
}

variable "ssh_public_key" {
  description = "Contents of your SSH public key (the .pub file, never the private key)."
  type        = string

  validation {
    condition     = can(regex("^(ssh-ed25519|ssh-rsa|ecdsa-sha2-)", var.ssh_public_key))
    error_message = "This must be an OpenSSH public key."
  }
}
