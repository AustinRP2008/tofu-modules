MODULES := eks-cluster gke-cluster
PLANS := -filter=tests/plan.tftest.hcl -filter=tests/example.tftest.hcl

.PHONY: check fmt $(MODULES)

check: $(MODULES)

fmt:
	tofu fmt -check -recursive modules

$(MODULES): fmt
	cd modules/$@ && tofu init -input=false -backend=false
	cd modules/$@ && tofu validate && tflint
	cd modules/$@ && tofu test $(PLANS)
