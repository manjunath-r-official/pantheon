# ⚡ PANTHEON v2
### Universal Parallel Decision Intelligence

> *5 specialist AI agents run simultaneously on AMD GPUs, debate any complex question, and synthesize a verdict no single model could produce.*

Built for the **TCS × AMD AI Hackathon** — demonstrating full-stack utilization of ROCm, vLLM, and AMD GPU parallel compute.

---

## 🎯 The Core Idea

Most AI tools give you **one model's opinion**. PANTHEON assembles **5 specialist agents** tailored to your domain, fires them all **simultaneously** on AMD GPUs, lets them debate, and delivers a synthesized verdict with a confidence score and dissent map.

You just ask. PANTHEON figures out everything else.

```
Your Question
      │
      ▼
  🧭 NAVIGATOR  ← detects domain automatically
      │
      ├──→ Specialist Agent 1  ┐
      ├──→ Specialist Agent 2  │  All 5 fire SIMULTANEOUSLY
      ├──→ Specialist Agent 3  ├─ on AMD GPU via vLLM
      ├──→ Specialist Agent 4  │
      └──→ Specialist Agent 5  ┘
                │
                ▼
           ⚡ ZEUS  ← synthesizes final verdict
                │
                ▼
        Dashboard Output
```

---

## 🌍 Supported Domains (Auto-Detected)

| Domain | Trigger keywords | 5 Specialist Agents |
|--------|-----------------|---------------------|
| 🏢 **Enterprise** | business, expand, acquire, hire | Hermes · Athena · Ares · Apollo · Cronus |
| 🏥 **Healthcare** | symptoms, diagnosis, treatment | Hippocrates · Cardio · Pharma · Psyche · Ethos |
| ⚖️ **Legal** | lawsuit, contract, rights, compliance | Justinian · Lex · Regulus · Negotia · Reputa |
| 📈 **Finance** | stock, invest, buy, portfolio | Fundamenta · Technica · Macro · Sentiment · Riskman |
| 💻 **Technology** | build, architecture, stack, system | Archon · Sentry · Produx · Devops · Futura |
| 🎓 **Career** | job, salary, career switch, MBA | Mentor · Wallet · Industria · Psycholog · Networka |
| 🚀 **Startup** | product idea, fundraise, PMF | Investor · Growtha · Prodfit · Competa · Executor |

---

## ⚡ AMD Platform Utilization

| AMD Feature | How PANTHEON Uses It |
|-------------|----------------------|
| **ROCm 7.2** | All PyTorch and GPU operations |
| **vLLM** | AWQ 4-bit quantized serving, continuous batching of all 5 concurrent agent requests |
| **asyncio.gather** | True parallel dispatch — 5 agents hit GPU simultaneously |
| **rocm-smi** | Live GPU utilization sampled every 0.5s, visualized in dashboard |
| **max-num-seqs 16** | vLLM handles all parallel inference streams without queuing |

---

## 🚀 Quick Start

### Prerequisites
- AMD GPU Jupyter instance (ROCm + vLLM pre-installed)
- Python 3.10+

### Setup

```bash
# 1. Clone the repo
git clone https://github.com/manjunath-r-official/pantheon.git
cd pantheon

# 2. Install dependencies
pip install aiohttp matplotlib numpy

# 3. Start vLLM server
python -m vllm.entrypoints.openai.api_server \
  --model Qwen/Qwen2.5-7B-Instruct-AWQ \
  --quantization awq \
  --dtype float16 \
  --max-model-len 4096 \
  --gpu-memory-utilization 0.85 \
  --max-num-seqs 16 \
  --port 8000

# 4. Open and run the notebook
jupyter notebook pantheon_v2.ipynb
```

---

## 📁 Project Structure

```
pantheon/
├── pantheon_v2.ipynb          # Main Jupyter notebook — run this
├── agents/
│   └── domain_registry.py     # 7 domains × 5 agents = 35 specialist personas + ZEUS
├── engine/
│   ├── pantheon_engine.py     # Navigator + parallel dispatch + synthesis
│   └── gpu_monitor.py         # Live AMD rocm-smi monitoring
├── dashboard/
│   └── visualizer.py          # Full matplotlib dashboard
└── README.md
```

---

## 📊 Dashboard Output

Every query produces a 6-panel visual dashboard:

- **Verdict Heatmap** — all 5 agent verdicts + ZEUS final verdict at a glance
- **Confidence Radar** — how certain each agent is
- **Latency Chart** — per-agent response time (parallel = wall time ≈ slowest single agent)
- **GPU Timeline** — live AMD GPU utilization spike during inference
- **Dissent Map** — where agents agreed vs disagreed
- **ZEUS Executive Summary** — board-ready recommendation

---

## 🎬 Demo Queries

```python
# Enterprise
"Should TCS open a 5000-seat delivery center in Coimbatore for ₹800 crore?"

# Healthcare
"45-year-old male, diabetic, chest tightness for 2 weeks. Should I be worried?"

# Career
"Should I leave TCS for a pre-Series A startup offering ₹22 LPA + 0.2% equity?"
```

---

## 🏗️ Tech Stack

- **AMD ROCm 7.2** — GPU compute
- **vLLM 0.17.1** — High-throughput quantized inference
- **Qwen2.5-7B-Instruct-AWQ** — 4-bit quantized LLM
- **asyncio** — True parallel agent dispatch
- **aiohttp** — Async HTTP to vLLM API
- **matplotlib** — Dashboard visualization
- **rocm-smi** — Live GPU metrics

---

## 💡 One-Line Pitch

> *"PANTHEON assembles the right expert team for any decision, runs them in parallel on AMD GPUs, and synthesizes a verdict in seconds — something impossible without AMD's parallel compute stack."*

---

## 👤 Author

**Manjunath R** — Java Backend Engineer & AI Hackathon Builder, Bangalore
GitHub: [@manjunath-r-official](https://github.com/manjunath-r-official)

Built at TCS × AMD AI Hackathon using AMD's GPU-Powered Jupyter (ROCm + vLLM)
