# Model card

The optional contextual model is `protectai/deberta-v3-base-prompt-injection-v2`, revision `90c9989b1a342275dd0d1a95aad283c04e075671`, Apache-2.0 model license. Its model card warns about false positives on system prompts and notes underlying training-data license responsibilities. This repository does not redistribute weights. Phase 8 verified cached safetensors loading and CPU inference; MPS was detected but this model/device combination raised a placeholder-storage runtime error, so CPU is the validated default.

## Evaluation interpretation

The independent benchmark contains 809 benign and 2,402 injection-labelled rows. The external majority comparator therefore always predicts injection; it is a descriptive label-distribution reference, not a fitted model. The historical synthetic `DummyClassifier` is reported separately because it was fitted on a balanced synthetic training split. The rule/transformer ensemble's 52.6% figure is raw detector disagreement, not confirmed incident rate or measured manual-review workload. All model outputs are advisory and require application policy, isolation, authorization and human oversight.
