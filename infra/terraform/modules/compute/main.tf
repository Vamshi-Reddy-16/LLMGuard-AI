variable "name" {
  type = string
}

variable "subnet_id" {
  type = string
}

variable "security_group_id" {
  type = string
}

variable "ami_id" {
  type = string
}

variable "instance_type" {
  type = string
}

variable "enabled" {
  type = bool
}

variable "tags" {
  type = map(string)
}

resource "aws_instance" "this" {
  count                       = var.enabled ? 1 : 0
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = var.subnet_id
  vpc_security_group_ids      = [var.security_group_id]
  associate_public_ip_address = false
  monitoring                  = true
  ebs_optimized               = true
  root_block_device {
    encrypted   = true
    volume_type = "gp3"
    volume_size = 30
  }
  tags = merge(var.tags, { Name = var.name })
}

output "instance_id" {
  value = try(aws_instance.this[0].id, null)
}
