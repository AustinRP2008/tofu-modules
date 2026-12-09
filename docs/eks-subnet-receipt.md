# Native eks-subnets receipt

Run `python3 -I -B bin/eks-subnet-receipt.py /absolute/path/to/mirror` with a Linux AMD64 OpenTofu installation and user/network namespaces enabled. The known-good case used OpenTofu 1.13.10. The mirror must contain the approved AWS 6.75.0 packages in OpenTofu's packed filesystem layout.

For a fresh mirror, run `tofu providers lock -platform=linux_amd64` followed by `tofu providers mirror -platform=linux_amd64 /absolute/path/to/mirror` from a disposable copy of the module. Check the installer signature before using the archives. Only the exact package hashes recorded in the producer are admitted. A different version requires an explicit review of its signed release and a corresponding update.

The producer projects committed module files and the pinned native test suite into a temporary directory. It verifies the compressed packages before starting OpenTofu with an empty home inside a network namespace. Initialization disables the backend. All nine runs use mocked providers and plan operations; they cover EKS Auto Mode and managed-node sizing, plus single, duplicate, empty, blank, padded and null subnet IDs.

The command emits a Gatekit v1 `eks-subnets` receipt bound to the current commit. Exit zero requires all nine native cases to pass. Exit one requires the named `rejects_duplicate_subnets` expected rejection to fail. Missing evidence or other errors produce an unknown outcome with exit two.
