# Specialist model creation, LoRA and Colibri

## Independent specialist models
Create and independently qualify small language models (SLMs) or role-specific adapters for defined semantic tasks. Establish a baseline using deterministic methods and unadapted inference. Domain examples can come from approved, provenance-tracked lexicons and labeled research evidence. Partition training, validation and held-out test sets by underlying task or source family to avoid leakage.

## LoRA training
LoRA (low-rank adaptation) changes a small set of trainable parameters rather than updating all base-model weights. Record base model and license, dataset versions, training configuration, adapter version, evaluation scope, and comparison against baseline. Qualify each specialist in isolation; test interactions when composed. Retrain only when measured deficiencies justify it. No completed training results are claimed.

## Colibri
Colibri is the planned inference service boundary. The inventoried interface includes model listing, health and chat-completion endpoints. A bounded Intellectus-side coordinator selects a model and version, carries scoped evidence, and records response identity, timing and resource usage. Serving capacity and actual adapter capabilities must be measured. Inference output is a candidate claim, not verified evidence.

## What WBS 10.3 will train

Colibri runs inference. We plan to train a language model or adapter separately and verify that Colibri can load the result. Before tuning, record the checkpoint and license, measure the original model with and without Intellectus tools, and freeze the evaluation cases. The existing setup guides establish how to run inference. They do not establish that a particular checkpoint can be fine-tuned or that Colibri can serve a particular adapter.

Test the trained model on new families with external reasoning tools disconnected. Score its proposal before any review, then measure which mistakes review prevents and which valid actions it blocks. [ADR 003](ArchitectureRepository/architecture/ADR-003-From-Simulation-to-Action-Review.md) explains the four configurations in the research design.

## Qualification
Measure correctness, unsupported-claim rate, counterexample detection, held-out generalization, latency and memory. Compare base model, individual adapter, deterministic-only and composed configurations. Keep test oracles separate from training and acquisition. Preserve licenses and model/dataset provenance.
