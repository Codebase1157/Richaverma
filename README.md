# QSAFE-Net

**QSAFE-Net: A Quantum Self-Attention Flow Encoder Network for Cross-Dataset Big-Data Intrusion Detection in Cloud Environments**

[![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.4-ee4c2c.svg)](https://pytorch.org/)
[![PennyLane](https://img.shields.io/badge/PennyLane-0.39-2ca5e0.svg)](https://pennylane.ai/)
[![Qiskit](https://img.shields.io/badge/Qiskit-IBM%20Runtime-6929c4.svg)](https://qiskit.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

Official implementation of **QSAFE-Net**, a hybrid quantum-classical intrusion detection system that integrates:

- **Compound-matrix quantum self-attention** with Hamming-weight-preserving RBS gates (≈ 120 trainable angles vs ≈ 200 K classical)
- **Matrix-product-state (MPS) amplitude encoding** for efficient classical-to-quantum data loading
- **Sinkhorn optimal-transport** feature alignment for cross-dataset generalisation
- **Apache Spark** big-data pipeline scaling to 46.6 M flows on a 16-node cluster
- **IBM Heron R2** hardware validation of a 4-qubit, 16-gate subset

---

## Headline Results

| Metric | Value | Notes |
|---|---|---|
| Same-dataset macro-F1 (mean over 3 corpora) | **99.42 %** | mean ± 0.08 over 5 seeds |
| Cross-dataset macro-F1 (UDA) | **95.14 ± 0.31 %** | off-diagonal mean over 6 directional pairs |
| Cross-dataset macro-F1 (strict NTA) | **88.92 ± 0.46 %** | no target access |
| Attention parameters | **120 (quantum)** | vs ≈ 200 K classical equivalent |
| Throughput on 16-node Spark | **53,100 flows/s** | strong scaling to 32 nodes |
| Simulator–hardware gap | **1.42 pp** | 4-qubit subset on IBM Heron R2 |

Full numerical results, tables, and figures are reported in the manuscript.

---

## Repository Structure

```
QSAFE-Net/
├── README.md                       # this file
├── LICENSE
├── requirements.txt                # Python dependencies
├── environment.yml                 # Conda environment (optional)
├── setup.py                        # pip installable package
├── .gitignore
│
├── configs/                        # YAML hyperparameter configs
│   ├── default.yaml
│   ├── cic_iot_2022.yaml
│   ├── cic_iot_2023.yaml
│   ├── edge_iiotset.yaml
│   └── hardware_validation.yaml
│
├── qsafenet/                       # core package
│   ├── data/                       # Spark preprocessing + label harmonisation
│   ├── alignment/                  # Sinkhorn optimal transport
│   ├── quantum/                    # MPS encoding, RBS gates, compound attention
│   ├── models/                     # full QSAFE-Net model + MLP head
│   ├── training/                   # trainer, focal loss, distributed launcher
│   ├── evaluation/                 # metrics, cross-dataset evaluation
│   └── hardware/                   # IBM Heron R2 Qiskit Runtime client
│
├── scripts/                        # CLI entry points
│   ├── prepare_data.py             # dataset preparation from raw archives
│   ├── train.py                    # main training script
│   ├── evaluate.py                 # standalone evaluation
│   ├── run_cross_dataset.py        # UDA + NTA cross-dataset matrix
│   ├── run_ablation.py             # ablation study (Table 6)
│   ├── run_scalability.py          # scalability study (Fig. 4)
│   └── run_hardware_validation.py  # 4-qubit subset on IBM Heron R2
│
├── tests/                          # unit tests
└── docs/                           # additional documentation
```

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/<author-username>/QSAFE-Net.git
cd QSAFE-Net
```

### 2. Create a Python environment (Python ≥ 3.10)

**Using conda:**

```bash
conda env create -f environment.yml
conda activate qsafenet
```

**Using pip + venv:**

```bash
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

### 3. (Optional) GPU + Lightning-GPU plugin

For full reproduction of the wall-clock numbers reported in the paper, install the PennyLane Lightning-GPU plugin against your local CUDA build:

```bash
pip install pennylane-lightning-gpu
```

If a GPU is unavailable, the code falls back to `lightning.qubit` automatically and the same numerical results are produced (only the wall-clock differs).

### 4. (Optional) IBM Quantum credentials

Hardware validation on IBM Heron R2 requires an IBM Quantum account:

```bash
python -c "from qiskit_ibm_runtime import QiskitRuntimeService; QiskitRuntimeService.save_account(token='<YOUR_TOKEN>', channel='ibm_quantum', overwrite=True)"
```

---

## Dataset Preparation

The three benchmark corpora must be downloaded from their official sources (links and licences below). Once the raw archives are obtained, run:

```bash
python scripts/prepare_data.py \
    --cic_iot_2022_path /path/to/CIC-IoT-2022/ \
    --cic_iot_2023_path /path/to/CICIoT2023/ \
    --edge_iiotset_path /path/to/Edge-IIoTset/ \
    --output_dir ./data/processed \
    --spark_master local[*]
```

This will:

1. Apply the **NetFlow v2 schema** harmonisation of Sarhan et al. [26]
2. Apply the **log-quantile** transform to continuous features
3. Apply the **label harmonisation** mapping of Table 3 of the paper
4. Write the three processed corpora as partitioned Parquet under `./data/processed/`
5. Print per-class support counts for sanity checking against Table 3

### Raw archive sources

| Corpus | Official URL | Licence |
|---|---|---|
| CIC-IoT 2022 | https://www.unb.ca/cic/datasets/iotdataset-2022.html | CIC academic licence |
| CIC-IoT 2023 | https://www.unb.ca/cic/datasets/iotdataset-2023.html | CIC academic licence |
| Edge-IIoTset | https://ieee-dataport.org/documents/edge-iiotset-new-comprehensive-realistic-cyber-security-dataset-iot-and-iiot-applications | IEEE DataPort |

---

## Reproducing the Paper

All experiments below use the same five random seeds reported in the paper: **{17, 42, 71, 113, 257}**.

### Table 4 — Same-dataset macro-F1

```bash
python scripts/train.py --config configs/cic_iot_2022.yaml --seeds 17 42 71 113 257
python scripts/train.py --config configs/cic_iot_2023.yaml --seeds 17 42 71 113 257
python scripts/train.py --config configs/edge_iiotset.yaml --seeds 17 42 71 113 257
```

### Table 5 — Cross-dataset macro-F1 (UDA + NTA)

```bash
python scripts/run_cross_dataset.py \
    --config configs/default.yaml \
    --protocols UDA NTA \
    --seeds 17 42 71 113 257 \
    --output_dir ./results/cross_dataset
```

### Table 6 — Ablation (CIC-IoT 2023 → Edge-IIoTset)

```bash
python scripts/run_ablation.py \
    --config configs/default.yaml \
    --source cic_iot_2023 \
    --target edge_iiotset \
    --seeds 17 42 71 113 257 \
    --output_dir ./results/ablation
```

### Table 7 + Fig. 4 — Scalability

```bash
python scripts/run_scalability.py \
    --config configs/default.yaml \
    --num_workers 4 8 16 24 32 \
    --output_dir ./results/scalability
```

### Hardware validation on IBM Heron R2 (4-qubit subset)

```bash
python scripts/run_hardware_validation.py \
    --config configs/hardware_validation.yaml \
    --backend ibm_heron_r2 \
    --shots 8192 \
    --validation_subset_size 10000 \
    --output_dir ./results/hardware
```

---

## Pretrained Checkpoints

Pretrained model weights for each source corpus are released under `./checkpoints/`:

| File | Source corpus | Seed | Same-dataset macro-F1 |
|---|---|---|---|
| `qsafenet_cic_iot_2022_seed17.pt`  | CIC-IoT 2022  | 17 | 99.41 % |
| `qsafenet_cic_iot_2023_seed17.pt`  | CIC-IoT 2023  | 17 | 99.49 % |
| `qsafenet_edge_iiotset_seed17.pt`  | Edge-IIoTset  | 17 | 99.36 % |

Load with:

```python
from qsafenet.models import QSAFENet
model = QSAFENet.from_checkpoint("./checkpoints/qsafenet_cic_iot_2023_seed17.pt")
```

---

## Architecture Summary

```
   Raw flow (46–61 NetFlow features)
              │
              ▼
   NetFlow v2 harmonisation + log-quantile transform
              │
              ▼
   Sinkhorn optimal transport alignment   ◄── (source ↔ target marginals)
              │
              ▼
   Reshape to 16 × 32 byte image
              │
              ▼
   8 non-overlapping 8 × 8 patches → linear → 32-dim tokens
              │
              ▼
   MPS amplitude encoding (5 qubits per token, ≈ 425 gates/token)
              │
              ▼
   Compound-matrix quantum self-attention
   (8-qubit register, 4 heads × 30 gates = 120 angles)
              │
              ▼
   Pauli-Z expectation read-out
              │
              ▼
   2-layer MLP head + focal loss
              │
              ▼
   34 multi-class attack labels
```

---

## Hyperparameters (Default)

| Group | Parameter | Value |
|---|---|---|
| **Tokenisation** | image size | 16 × 32 |
|  | patch size | 8 × 8 |
|  | token dim | 32 |
| **Quantum encoder** | encoder qubits per token | 5 |
|  | MPS bond dimension | 2 |
| **Attention** | attention qubits | 8 |
|  | heads | 4 |
|  | RBS pyramid gates per head | 28 |
|  | cross-subspace gates per head | 2 |
|  | trainable angles | 120 |
| **Sinkhorn OT** | entropic regulariser ε | 0.05 |
|  | iterations | 250 |
|  | barycentric mapping | yes |
| **Training** | optimiser | Adam |
|  | learning rate | 3 × 10⁻⁴ |
|  | batch size | 256 |
|  | epochs | 40 |
|  | focal-loss γ | 2.0 |
|  | parameter-shift gradients | yes |
| **Splits** | train / val / test | 70 / 10 / 20 |
|  | target adaptation (UDA) | 10 % of T |

Per-dataset overrides live in `configs/*.yaml`.

---

## Random Seeds

All randomness — data splitting, weight initialisation, Sinkhorn mini-batch sampling, focal-loss class weighting — is governed by a single integer seed. The paper reports mean ± std over:

```python
SEEDS = [17, 42, 71, 113, 257]
```

To reproduce any single number from the paper, pass `--seed <s>` to the corresponding script. Aggregated metrics are computed by `qsafenet.evaluation.metrics.aggregate_seeds`.

---

## Citing QSAFE-Net

```bibtex
@article{verma2026qsafenet,
  title   = {QSAFE-Net: A Quantum Self-Attention Flow Encoder Network for
             Cross-Dataset Big Data Intrusion Detection in Cloud Environments},
  author  = {Verma, Richa and Bhat, Ravindra},
  journal = {(under review)},
  year    = {2026}
}
```

---

## Licence

Released under the **MIT License**. See [LICENSE](LICENSE) for details.

The benchmark datasets retain their original licences and **are not redistributed** in this repository. Users must obtain the raw archives from the official sources listed above.

---

## Contact

For questions or issues:

- Open an issue on [GitHub](https://github.com/<author-username>/QSAFE-Net/issues)
- Email: `richaverma107@juit.ac.in`

---

## Acknowledgements

This implementation builds on:

- **PennyLane** (Xanadu) — quantum circuit simulation and gradients
- **Qiskit Runtime** (IBM) — Heron R2 hardware access
- **PyTorch** — classical model components and autograd
- **Apache Spark** — distributed data pipeline
- **POT** (Python Optimal Transport) — Sinkhorn algorithm

We gratefully acknowledge IBM Quantum for access to the Heron R2 backend used in the hardware validation experiments.
