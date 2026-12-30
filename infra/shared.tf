# Shared by dev and, later, prod: production has to run the very image that dev tested.
resource "google_artifact_registry_repository" "images" {
  repository_id = "cdi-audit"
  location      = var.region
  format        = "DOCKER"
  depends_on    = [google_project_service.apis]
}

# GitHub signs in with a pass that lasts minutes, not with a key. Only this repo, and only its main branch:
# a pull request can't deploy.
resource "google_iam_workload_identity_pool" "github" {
  workload_identity_pool_id = "cdi-audit-github"
  depends_on                = [google_project_service.apis]
}

resource "google_iam_workload_identity_pool_provider" "github" {
  workload_identity_pool_id          = google_iam_workload_identity_pool.github.workload_identity_pool_id
  workload_identity_pool_provider_id = "github"
  attribute_mapping = {
    "google.subject"       = "assertion.sub"
    "attribute.repository" = "assertion.repository"
  }
  attribute_condition = "assertion.repository == '${var.github_repo}' && assertion.ref == 'refs/heads/main'"
  oidc { issuer_uri = "https://token.actions.githubusercontent.com" }
}

output "github_sign_in" { value = google_iam_workload_identity_pool_provider.github.name }
