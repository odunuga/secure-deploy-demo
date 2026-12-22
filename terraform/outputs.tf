output "public_ip" {
  description = "Point your domain's A record here, and use it in the Ansible inventory."
  value       = aws_eip.web.public_ip
}
