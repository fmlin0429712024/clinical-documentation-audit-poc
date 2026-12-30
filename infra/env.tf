# --- the service's own identity: it may ask Gemini, and nothing else ---
resource "google_service_account" "run" {
  for_each   = var.envs
  account_id = "cdi-audit-run-${each.key}"
}

resource "google_project_iam_member" "asks_gemini" {
  for_each = var.envs
  project  = var.project_id
  role     = "roles/aiplatform.user"
  member   = google_service_account.run[each.key].member
}

# --- the service ---
resource "google_cloud_run_v2_service" "audit" {
  for_each            = var.envs
  name                = "cdi-audit-${each.key}"
  location            = var.region
  iap_enabled         = true # a Google sign-in stands in front of every page
  deletion_protection = false

  template {
    service_account = google_service_account.run[each.key].email
    timeout         = "300s"
    scaling {
      min_instance_count = 0 # nobody there: nothing runs, nothing is paid
      max_instance_count = 1 # the queue lives in memory, so there can be only one; also a limit on what a runaway can cost
    }
    containers {
      image = "us-docker.pkg.dev/cloudrun/container/hello" # a placeholder until the first deploy
      env {
        name  = "GOOGLE_CLOUD_PROJECT"
        value = var.project_id
      }
      env {
        name  = "GOOGLE_CLOUD_LOCATION"
        value = "global"
      }
    }
  }

  lifecycle { # Terraform builds the shop. What is on the shelf is up to CD.
    ignore_changes = [template[0].containers[0].image, template[0].revision, client, client_version]
  }
  depends_on = [google_project_service.apis]
}

# --- who may open it ---
resource "google_project_service_identity" "iap" {
  provider   = google-beta
  service    = "iap.googleapis.com"
  depends_on = [google_project_service.apis]
}

resource "google_cloud_run_v2_service_iam_member" "iap_may_call" {
  for_each = var.envs
  name     = google_cloud_run_v2_service.audit[each.key].name
  location = var.region
  role     = "roles/run.invoker"
  member   = google_project_service_identity.iap.member
}

resource "google_iap_web_cloud_run_service_iam_member" "viewer" {
  for_each               = var.envs
  location               = var.region
  cloud_run_service_name = google_cloud_run_v2_service.audit[each.key].name
  role                   = "roles/iap.httpsResourceAccessor"
  member                 = var.viewer
}

# --- GitHub's identity for this environment: a new image for this one service, and nothing else in the project ---
resource "google_service_account" "deploy" {
  for_each   = var.envs
  account_id = "cdi-audit-deploy-${each.key}"
}

resource "google_service_account_iam_member" "github_is_deployer" {
  for_each           = var.envs
  service_account_id = google_service_account.deploy[each.key].name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repository/${var.github_repo}"
}

resource "google_cloud_run_v2_service_iam_member" "deployer_updates" {
  for_each = var.envs
  name     = google_cloud_run_v2_service.audit[each.key].name
  location = var.region
  role     = "roles/run.developer"
  member   = google_service_account.deploy[each.key].member
}

resource "google_service_account_iam_member" "deployer_runs_as" {
  for_each           = var.envs
  service_account_id = google_service_account.run[each.key].name
  role               = "roles/iam.serviceAccountUser"
  member             = google_service_account.deploy[each.key].member
}

resource "google_artifact_registry_repository_iam_member" "deployer_pushes" {
  for_each   = var.envs
  repository = google_artifact_registry_repository.images.name
  location   = var.region
  role       = "roles/artifactregistry.writer"
  member     = google_service_account.deploy[each.key].member
}

output "url" { value = { for e, s in google_cloud_run_v2_service.audit : e => s.uri } }
