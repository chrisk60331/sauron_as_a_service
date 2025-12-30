output "service_url" {
  description = "URL of the App Runner service"
  value       = aws_apprunner_service.this.service_url
}

output "service_arn" {
  description = "ARN of the App Runner service"
  value       = aws_apprunner_service.this.arn
}

output "service_id" {
  description = "ID of the App Runner service"
  value       = aws_apprunner_service.this.service_id
}

