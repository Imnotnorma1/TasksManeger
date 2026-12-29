variable "control_ip" {
  type = string
  default = "192.168.56.10"
}

variable "worker_ip" {
  type = string
  default = "192.168.56.11"
}

variable "ssh_user" {
  type = string
  default = "devops"
}

variable "ssh_private_key_path" {
  type = string
}

variable "control_host_key" {
  type = string
}

variable "worker_host_key" {
  type = string
}

variable "k3s_version" {
  type = string
  default = "v1.36.5+k3s1"
}

variable "cluster_interface" {
  type = string
  default = "enp0s8"
}

variable "k3s_agent_token" {
  description = "Secure K3s agent authentication token"
  type = string
  sensitive = true
  ephemeral = true
}