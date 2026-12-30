#!/usr/bin/env bash
# Terraform from its official image, so nothing has to be installed. Made for Google Cloud Shell, where you are signed in.
#   bash infra/tf.sh plan     what would change
#   bash infra/tf.sh apply    do it, after you typed yes
set -euo pipefail
cd "$(dirname "$0")"
project=$(sed -n 's/^project_id *= *"\(.*\)"/\1/p' terraform.tfvars)
export TF_VAR_viewer="user:$(gcloud config get-value account 2>/dev/null)" # whoever runs this may open the page
tf() { docker run --rm -it --network host -v "$PWD":/infra -w /infra -e TF_VAR_viewer hashicorp/terraform:1.13 "$@"; }
tf init -backend-config="bucket=${project}-tfstate" >/dev/null || tf init -backend-config="bucket=${project}-tfstate"
tf "$@"
