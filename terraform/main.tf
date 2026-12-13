terraform {
  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }
}

provider "docker" {}

resource "docker_volume" "devsecops_data" {
  name   = "devsecops-pfa_devsecops_data"
  driver = "local"

  lifecycle {
    prevent_destroy = true
    ignore_changes  = [labels]
  }
}
