output "service_url" {
  description = "URL of the App Runner service"
  value       = "https://${module.apprunner.service_url}"
}
