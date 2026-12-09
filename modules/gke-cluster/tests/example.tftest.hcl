mock_provider "google" {}

variables {
  name            = "catalog-dev"
  project_id      = "example-catalog-000000"
  region          = "us-west1"
  network         = "example-dev"
  subnetwork      = "example-dev-us-west1"
  mode            = "standard"
  size            = "S"
  release_channel = "STABLE"
}

run "standard_node_pool_output" {
  command = plan

  assert {
    condition = output.node_pool == {
      machine_type = "e2-standard-2"
      min          = 1
      max          = 3
    }
    error_message = "A small standard cluster must report an e2-standard-2 pool with scaling bounds of 1 to 3."
  }
}

run "rejects_unknown_release_channel" {
  command = plan

  variables {
    release_channel = "PREVIEW"
  }

  expect_failures = [var.release_channel]
}
