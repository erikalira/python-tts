output "environment_contract" {
  description = "Normalized infrastructure contract for the GCP e2-micro environment."
  value       = module.environment_contract.summary
}

output "instance_public_ip" {
  description = "Public IP of the bot host. Create the DNS record for public_hostname pointing here."
  value       = module.bot_host.public_ip
}

output "public_ip_is_static" {
  description = "Whether the public IP is a reserved static address. Ephemeral by default because GCP bills static addresses at a higher rate."
  value       = module.bot_host.public_ip_is_static
}

output "ssh_command" {
  description = "Ready to use SSH command for the bot host. SSH is admitted only through IAP, so a direct ssh to the public IP times out. The instance name mirrors the module's \"$${var.name_prefix}-bot\"."
  value       = "gcloud compute ssh ${module.bot_host.ssh_user}@${var.name_prefix}-bot --zone ${var.zone} --tunnel-through-iap"
}

output "app_dir" {
  description = "Application directory prepared on the instance by cloud-init."
  value       = var.app_dir
}

output "public_https_enabled" {
  description = "Whether public HTTPS ingress is enabled for the reverse proxy."
  value       = module.bot_host.public_https_enabled
}

output "bot_http_publicly_reachable" {
  description = "Whether the bot HTTP port is directly reachable from any allowlisted CIDR. Expected to be false."
  value       = module.bot_host.bot_http_publicly_reachable
}

output "ci_deploy_settings" {
  description = "Values scripts/deploy/setup-ci-deploy.sh stores as GitHub environment variables. Not secrets. Empty strings mean CI deploys are disabled."
  value = {
    GCP_PROJECT                    = var.project_id
    GCP_ZONE                       = var.zone
    GCP_INSTANCE                   = module.bot_host.instance_name
    GCP_WORKLOAD_IDENTITY_PROVIDER = module.bot_host.ci_deploy_workload_identity_provider
    GCP_DEPLOY_SERVICE_ACCOUNT     = module.bot_host.ci_deploy_service_account
  }
}
