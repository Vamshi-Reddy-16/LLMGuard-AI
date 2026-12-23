variable "aws_region" {
  type    = string
  default = "us-east-1"
}
variable "name" {
  type    = string
  default = "llmguard-demo"
}
variable "vpc_cidr" {
  type    = string
  default = "10.42.0.0/16"
}
variable "public_subnet_cidr" {
  type    = string
  default = "10.42.1.0/24"
}
variable "private_subnet_cidr" {
  type    = string
  default = "10.42.2.0/24"
}
variable "availability_zone" {
  type    = string
  default = "us-east-1a"
}
variable "public_ingress_cidrs" {
  type    = list(string)
  default = []
}
variable "ami_id" {
  type    = string
  default = ""
}
variable "instance_type" {
  type    = string
  default = "t3.small"
}
variable "enable_compute" {
  type    = bool
  default = false
}
variable "tags" {
  type = map(string)
  default = {
    application = "llmguard-ai"
    environment = "demo"
    managed_by  = "terraform"
  }
}
