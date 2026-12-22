# Vesper — Cliff Notes

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/9Mirrors-Lab/vesper/blob/main/Vesper.ipynb)

Runs **Uncensored Qwen4-35B (`UD-Q3_K_XL`, 16k context)** on a Google Colab **L4 (24 GB)** GPU and bridges it privately to your Mac at `http://localhost:1234/v1` via **LM Link**.

---

## Compute Power & Machine Specs

Vesper offloads a **30.88 GB, 35-billion-parameter** uncensored Mixture-of-Experts model onto datacenter **Ada Lovelace CUDA** silicon while leaving your local 16 GB `M4-Mac-Mini` completely free (0 GB local VRAM/RAM consumed):

| Spec | Colab L4 Node (`colab-l4`) | Why It Matters |
| --- | --- | --- |
| **GPU Architecture** | **NVIDIA L4** (Ada Lovelace `AD104`, CUDA 13.0) | Datacenter inference card built for low-latency Tensor/CUDA workloads |
| **CUDA & Tensor Cores** | **7,424 CUDA Cores** · **240 4th-Gen Tensor Cores** | Full `--gpu max` layer offload with hardware matrix acceleration |
| **Peak Compute** | **121 TFLOPS** FP16/BF16 *(242 TFLOPS sparse)* · **242.5 TFLOPS** FP8 *(485 sparse)* | Heavy prompt-ingestion (prefill) throughput across `16,384` context |
| **VRAM & Bandwidth** | **24 GB GDDR6 ECC** (`22.5 GiB` usable) @ **300 GB/s** | Holds the **18.03 GiB** primary MoE shard + 16k KV cache (`18.1 GiB` used, **~4 GiB free headroom**) |
| **System RAM & Disk** | **52 GiB Host RAM** · **236 GiB Disk** · **~330 MiB/s (`2.7 Gbps`)** pipe | Pulls all `28.76 GiB` in ~90s and memory-maps the **10.73 GiB** n-gram shard effortlessly |
| **35B Brains @ 3B CUDA Speed** | **`Qwen4-35B-A3B` (`UD-Q3_K_XL` Heretic v3)** | **35B total parameters**, but only **3B active (`A3B`) per token**—35B-class reasoning at small-model CUDA token speed |

---

## Known LM Link Devices (`lms link status`)

| Device / Entry | Runtime | Identifier | Expected State |
| --- | --- | --- | --- |
| `This device: M4-Mac-Mini` | **Bionic GUI** (local Mac active daemon) | *(active local host)* | `Online` while Bionic is open |
| `M4-Mac-Mini` | **Headless `llmster`** (local CLI daemon) | `185aab6d59d144072306ac3c2ed30894` | `disconnected` when Bionic owns LM Link |
| `colab-l4` | **Google Colab L4 GPU** (remote VM) | `f989f756915f1ead57c3fd93ad5d7141` *(rotates per new VM)* | `connected` when running · `disconnected` when shut down |

---

## 1. Start It Up

1. Click **[Open in Colab](https://colab.research.google.com/github/9Mirrors-Lab/vesper/blob/main/Vesper.ipynb)** *(pre-selects the **L4 GPU** runtime — or run `vesper open`)*.
2. In Colab, click **Runtime → Run all** (`Cmd+F9`).
3. When **Cell 3** prints a `https://lmstudio.ai/pairing?code=...` link, click it once to pair the new Colab VM (`colab-l4`). Cells 4 & 5 will finish downloading/loading the 35B model and start the 5s live monitor automatically.
4. On your Mac, verify it's connected *(or run `vesper up` first if your Mac rebooted)*:
   ```bash
   lms link status
   lms ps
   ```

---

## 2. Use It Locally (Bionic / Pi / OpenAI Clients)

- **In Bionic:** `qwen4-35b-a3b-uncensored-heretic-v3` (`colab-l4`) shows up automatically via LM Link as soon as Cell 4 finishes loading.
- **For Pi / `curl` / OpenAI-compatible apps (`localhost:1234`):**
  - **Base URL:** `http://localhost:1234/v1` *(run `lms server start --port 1234` or `vesper up` if not started)*
  - **Model ID:** `qwen4-35b-a3b-uncensored-heretic-v3`
  - **API Key:** `lm-studio` *(any placeholder string)*
  - **Context:** `16384`

**Quick Mac terminal commands (`vesper` CLI):**
```bash
vesper open     # open Vesper.ipynb in Google Colab (L4 GPU pre-selected)
vesper status   # check Bionic/llmster daemon, colab-l4 link, and localhost:1234
vesper up       # ensure daemon + LM Link + localhost:1234 API server are running
vesper test     # run a quick completion test against qwen4-35b
```

---

## 3. Shut It Down & Check Compute Units (Stop Billing Immediately!)

> **Warning:** Closing the browser tab does **NOT** stop Colab compute-unit billing—the L4 VM keeps running until Colab's idle timeout expires.

When you're done:
1. In Colab, click **Runtime → Disconnect and delete runtime** *(or click the top-right RAM/Disk meter → **Disconnect and delete runtime**, or uncomment & run **Cell 6** `runtime.unassign()`)*.
2. **Check Colab Resources** (top-right meter → **View resources**) to confirm billing stopped:
   ```text
   Available: 197.43 compute units (baseline recorded Dec 21, 2026)
   Usage rate: approximately 0 per hour
   ```
3. Verify from your Mac terminal that both off-duty peers show **`disconnected`**:
   ```text
   $ lms link status
   This device: M4-Mac-Mini
   Status: Online

   Found 2 devices:

     - M4-Mac-Mini
       Status: disconnected
       Identifier: 185aab6d59d144072306ac3c2ed30894
     - colab-l4
       Status: disconnected
       Identifier: f989f756915f1ead57c3fd93ad5d7141
   ```
