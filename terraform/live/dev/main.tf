terraform {
  required_version = ">= 1.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "us-west-2"
}

locals {
  project = "sauron"
  env     = "dev"

  tags = {
    Project     = local.project
    Environment = local.env
    ManagedBy   = "terraform"
  }
}

module "apprunner" {
  source = "../../modules/apprunner"

  name               = "${local.project}-${local.env}"
  ecr_repository_url = "926490628707.dkr.ecr.us-west-2.amazonaws.com/sauron-as-a-service"
  port               = 9000
  cpu                = 2048
  memory             = 4096
  health_check_path  = "/"

  environment_variables = {
    FLASK_APP = "src.frontend:app"
  }

  tags = local.tags
}
