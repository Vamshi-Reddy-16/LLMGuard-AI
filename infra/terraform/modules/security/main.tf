variable "name" {
  type = string
}

variable "vpc_id" {
  type = string
}

variable "public_ingress_cidrs" {
  type = list(string)
}

variable "tags" {
  type = map(string)
}

resource "aws_security_group" "application" {
  name        = "${var.name}-application"
  description = "LLMGuard application; databases and Redis are not public"
  vpc_id      = var.vpc_id
  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
  tags = var.tags
}

resource "aws_vpc_security_group_ingress_rule" "https" {
  for_each          = toset(var.public_ingress_cidrs)
  security_group_id = aws_security_group.application.id
  cidr_ipv4         = each.value
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}

output "application_security_group_id" {
  value = aws_security_group.application.id
}
