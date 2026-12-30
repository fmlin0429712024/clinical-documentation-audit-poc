variable "project_id" { type = string }
variable "region" { type = string }
variable "github_repo" { type = string }

variable "envs" {
  description = "One full set of everything in env.tf for each name. Production is the same set again: add \"prod\"."
  type        = set(string)
}

variable "viewer" {
  description = "Who may open the page, e.g. user:someone@example.com. Passed on the command line, never written in this repo."
  type        = string
}
