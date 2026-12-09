mock_provider "aws" {
  mock_resource "aws_iam_role" {
    defaults = { arn = "arn:aws:iam::000000000000:role/example" }
  }
  mock_resource "aws_kms_key" {
    defaults = { arn = "arn:aws:kms:us-east-2:000000000000:key/00000000-0000-0000-0000-000000000000" }
  }
}

variables {
  name         = "catalog-dev"
  subnet_ids   = ["subnet-1234abcd", "subnet-5678efab"]
  compute_mode = "managed"
  size         = "M"
}

run "managed_node_group_output" {
  command = plan

  assert {
    condition = output.node_group == {
      instance_type = "m6i.large"
      min           = 2
      max           = 6
    }
    error_message = "A medium managed cluster must report an m6i.large group with scaling bounds of 2 to 6."
  }
}

run "rejects_unknown_compute_mode" {
  command = plan

  variables {
    compute_mode = "serverless"
  }

  expect_failures = [var.compute_mode]
}
