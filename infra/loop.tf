# --- the history: audits and rulings, copied from the log into a table that doesn't forget ---
resource "google_bigquery_dataset" "log" {
  for_each   = var.envs
  dataset_id = "cdi_audit_${each.key}"
  location   = var.region
  depends_on = [google_project_service.apis]
}

resource "google_logging_project_sink" "log" {
  for_each               = var.envs
  name                   = "cdi-audit-${each.key}"
  destination            = "bigquery.googleapis.com/${google_bigquery_dataset.log[each.key].id}"
  filter                 = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"${google_cloud_run_v2_service.audit[each.key].name}\" AND jsonPayload.event=(\"audited\" OR \"ruled\")"
  unique_writer_identity = true
  bigquery_options { use_partitioned_tables = true }
}

resource "google_bigquery_dataset_iam_member" "log_writes" {
  for_each   = var.envs
  dataset_id = google_bigquery_dataset.log[each.key].dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = google_logging_project_sink.log[each.key].writer_identity
}

# --- the identity of the weekly count: read this one table, open this one service, nothing else ---
resource "google_service_account" "loop" {
  for_each   = var.envs
  account_id = "cdi-audit-loop-${each.key}"
}

resource "google_service_account_iam_member" "github_is_loop" {
  for_each           = var.envs
  service_account_id = google_service_account.loop[each.key].name
  role               = "roles/iam.workloadIdentityUser"
  member             = "principalSet://iam.googleapis.com/${google_iam_workload_identity_pool.github.name}/attribute.repository/${var.github_repo}"
}

resource "google_bigquery_dataset_iam_member" "loop_reads" {
  for_each   = var.envs
  dataset_id = google_bigquery_dataset.log[each.key].dataset_id
  role       = "roles/bigquery.dataViewer"
  member     = google_service_account.loop[each.key].member
}

resource "google_project_iam_member" "loop_asks_bigquery" {
  for_each = var.envs
  project  = var.project_id
  role     = "roles/bigquery.jobUser" # may run a query. What it can read is decided by the line above
  member   = google_service_account.loop[each.key].member
}

resource "google_cloud_run_v2_service_iam_member" "loop_opens" {
  for_each = var.envs
  name     = google_cloud_run_v2_service.audit[each.key].name
  location = var.region
  role     = "roles/run.invoker"
  member   = google_service_account.loop[each.key].member
}
