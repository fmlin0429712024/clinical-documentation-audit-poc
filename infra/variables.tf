variable "project_id" { type = string }
variable "region" { type = string }
variable "github_repo" { type = string }

variable "envs" {
  description = "One full set of everything in env.tf for each name. Production is the same set again: add \"prod\"."
  type        = set(string)
}
