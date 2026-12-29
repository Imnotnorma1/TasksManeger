resource "terraform_data" "k3s_control" {
  depends_on = [
    terraform_data.ssh_check["control"]
  ]

  triggers_replace = [
    var.k3s_version,
    var.control_ip,
    var.cluster_interface
  ]

  connection {
    type        = "ssh"
    host        = var.control_ip
    user        = var.ssh_user
    private_key = file(pathexpand(var.ssh_private_key_path))
    host_key    = var.control_host_key
    timeout     = "5m"
  }

  provisioner "remote-exec" {
    inline = [
      "set -eu",

      "sudo -n install -d -m 0755 /etc/rancher/k3s",

      "sudo -n sh -c 'umask 077; if [ ! -s /etc/rancher/k3s/agent-password ]; then openssl rand -hex 32 > /etc/rancher/k3s/agent-password; fi'",

      "installer=$(mktemp)",
      "trap 'rm -f \"$installer\"' EXIT",

      "curl -fsSL https://get.k3s.io -o \"$installer\"",

      "sudo -n env INSTALL_K3S_VERSION='${var.k3s_version}' sh \"$installer\" server --node-name k3s-control --node-ip ${var.control_ip} --advertise-address ${var.control_ip} --tls-san ${var.control_ip} --flannel-iface ${var.cluster_interface} --agent-token-file /etc/rancher/k3s/agent-password",

      "sudo -n k3s kubectl wait --for=create node/k3s-control --timeout=120s",
      "sudo -n k3s kubectl wait --for=condition=Ready node/k3s-control --timeout=300s",
      "sudo -n k3s kubectl get nodes -o wide"
    ]
  }
}

resource "terraform_data" "k3s_worker" {
  depends_on = [
    terraform_data.k3s_control,
    terraform_data.ssh_check["worker"]
  ]

  triggers_replace = [
    var.k3s_version,
    var.control_ip,
    var.worker_ip,
    var.cluster_interface
  ]

  connection {
    type        = "ssh"
    host        = var.worker_ip
    user        = var.ssh_user
    private_key = file(pathexpand(var.ssh_private_key_path))
    host_key    = var.worker_host_key
    timeout     = "5m"
  }

  # Создаём защищённый временный каталог
  provisioner "remote-exec" {
    inline = [
      "install -d -m 0700 ~/.terraform-k3s"
    ]
  }

  # Передаём токен по SSH
  provisioner "file" {
    content     = trimspace(var.k3s_agent_token)
    destination = "/home/${var.ssh_user}/.terraform-k3s/agent-token"
  }

  # Устанавливаем K3s Agent
  provisioner "remote-exec" {
    inline = [
      "set -eu",

      "sudo -n install -d -m 0755 /etc/rancher/k3s",

      "sudo -n install -m 0600 -o root -g root ~/.terraform-k3s/agent-token /etc/rancher/k3s/agent-token",

      "rm -f ~/.terraform-k3s/agent-token",
      "rmdir ~/.terraform-k3s",

      "installer=$(mktemp)",
      "trap 'rm -f \"$installer\"' EXIT",

      "curl -fsSL https://get.k3s.io -o \"$installer\"",

      "sudo -n env INSTALL_K3S_VERSION='${var.k3s_version}' sh \"$installer\" agent --server https://${var.control_ip}:6443 --token-file /etc/rancher/k3s/agent-token --node-name k3s-worker --node-ip ${var.worker_ip} --flannel-iface ${var.cluster_interface}",

      "sudo -n systemctl is-active k3s-agent"
    ]
  }
}