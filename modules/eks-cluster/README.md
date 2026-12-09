# eks-cluster

See the [repo README](../../README.md). Inputs: `variables.tf`; outputs: `outputs.tf`; behaviour pinned by
`tests/plan.tftest.hcl`.

Pass at least two distinct private subnet IDs in `subnet_ids`. The module rejects
empty, null, repeated or whitespace-padded entries. The caller must verify that
the subnets span at least two availability zones. Different subnet IDs can
belong to the same zone.
