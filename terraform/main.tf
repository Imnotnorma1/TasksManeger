terraform {
  required_version = ">= 1.10.0"
}

locals {
  nodes = {
    control = {
      ip       = var.control_ip
      host_key = var.control_host_key
    }

    worker = {
      ip       = var.worker_ip
      host_key = var.worker_host_key
    }
  }
}

resource "terraform_data" "ssh_check" {
  for_each = local.nodes

  connection {
    type        = "ssh"
    host        = each.value.ip
    user        = var.ssh_user
    private_key = file(pathexpand(var.ssh_private_key_path))
    host_key    = each.value.host_key
    timeout     = "30s"
  }

  provisioner "remote-exec" {
    inline = [
      "set -e",
      "echo 'SSH connection successful'",
      "hostname",
      "ip -br a",
      "uname -r"
    ]
  }
}