terraform {
  required_version = ">= 1.5, < 2.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
  default_tags { tags = var.tags }
}

module "networking" {
  source              = "../../modules/networking"
  name                = var.name
  vpc_cidr            = var.vpc_cidr
  public_subnet_cidr  = var.public_subnet_cidr
  private_subnet_cidr = var.private_subnet_cidr
  availability_zone   = var.availability_zone
  tags                = var.tags
}

module "security" {
  source               = "../../modules/security"
  name                 = var.name
  vpc_id               = module.networking.vpc_id
  public_ingress_cidrs = var.public_ingress_cidrs
  tags                 = var.tags
}

module "compute" {
  source            = "../../modules/compute"
  name              = var.name
  subnet_id         = module.networking.private_subnet_id
  security_group_id = module.security.application_security_group_id
  ami_id            = var.ami_id
  instance_type     = var.instance_type
  enabled           = var.enable_compute
  tags              = var.tags
}

output "vpc_id" {
  value = module.networking.vpc_id
}

output "private_subnet_id" {
  value = module.networking.private_subnet_id
}

output "application_security_group_id" {
  value = module.security.application_security_group_id
}

output "compute_instance_id" {
  value = module.compute.instance_id
}
