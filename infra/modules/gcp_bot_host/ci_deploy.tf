# Keyless CI deploys from GitHub Actions (ADR 0010).
#
# GitHub's OIDC token is exchanged for a short-lived token of a dedicated
# service account through Workload Identity Federation: no Google key exists
# anywhere. The exchange is accepted only for one repository (by immutable
# numeric id, so a renamed or recreated repository with the same name cannot
# use it) and only for jobs running in one protected GitHub environment, which
# requires the maintainer's approval.
#
# The service account can do two things, both scoped to this one instance:
# open an IAP tunnel to it (roles/iap.tunnelResourceAccessor) and read it,
# including the SSH host keys the guest agent publishes (roles/compute.viewer).
# It cannot change metadata, firewall rules or IAM. What it may run once
# connected is fixed on the host by a forced command (vm-ci-deploy-gate.sh).
#
# The firewall is unchanged: port 22 still admits only Google's IAP range.

locals {
  ci_deploy_enabled = var.ci_deploy_github_repository_id != ""
}

check "ci_deploy_configuration" {
  assert {
    condition     = !local.ci_deploy_enabled || var.ci_deploy_github_environment != ""
    error_message = "ci_deploy_github_environment is required with ci_deploy_github_repository_id: without it any workflow of the repository could deploy."
  }
}

resource "google_project_service" "ci_deploy" {
  for_each = local.ci_deploy_enabled ? toset([
    "iam.googleapis.com",
    "iamcredentials.googleapis.com",
    "sts.googleapis.com",
    "iap.googleapis.com",
  ]) : toset([])

  project = var.project_id
  service = each.value

  # Other workloads in the project may rely on these APIs.
  disable_on_destroy = false
}

resource "google_iam_workload_identity_pool" "github" {
  count = local.ci_deploy_enabled ? 1 : 0

  project                   = var.project_id
  workload_identity_pool_id = "${var.name_prefix}-github"
  display_name              = "GitHub Actions"
  description               = "GitHub Actions OIDC for python-tts CI deploys."

  depends_on = [google_project_service.ci_deploy]
}

resource "google_iam_workload_identity_pool_provider" "github" {
  count = local.ci_deploy_enabled ? 1 : 0

  project                            = var.project_id
  workload_identity_pool_id          = google_iam_workload_identity_pool.github[0].workload_identity_pool_id
  workload_identity_pool_provider_id = "github-actions"
  display_name                       = "GitHub Actions"

  # Only claims present in every GitHub OIDC token: a mapping that reads an
  # absent claim (job_workflow_ref exists only inside reusable workflows) makes
  # the token exchange fail.
  attribute_mapping = {
    "google.subject"          = "assertion.sub"
    "attribute.repository_id" = "assertion.repository_id"
    "attribute.repository"    = "assertion.repository"
    "attribute.environment"   = "assertion.environment"
    "attribute.ref"           = "assertion.ref"
  }

  # Evaluated on every token exchange: other repositories, forks and jobs
  # outside the protected environment are refused before any IAM check.
  attribute_condition = join(" && ", [
    "assertion.repository_id == '${var.ci_deploy_github_repository_id}'",
    "assertion.environment == '${var.ci_deploy_github_environment}'",
  ])

  oidc {
    issuer_uri = "https://token.actions.githubusercontent.com"
  }
}

resource "google_service_account" "ci_deploy" {
  count = local.ci_deploy_enabled ? 1 : 0

  project      = var.project_id
  account_id   = "${var.name_prefix}-ci-deploy"
  display_name = "python-tts CI deploy"
  description  = "Used only by the approved GitHub Actions deploy job to reach ${var.name_prefix}-bot through IAP."
}

resource "google_service_account_iam_member" "ci_deploy_workload_identity" {
  count = local.ci_deploy_enabled ? 1 : 0

  service_account_id = google_service_account.ci_deploy[0].name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github[0].name}/attribute.environment/${var.ci_deploy_github_environment}"
}

resource "google_iap_tunnel_instance_iam_member" "ci_deploy" {
  count = local.ci_deploy_enabled ? 1 : 0

  project  = var.project_id
  zone     = var.zone
  instance = google_compute_instance.bot.name
  role     = "roles/iap.tunnelResourceAccessor"
  member   = "serviceAccount:${google_service_account.ci_deploy[0].email}"
}

resource "google_compute_instance_iam_member" "ci_deploy_viewer" {
  count = local.ci_deploy_enabled ? 1 : 0

  project       = var.project_id
  zone          = var.zone
  instance_name = google_compute_instance.bot.name
  role          = "roles/compute.viewer"
  member        = "serviceAccount:${google_service_account.ci_deploy[0].email}"
}
