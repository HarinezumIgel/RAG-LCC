<!-- markdownlint-disable MD033 -->
# 🚀 RAG‑LCC — Installation & First Run

← Back to [README](README.md) · See also: [CONFIGURATION_REFERENCE.md](CONFIGURATION_REFERENCE.md) · [HANDS_ON_TOUR.md](HANDS_ON_TOUR.md)

This guide helps you set up RAG-LCC, an **experimental lab environment**.

> **Recommended path:** Use `python ./src/Scripts/Setup.py`.
> The setup script  guides the operator through installation, consent steps,
> runtime configuration, and final hash updates. The sections below remain as
> reference material and for manual/deep-dive workflows.

## 🧭 0. Guided setup first

After cloning and activating your environment, start with:

```bash
python ./src/Scripts/Setup.py
```

The script guides you through:

- **Preamble:** Install the `cryptography` module (required for signature verification)
- **Preamble:** File signature verification
- **Step 1:** Install system packages (tesseract-ocr) with license consent flow
- **Preamble:** Show Python dependency licenses from 3rdPartyLicenses/Licenses.txt and require explicit consent
- **Step 2:** Install Python dependencies from requirements/requirements_final.txt
- **Step 3:** Review and optionally edit the installed files directly in src/Configuration/
- **Step 4:** Download NLTK stopwords and WordNet with consent flow
- **Step 5:** Optionally install Argos Translate language packages after explicit confirmation
- **Step 6:** Optionally install spaCy model packages after explicit confirmation
- **Runtime questions:** Ask for endpoint, internet-mode, and service settings (API keys masked in output)
   Detects runtime context (`docker`, `windows`, `host`) and prints context-aware networking hints.
   Requires non-empty values for endpoint `BASE_URL`, `_MODELS.ragchatservice._RAGCHATSERVICE.HOST`, and `OpenWebUI BASE_URL`.
- **Step 7:** Recalculate and write SHA-256 config hashes in Config_Global.py

Before performing an action, the script requires 3rd party license consents.

Use the other docs for detail after (or during) setup:

- [CONFIGURATION_REFERENCE.md](CONFIGURATION_REFERENCE.md) for all config keys and tuning
- [HANDS_ON_TOUR.md](HANDS_ON_TOUR.md) for guided walkthrough scenarios

Most-used configuration shortcuts:

- [Retrieval Stores & Search Modes](CONFIGURATION_REFERENCE.md#-retrieval-stores--search-modes)
- [Config_RAGChat.py — Retrieval and Response](CONFIGURATION_REFERENCE.md#-3-config_ragchatpy--retrieval-and-response)
- [Translation configuration (Argos)](CONFIGURATION_REFERENCE.md#-translation-configuration-argos)
- [Web Search — Admin Knobs](CONFIGURATION_REFERENCE.md#-web-search--admin-knobs)

## 📋 Prerequisites

- **Python 3.14.8** (current RAG-LCC runtime; minimum 3.10)
- Memory and disk resources appropriate for the example models
- Optional GPU for faster inference (see [GPU Setup](#-gpu-setup) below)
- Optional: Visual Studio Code (used during development)
- Tested and developed on Windows 11

## ✅ Pre-install Checklist

Complete these steps before running any install command.

### ⚖️ 1. Review third-party licenses

Inspect `./3rdPartyLicenses` and obtain any required approvals before installing dependencies.

## 🛠️ Installation

### 📋 Install Prerequisites

- [Visual Studio Code](https://code.visualstudio.com/)

⚠️ **Note:** `Setup.py` can run on both Windows and Unix-based systems, either inside a Docker container or directly within a host `.venv` environment. The prerequisites listed below are required **only for Docker-based installations**.

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- VS Code extension: [Dev Containers](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers)

## 🤖 Install Ollama (manual/reference)

RAG-LCC supports local LLMs via Ollama. Install Ollama from: <https://ollama.com>
Ollama is licensed under the [MIT License](https://github.com/ollama/ollama/blob/main/LICENSE).

## 📥 Install the models in Ollama

Pull the models referenced in your configuration (example). By downloading and using these models, you are bound by the model owner's license terms.

```shell
ollama pull mistral:7b
ollama pull llama3.1:8b
ollama pull llama-guard3:8b
```

## 🔀 Optional: use vLLM instead of Ollama

RAG-LCC supports both `ollama` and `vllm` backends for inference.

```shell
pip install vllm
python -m vllm.entrypoints.openai.api_server --model mistralai/Mistral-7B-v0.1
```

Then set endpoint config in `src/Configuration/Config_Models.py`:

- `_ACTIVE_ENDPOINT = "vllm"`
- `_MODELS["vllm"]["_VLLM"]["CONNECTION"]` to your HTTP and HTTPS server
  URLs and TLS settings

For HTTPS, configure certificate verification and a trusted project-local CA
bundle as described in [TLS and server certificates](CONFIGURATION_REFERENCE.md#tls-and-server-certificates).

And ensure selected models are available for the active endpoint:

- `_ACTIVE_LLM` (RAG inference)
- `_ACTIVE_LLM_CHK` (prompt/compliance checks)

If you changed model config values, recalculate hashes:

```shell
python ./src/Scripts/RecalcConfigHashes.py
```

## 🌐 Install Open WebUI (Optional)

[Open WebUI](https://docs.openwebui.com/) is a feature-rich, self-hosted web interface for LLMs that provides a ChatGPT-like experience in your browser. When connected to RAG-LCC's `RAGChatService.py` REST API, it serves as a user-friendly chat interface that allows you to:

- Query your RAG-LCC document collections through a modern web UI
- Adjust retrieval parameters via the Controls sidebar (search mode, filters, KeyBERT settings)
- View algorithm results and ensemble scores (when `SHOW_CLI_LIKE_ALGO_RESULTS` is enabled)
- Maintain conversation history across sessions
- Access highlighted PDF documents through the `/marked` endpoint (when enabled)

The simplest installation method is via Python pip:

```shell
pip install open-webui
```

Then start it with:

```shell
open-webui serve
```

Open WebUI will be available at <http://localhost:8080>.
Point its **OpenAI API** connection to the `RAGChatService` endpoint (`http://localhost:11435/v1`, see [Config_RAGChatService.py — HTTP Listener for OpenWebUI](#-config_ragchatservicepy--http-listener-for-openwebui) for endpoint definition).

- Documentation: <https://docs.openwebui.com/>
- GitHub: <https://github.com/open-webui/open-webui>
- License: **Open WebUI License** — see <https://github.com/open-webui/open-webui/blob/main/LICENSE> (includes a branding-preservation clause; prior contributions retain their original licenses — see `LICENSE_HISTORY`).

## 🚀 Performance Optimization: HF Transfer (xet Protocol)

For faster HuggingFace model downloads, enable high performance transfer with Xet:

```bash
export HF_XET_HIGH_PERFORMANCE=1  # Linux/macOS
set HF_XET_HIGH_PERFORMANCE=1     # Windows CMD
$env:HF_XET_HIGH_PERFORMANCE="1"  # Windows PowerShell
```

This requires the `xet` package to be installed. The environment variable is automatically enabled in deployed environments via `Config_Internet_Env.py`.

**Benefits:**

- Significantly faster downloads for large models
- Uses the xet protocol for optimized data transfer
- Particularly useful for models with multiple files (e.g., sharded checkpoints)

> **Note:** This is automatically configured during deployment. For manual installations, set the environment variable before pulling models.

## 📦 2. Clone and Setup

> **Important:** RAG-LCC must be installed in its own dedicated directory. Do not clone it into an existing project folder or a shared location. The application uses its installation directory as a trust boundary — file and directory deletions (e.g. ChromaDB collection removal) are restricted to paths inside the project root. Placing RAG-LCC inside another project's tree may cause unintended interactions.

```bash
# Clone repository (replace with your repository URL)
git clone https://github.com/HarinezumIgel/RAG-LCC.git
cd RAG-LCC
```

After cloning, choose one of the following deployment paths.

2. **Open in container:**
   - Open the `RAG-LCC` folder in VS Code
   - Press `F1` (or `Ctrl+Shift+P` / `Cmd+Shift+P`)
   - Select **"Dev Containers: Reopen in Container"**
   - VS Code will build the container and reopen the workspace inside it

### 🐳 Option A: Docker deployment (supported)

Docker-based deployment is supported via the repository's container definition.

#### Recommended: VS Code Dev Containers

The easiest way to work with the containerized environment is using VS Code:

3. **Inside the container:**
   - Open a terminal in VS Code (`` Ctrl+` `` or **Terminal → New Terminal**)

```bash
   # Create and activate a virtual environment
   python -m venv .venv
   source .venv/bin/activate
   - Run the guided setup script:
      # Create and activate a virtual environment
   python ./src/Scripts/Setup.py
```

> **Note:** The container includes a `.venv` virtual environment. In case it is missing, the script will create a `.venv`.

### 🧰 Option B: Host virtual-environment deployment

```bash
   # Create and activate a virtual environment
   python -m venv .venv
   # Unix
   source .venv/bin/activate
   # Windows PowerShell
   .venv/Scripts/Activate.ps1
   # Then continue with the guided setup script:
   python ./src/Scripts/Setup.py
```

#### Alternative: Manual docker container setup commands

For advanced users who prefer manual container management:

```bash
# Build image
docker build -f .devcontainer/Dockerfile -t rag-lcc:latest .

# Run container (CPU mode)
# Note: A port (default 11435 is will be opened.
# The port will be served if RAGChatService.py is stared. Requires
# SERVE_OPENWEBUI_CHAT="1"
docker run --rm -it -p 11435:11435 rag-lcc:latest bash

# Optional: try GPU passthrough (only if your Docker/NVIDIA setup supports it)
docker run --rm -it --gpus all -p 11435:11435 rag-lcc:latest bash
```

> **Tip — HF model cache:** Mount the host Hugging Face cache into the container to avoid re-downloading models on every restart:
>
> ```bash
> # Linux / macOS host
> docker run --rm -it -p 11435:11435 \
>   -v "$HOME/.cache/huggingface:/home/vscode/.cache/huggingface" \
>   rag-lcc:latest bash
>
> # Windows host (PowerShell)
> docker run --rm -it -p 11435:11435 `
>   -v "${env:USERPROFILE}/.cache/huggingface:/home/vscode/.cache/huggingface" `
>   rag-lcc:latest bash
> ```
>
> With VS Code Dev Containers, add a volume mount to `.devcontainer/devcontainer.json`:
>
> ```json
> "mounts": [
>   "source=${localEnv:USERPROFILE}/.cache/huggingface,target=/home/vscode/.cache/huggingface,type=bind,consistency=cached"
> ]
> ```
>
> The environment variable `HF_HOME` can be set to a custom path if your cache lives elsewhere.

Inside the container, continue with the guided setup script:

```bash
python ./src/Scripts/Setup.py
```

## Explanation to the steps performed in `Setup.py`

`Setup.py` now adapts endpoint/listener guidance to where it runs (`docker`, `windows`, `host`) and requires explicit non-empty values for critical network fields.

> **⚠️ Specify where Ollama/vLLM and Open WebUI are running:** During setup, you will be asked to enter the BASE_URL where your LLM backend (Ollama or vLLM) and Open WebUI (optional) are listening. This is critical for connectivity. Common scenarios:
>
> - **No Docker: Backends on same machine as RAG-LCC:**
>   - Ollama:     `http://localhost:11434/api/generate`
>   - vLLM:       `http://localhost:4000/v1/chat/completions`
>   - Open WebUI: `http://localhost:8080`
> - **RAG-LCC in Docker, backends on host:**
>   - Ollama:     `http://host.docker.internal:11434/api/generate`
>   - vLLM:       `http://host.docker.internal:4000/v1/chat/completions`
>   - Open WebUI: `http://host.docker.internal:8080`
> - **Docker or no Docker: Backends on different machine than RAG-LCC:**
>   - Ollama:     `http://<your host>:11434/api/generate`
>   - vLLM:       `http://<your host>:4000/v1/chat/completions`
>   - Open WebUI: `http://<your host>:8080`
>
> **Container → Host connectivity is NOT blocked by default.** TCP access from container to host works natively. The key is using the correct hostname:
>
> - `localhost` inside a container refers to the container itself, not the host
> - Use `host.docker.internal` (Docker Desktop) or `172.17.0.1` (Linux) to reach the host
>
> **Test connectivity before setup** (run from inside the container):
>
> ```bash
> Unix:
> `curl` -v <one of above URLs>
> Windows:
> `Invoke-WebRequest` <one of above URLs>
> ```
>
> If curl succeeds and returns JSON with your models, connectivity is working - just use that URL in the setup script.
>
[!IMPORTANT]
> If RAG-LCC can't connect to the LLM provider or Open WebUI (optional), it tries a 6-step fallback procedure described in [the endpoint fallback mechanism](ARCHITECTURE.md#-endpoint-fallback-mechanism).
>
> **GPU note:** GPU support may not be available inside your Docker container, depending on host drivers, runtime, and container toolkit configuration. If GPU is not available in the container, use the host virtual-environment installation path below.
>
> **RAGChatService port forwarding:** Default forwarding for port `11435` is defined in `.devcontainer/devcontainer.json` and is required for `RAGChatService` when used from host-side clients.
> If you change `_MODELS.ragchatservice._RAGCHATSERVICE.PORT` from `11435`, you must update `.devcontainer/devcontainer.json` (`forwardPorts`/`portsAttributes`), then recreate/rebuild and reopen the container, and run `Setup.py` again.

``` json
  "forwardPorts": [
    11435
  ],
```
>
> - In Docker set `_MODELS.ragchatservice._RAGCHATSERVICE.HOST` to `"0.0.0.0"` to listen on all container interfaces
> - OpenWebUI running on your host machine can connect to `http://localhost:<configured-port>`
> - OpenWebUI on another machine can connect to `http://<your-host-ip>:<configured-port>`

### 📁 Directory structure (quick orientation)

Core folders used by setup and runtime:

- `src/` - application and framework source code
- `src/Configuration/` - all `Config_*.py` files
- `TestDocs/` - sample documents for `RAGLoad` and `DocClassify`
- `chromadb/` - Chroma/BM25/graph persistent stores
- `logs/` - runtime logs (per app)
- `ModelGovernance/` - model and package consent/license metadata
- `3rdPartyLicenses/` - generated and bundled third-party license summaries
- `deploy/` - deployment/packaging scripts
- `tests/` - automated test suite

### ✅ Verify file signatures

Run the signature verification script to confirm that shipped files have not been tampered with. The public key is in `verify_sign/`.

```python
./src/Scripts/VerifySignatures.py -InputDir .
```

## 📥 3. Install Dependencies (manual/reference)

The `./requirements` folder contains `requirements_final.txt` and a list of required modules. Consult [3rdPartyLicenses](3rdPartyLicenses/Licenses.txt) for an overview of development environment licenses.

```bash
# Install dependencies only after you have reviewed the license files
pip install -r requirements/requirements_final.txt
```

If pip reports a **dependency conflict** (`ResolutionImpossible`), the most common cause is a package pinned to an exact version whose dependencies clash with another pinned package. Open `requirements/requirements_final.txt`, find the offending pin(s) and either loosen them to a minimum range (e.g. `langchain-huggingface>=1.0.1`) or remove the line(s) entirely so pip can resolve compatible versions automatically. Then re-run the install command above.

## ⚖️ 4. Post-install license review (manual/reference)

To generate a new third-party license report based upon your **actual** `.venv` run in powershell:

```powershell
./scripts_posh/Show3rdPartyLicenses.ps1 -ProjectPath . -VenvName <your venv> -ContainingLicenseDirectoryName <directory for license summary files>
```

You may need to install pip-licenses first.

View the generated Licenses.* file, available as .md, .json, .spdx.

## 📋 Model permission requirement

Some models are distributed under licenses that require you to accept the
license terms before use (for example, Meta's Llama Community License for the
Llama LLM and Llama Guard model).
Ollama does **not** enforce a gating step, so `ollama pull` will succeed
without prior approval; however, **by downloading and using the model you are
still bound by the model owner's license terms**.

## ✅ Required: model license consent

RAG-LCC does not download LLMs. On startup `RAGLoad.py`, `RAGChat.py`, `RAGChatService.py` and `DocClassify.py` check whether the licenses belonging to the models used in `./Configuration/Config_Models.py` have been accepted.
RAG-LCC asks you whether it may temporarily allow internet access to fetch the licenses. Then you are guided through the license consent loop. The fetched licenses and operator consent are stored in `./ModelGovernance/licenses`. Operators can monitor network activity using the built-in [Socket-Level Network Tracing](#-socket-level-network-tracing).

Hugging Face models (embedder and cross-encoder) follow a separate consent-based download flow. See [Hugging Face Models (Embedder + Cross-Encoder)](#-hugging-face-models-embedder--cross-encoder) for details on when and how these models are downloaded.

## 🌍 7. Install Argos Translate

RAG-LCC supports optional local translation of banned phrases from English to the detected document language using Argos Translate.

- Argos License is here: <https://github.com/argosopentech/argos-translate?tab=MIT-1-ov-file>
- Stanza License is here: <https://github.com/stanfordnlp/stanza?tab=Apache-2.0-1-ov-file>
- To enable this feature please refer to: <https://www.argosopentech.com>

Manual install flow (without Setup.py):

```shell
# 1) Install the Argos Translate Python module
pip install argostranslate

# 2) Show current package status (default action)
python src/Scripts/ArgosTranslatePackages.py

# 3) Install language packages from your active config
python src/Scripts/ArgosTranslatePackages.py install

# 4) Verify installed language packages (explicit status)
python src/Scripts/ArgosTranslatePackages.py status
```

Calling `python src/Scripts/ArgosTranslatePackages.py` without arguments shows status.

**Important:** Argos package install and license consent are script-managed.
Run `python src/Scripts/ArgosTranslatePackages.py install` to install the
active language pairs and record consent metadata. At runtime, compliance
checks validate this metadata and stop startup when it is missing or stale.

### Controlling behaviour for unsupported languages

The config key **`UNSUPPORTED_LANGUAGE_ACTION`** (in `Config_Global.py`) determines
what happens when a document’s detected language is not installed:

| Value           | Behaviour                                                                              |
|-----------------|----------------------------------------------------------------------------------------|
| `FALLBACK_EN`   | Process silently with English-only banlists                                            |
| `NOT_OK`        | *(default)* Reject the document -- write to NOT_OK CSV, skip all further processing    |

Install/remove language packages using the provided helper script:

```powershell
# Install Argos Translate language packages.
# Pair catalog is defined in Config_Languages.py _ARGOS_DEFINITIONS["ARGOS_LANGUAGES"].
# Active languages are defined in Config_Languages.py _ACTIVE_LANGUAGES.
# Packages may include model/tokenizer/vocabulary/data artifacts and
# can carry additional third-party licenses.
# The script shows what will be installed and asks for confirmation before proceeding.
python src/Scripts/ArgosTranslatePackages.py install

# Show package install status for active language pairs (default action).
python src/Scripts/ArgosTranslatePackages.py

# Remove all installed Argos Translate language packages.
# The script shows what will be removed and asks for confirmation before proceeding.
python src/Scripts/ArgosTranslatePackages.py remove
```

Enable the languages you need, see [Translation configuration (Argos)](CONFIGURATION_REFERENCE.md#-translation-configuration-argos).

For license consent details, see [Argos](#-argos).

Argos Translate itself is MIT licensed. Installed language packages may contain additional model, tokenizer, vocabulary, or data artifacts under their own licenses (see each package README). Package internals can include tokenizer models (for example under `~/.local/share/argos-translate/packages/<pkg>/stanza/`). Without the correct language packages installed, translation is skipped at runtime and non-English documents fall back to English-normalized patterns (e.g. German "Pferde" would not match the banned word "horse"). The remove command uninstalls all Argos packages and their bundled package artifacts.

The setting in ./Configuration/Config_Internet_Env.py forces local translation:

```Python
# ARGOS_MODEL_PROVIDER: Force Argos to use local package-based translation
# and avoid remote provider paths (LibreTranslate/OpenAI).
os.environ["ARGOS_MODEL_PROVIDER"] = "OPENNMT"
```

RAG-LCC does not expose ARGOS_CHUNK_TYPE as a user setting.
Sentence splitting is enforced internally via the Argos SPACY slot patched to
blingfire, which avoids xx_sent_ud_sm downloads.

> **Note:** You may see the warning `Language en package default expects mwt, which has been added` during translation. This is a harmless informational message from **Stanza** (the NLP tokenizer used internally by Argos Translate). It means the English language model expects a Multi-Word Token (MWT) processor and Stanza added it automatically. No action is required.

## 📝 8. NLTK Stopwords (Text Preprocessing)

Install NLTK:
NLTK license is here: <https://raw.githubusercontent.com/nltk/nltk/v3.10.0/LICENSE.txt>

```shell
pip install nltk
```

Status/install/remove via the helper script:

```shell
# Show installed NLTK resource status (default action)
python src/Scripts/NLTK_Stopwords_WordNet.py

# Install stopwords + WordNet with consent handling
python src/Scripts/NLTK_Stopwords_WordNet.py install

# Remove stopwords + WordNet resources
python src/Scripts/NLTK_Stopwords_WordNet.py remove
```

Calling `python src/Scripts/NLTK_Stopwords_WordNet.py` without arguments shows status.

RAG‑LCC expects the stopwords corpus to be installed by this helper script.
All app entrypoints stop with an install hint when stopwords are missing.

Adjust the shared cache root in `Configuration/Config_Global.py` if needed:

```python
# Shared cache root for Argos / NLTK / spaCy assets.
# Relative values resolve under _ABSOLUTE_PATH.
_CACHE_PATH = ".caches"
```

The NLTK stopwords directory is derived automatically from `_CACHE_PATH`
as `<cache>/nltk/corpora/stopwords`.

## 📖 8a. NLTK WordNet Synonyms (Optional — Banned‑Word Expansion)

RAG‑LCC can optionally expand the English banned‑word list with synonyms from
[WordNet](https://wordnet.princeton.edu/) before detection and translation.
This strengthens the lexical scorers (Regex, Jaccard, BM25) by giving them
more surface forms to match against, while KeyBERT (embedding‑based) is left
unchanged since it already captures semantic neighbours.

NLTK is already installed if you followed step 8 above. You only need to
download the WordNet corpus:

```python
import nltk
nltk.download("wordnet")
```

If the WordNet corpus is **not** installed, RAG‑LCC prints an orange warning
at startup and proceeds with the original (unexpanded) banned‑word list — no
functionality is lost.

> **License:** The WordNet corpus is developed and maintained by Princeton
> University. **WordNet 3.0** — Copyright © 2006 by Princeton University.
> Licensed under the [WordNet 3.0 License](https://wordnet.princeton.edu/license-and-commercial-use).
> The corpus is **not** distributed with RAG‑LCC; operators download it
> independently from NLTK's data servers and are bound by its license terms.

**Configuration** in `Configuration/Config_Global.py`:

```python
_WORDNET = {
    "ENABLED": True,             # Toggle synonym expansion on / off
    "DEPTH": 1,                  # 1 = direct synonyms only, 2 = synonyms of synonyms
    "MAX_SYNONYMS_PER_PHRASE": 1,# Cap per banned phrase to prevent list explosion
    "POS_FILTER": ["n", "v"],    # WordNet POS tags: n(oun), v(erb), a(dj), r(adv), s(at‑adj)
    "STOPLIST": ["word", "number", ...],  # Overly generic terms to suppress
}
```

| Key | Default | Description |
| ----- | ------- | ----------- |
| `ENABLED` | `True` | Master switch. Set to `False` to skip expansion entirely. |
| `DEPTH` | `1` | Synonym hop depth. `1` = direct synonyms only (recommended). `2` adds synonyms‑of‑synonyms. |
| `MAX_SYNONYMS_PER_PHRASE` | `1` | Maximum synonyms added per original banned phrase. Prevents list explosion. |
| `POS_FILTER` | `["n", "v"]` | Restrict to these WordNet parts of speech. Empty list = accept all. |
| `STOPLIST` | *(~20 generic words)* | Words excluded from expansion even if they appear as WordNet synonyms. |

## 👁️ 9. Installing OCR Support (Tesseract)

RAG‑LCC uses [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) ([Apache-2.0 License](https://github.com/tesseract-ocr/tesseract/blob/main/LICENSE)) to extract text from non plain text files. The Python wrapper [pytesseract](https://github.com/madmaze/pytesseract) is also licensed under [Apache-2.0](https://github.com/madmaze/pytesseract/blob/master/LICENSE).

> **Note:** Tesseract OCR is **not** included with or distributed by RAG‑LCC. Operators must obtain and install the Tesseract engine independently. By downloading and using Tesseract, operators are bound by its license terms.

### Installation

**Windows:**

Download and install the official installer:
<https://github.com/UB-Mannheim/tesseract/wiki> ([Apache-2.0 License](https://github.com/UB-Mannheim/tesseract/blob/main/LICENSE))

Default installation path: `C:/Program Files/Tesseract-OCR/tesseract.exe`

**Linux:**

Install via package manager:

```bash
# Debian/Ubuntu
sudo apt-get install tesseract-ocr

# Fedora/RHEL
sudo dnf install tesseract

# Arch Linux
sudo pacman -S tesseract
```

Default installation path: `/usr/bin/tesseract`

### Configuration

The framework uses an OS-aware path format in `Configuration/Config_Internet_Env.py`:

```python
# Format: "windows_path|linux_path"
os.environ.setdefault(
    "TESSERACT_PATH",
   r"C:/Program Files/Tesseract-OCR/tesseract.exe|/usr/bin/tesseract"
)
```

The system automatically selects the correct path based on the current platform. If you installed Tesseract in a custom location, update both paths accordingly:

```python
# Custom installation paths
os.environ.setdefault(
    "TESSERACT_PATH",
   r"C:/Custom/Path/tesseract.exe|/opt/tesseract/bin/tesseract"
)
```

## 🕸️ 10. Installing Graph Retrieval Support (spaCy)

RAG‑LCC uses [spaCy](https://spacy.io/) ([MIT License](https://github.com/explosion/spaCy/blob/master/LICENSE), © Explosion AI) for named-entity recognition (NER) and noun-phrase extraction when any GRAPH-enabled search mode is active (for example `GRAPH`, `VECTOR_GRAPH`, `BM25_GRAPH`, `GRAPH_REGEX`, `ALL`). The `en_core_web_sm` language model is downloaded separately and is also released under the [MIT License](https://github.com/explosion/spaCy/blob/master/LICENSE).

> **Note:** spaCy and its models are **not** bundled with RAG‑LCC. `RAGLoad` always builds all three retrieval stores (ChromaDB, BM25, and graph index) unconditionally, so spaCy **must** be installed before running `RAGLoad`. During `RAGChat`, spaCy is loaded on demand when graph/regex retrieval paths are active.

Manual install flow (without Setup.py):

```bash
# 1) Install the spaCy Python module
pip install spacy

# 2) Show current model status (default action)
python src/Scripts/SpacyLanguageModels.py

# 3) Install model packages from your active config
python src/Scripts/SpacyLanguageModels.py install

# 4) Verify installed model packages (explicit status)
python src/Scripts/SpacyLanguageModels.py status
```

Calling `python src/Scripts/SpacyLanguageModels.py` without arguments shows status.

Install model packages with the consent-aware helper script:

```bash
python src/Scripts/SpacyLanguageModels.py install
```

Direct model-by-model install is also possible when needed:

```bash
python -m spacy download en_core_web_sm
# Example for additional active language support:
# python -m spacy download de_core_news_sm
# python -m spacy download fr_core_news_sm
```

At runtime, spaCy model install/consent is script-managed.
Run `python src/Scripts/SpacyLanguageModels.py install` to install missing
configured models and record consent metadata. Compliance checks validate this
metadata and stop startup when it is missing or stale.

Configure the default and optional language-specific model package names in
`Config_Languages.py`:

- `_GRAPH_INDEX.spacy_model` and `_REGEX_INDEX.spacy_model` (default)
- `_GRAPH_INDEX.spacy_models_by_language` and `_REGEX_INDEX.spacy_models_by_language` (optional overrides by language code/name)

Entity types, BFS depth, and noise-filter thresholds are configured in the `_GRAPH_INDEX` slot in `Config_Languages.py`. See [Retrieval Stores & Search Modes](ARCHITECTURE.md#-retrieval-stores) for details.

## 🎮 GPU Setup

If your machine has an NVIDIA GPU and you want to use it for inference:

1. Install the [NVIDIA CUDA Toolkit](https://developer.nvidia.com/cuda-downloads) ([EULA](https://docs.nvidia.com/cuda/eula/index.html)) matching your GPU driver.
2. Install the CUDA-enabled PyTorch wheels **inside your virtual environment**:

   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
   ```

   Adjust the `cu121` suffix to match your installed CUDA version.
3. Set `USE_CPU = False` and `EMBEDDER_BITS = 16` or `EMBEDDER_BITS = 32` in your configuration.

> **Note:** The NVIDIA CUDA Toolkit is **not** included with or distributed by RAG‑LCC. Operators must obtain and install it independently. By downloading and using the CUDA Toolkit, operators accept NVIDIA's [EULA](https://docs.nvidia.com/cuda/eula/index.html). PyTorch is licensed under the [BSD-style license](https://github.com/pytorch/pytorch/blob/main/LICENSE).

If `USE_CPU` is `False` but no functional GPU is detected (possible drivers/runtime not installed in the venv), the application will automatically fall back to CPU with 32-bit precision and display a warning.

## 👀 Review the installed config files

Please read `src/Configuration/Config_Models.py` before enabling internet access or accepting model licenses.

## 📋 Configure the installed files

Configuration files are shipped directly in `src/Configuration/`, which is
the configuration source rather than a copy of a separate template directory.
Setup offers pager and editor review of these files before applying runtime
settings. Editor changes are made in place and kept.

Use `--no-config-review` to skip this review step. The legacy
`--no-examples-copy` option is an alias for skipping review; it no longer
controls a copy operation.

Review `Config_Banned_Detection.py`, `Config_Banned_Content.py`,
`Config_Banned_Prompts.py`, `Config_Load_Retrievers.py`, `Config_Load_Chunkers.py`,
`Config_Models.py`, `Config_WebSearch.py`, and `Config_Internet_Env.py` in that
directory and configure the settings according to your needs.

## 🧪 11. Run the tests

Note: Running the tests will take some time.

`pytest` is listed in `tests/requirements-dev.txt`. Install it once if needed:

```bash
pip install pytest
```

**Activate the virtual environment first**, then run from the project root:

```powershell
# PowerShell (Windows)
python -m pytest tests -q --tb=short
```

```bash
# Bash / Linux / macOS
python -m pytest tests -q --tb=short
```

Without an activated venv, use the interpreter directly:

```powershell
# PowerShell — no activated venv
.venv/Scripts/python.exe -m pytest tests -q --tb=short *>&1 | Out-String
```

```bash
# Bash — no activated venv
.venv/bin/python -m pytest tests -q --tb=short
```

Alternatively, use the bundled runner (picks up `sys.executable` automatically):

```bash
python tests/RunTests.py           # all tests, quiet
python tests/RunTests.py -v        # verbose
python tests/RunTests.py -k name   # filter by test name
```

## ⚙️ 12. Adjust Configuration

## 🤖 LLM, Embedder and Cross Encoder

For details on how model implementations are selected, see [Model Implementation Selectors in ARCHITECTURE.md](ARCHITECTURE.md#-model-implementation-selectors).

## 🔌 Define Ollama endpoint

The Ollama endpoint, streaming mode, and central GPU switch are defined inside the
`_MODELS["ollama"]["_OLLAMA"]` dictionary in `Config_Models.py`:

```python
"ollama": {
    "_OLLAMA": {
    "BASE_URL": "http://127.0.0.1:11434/api/generate",
        "STREAMING_REQ": False,
        "OLLAMA_USES_GPU": True,
        ...
    },
},
```

`OLLAMA_USES_GPU` applies to **all** Ollama LLM calls: `False` forces CPU-only
inference (`num_gpu=0` on every call); `True` lets Ollama decide. vLLM ignores
it — its GPU use is fixed by the server deployment.

## 🔌 Define vLLM endpoint

The vLLM endpoint and streaming mode are defined inside the
`_MODELS["vllm"]["_VLLM"]` dictionary in `Config_Models.py`:

```python
"vllm": {
    "_VLLM": {
        "PROVIDER": "vllm",
        "FRIENDLY_NAME": "vLLM OpenAI-compatible Provider",
        "BASE_URL": "http://localhost:4000/v1/chat/completions",
        "API_KEY": "",
        "STREAMING_REQ": False,
        ...
    },
},
```

### 🌐 Specifying where endpoints (Ollam/vLLM and Open WebUI) are running

During setup, you will be prompted for the OpenWebUI BASE_URL. This is used by the Informer to verify OpenWebUI is reachable at startup. **Enter the actual URL where OpenWebUI is accessible from RAGChatService:**

RAG-LCC automatically tries up to **6 fallback candidates** when a configured endpoint is unavailable (configured host, localhost, 127.0.0.1, host.docker.internal with configured port, plus localhost and host.docker.internal with the default port if it differs from the configured port). See [ARCHITECTURE.md § Endpoint Fallback Mechanism](ARCHITECTURE.md#-endpoint-fallback-mechanism) for the complete probe sequence and behavior.

**Note:** The OpenWebUI URL is bidirectional:

- **RAGChatService → OpenWebUI:** RAGChatService checks if OpenWebUI is reachable (uses `_MODELS.openwebui._OPENWEBUI.BASE_URL`)
- **OpenWebUI → RAGChatService:** OpenWebUI connects to RAGChatService (uses `_MODELS.ragchatservice._RAGCHATSERVICE.HOST` and `_MODELS.ragchatservice._RAGCHATSERVICE.PORT`)
- **Browser → `/marked` endpoint:** For in-memory document serving, the browser fetches from RAGChatService's `/marked` endpoint (same host:port as the RAGChatService API)

**Container → Host connectivity:** TCP access from Docker container to host is **not blocked by default**—it works natively. The issue is hostname resolution: `localhost` inside a container refers to the container itself, not the host. Use `host.docker.internal` (Docker Desktop) or `172.17.0.1` (Linux bridge gateway) to reach the host.

After setup, if you need to change the endpoint, edit `Config_Models.py` and recalculate hashes:

```shell
python ./src/Scripts/RecalcConfigHashes.py
```

## 🌐 Config_RAGChatService.py — HTTP Listener for OpenWebUI

`RAGChatService` exposes `RAGChat` over an OpenAI-compatible REST API
(`POST /v1/chat/completions`).
Its configuration file `Config_RAGChatService.py` **re-exports the entire
`Config_RAGChat.py`** — every retrieval strategy, prompt template, KeyBERT
setting, and history parameter is inherited as-is. Only the following
settings are added specifically for the HTTP listener:

| Key | Default used in this repository | Purpose |
| --- | --- | --- |
| `OPENWEBUI_THREAD_POOL_WORKERS` | `2` | `ThreadPoolExecutor` max workers for `chatter.run()`. |
| `SHOW_CLI_LIKE_ALGO_RESULTS` | `True` | When enabled, filter chain algo results (depth/breadth table and ensemble summary) are appended to the LLM answer in Markdown format, mirroring the terminal output of the CLI version. |
| `SERVE_RAGCHATSERVICE_GROUNDED_DOCS` (env var) | `"0"` in Setup/deployment; `"1"` in development | Master switch in `Config_Internet_Env.py` for the `/marked` in-memory document endpoint on the existing service port. Complete capability URLs grant access without `/v1/` Bearer authentication. |
| `_SERVE_DOCS` | see `Config_RAGChatService.py` | Runtime controls for marked-document serving (`ttl_seconds`, `max_total_mb`, `single_use`, `public_base_url`, `cors_origins`). See [in-memory document-server risks](SECURITY.md#in-memory-document-servers-risks-and-safe-operation) before enabling. |

The independent `SERVE_RAGCHAT_GROUNDED_DOCS` switch controls the standalone
RAGChat CLI's loopback-only HTML listener, default port `11436`, configured by
`_LOCAL_SERVE_DOCS` in `Config_RAGChat.py`. Setup defaults it to `"0"` and deployment
disables it, but the development configuration enables it. Both document servers
can disclose sensitive source content to anyone who can reach them and has a
complete link. Proxying/forwarding can expose even a loopback-only listener;
review the [security guidance](SECURITY.md#in-memory-document-servers-risks-and-safe-operation).

**RAGChatService Listener Configuration:**

The listener host, port, and API key are configured in `Config_Models.py` under `_MODELS.ragchatservice._RAGCHATSERVICE`:

| Key | Default | Purpose |
| --- | --- | --- |
| `HOST` | `"127.0.0.1"` | Bind address for the uvicorn server. **Configurable during setup** with the actual hostname/IP where RAGChatService should listen. |
| `PORT` | `11435` | Port for the uvicorn server. **Configurable during setup** to avoid port conflicts. |
| `API_KEY` | `""` | Shared secret for Bearer token authentication. Must match the API key configured in OpenWebUI. |

> **VS Code Dev Containers:** `.devcontainer/devcontainer.json` forwards `11435`
> (RAGChatService) and `11436` (CLI HTML links). VS Code forwarding can reach
> container-loopback listeners; a `0.0.0.0` bind is not required for that mode.
> Setup does not automatically rewrite forwarding for custom ports: update
> `forwardPorts` and `portsAttributes` and rebuild/reopen the container, or forward
> the same local port manually. Keep host-side forwarding local/private.

### SSL/TLS for remote RAGChatService access

`RAGChatService` starts Uvicorn directly and does not currently provide an
SSL key/certificate option. Its built-in listener is plain HTTP. Do not publish
`HOST="0.0.0.0"` directly to an untrusted network or expose port `11435`
without a TLS-terminating reverse proxy.

For browser or OpenWebUI access over HTTPS:

1. Keep RAGChatService bound to loopback or a private/container network.
2. Put an HTTPS reverse proxy such as Caddy, nginx, or Traefik in front of it.
3. Configure the proxy with a trusted TLS certificate for the public hostname.
4. Forward `/v1/*` and `/marked/*` to `http://127.0.0.1:11435` (or the
   appropriate private/container address).
5. Connect OpenWebUI using the public `https://` API base URL and keep the
   RAGChatService API key set to a strong secret.
6. Set `_SERVE_DOCS.public_base_url` to the public HTTPS origin that browsers
   can reach, for example `https://rag.example.com`. This only affects printed
   document links; it does not enable TLS or authentication.
7. Restrict proxy access to `/marked/*` and `/v1/*` as required, because the
   `/marked` capability URLs are credentials and `/v1/` API authentication does
   not protect them. Redact document paths and query strings from proxy logs.

The proxy may then be configured as in this simplified Caddy example:

```caddy
rag.example.com {
    reverse_proxy 127.0.0.1:11435
}
```

Keep the listener-to-proxy connection private. If proxying to RAGChatService
from another host or an untrusted network, add an authenticated and encrypted
network path. TLS termination does not replace network firewall rules or the
RAGChatService API key.

This inbound listener guidance is separate from provider-side HTTPS:
`CONNECTION.USE_TLS` in `Config_Models.py` controls calls RAG-LCC makes to
Ollama or vLLM. Configure that certificate verification with the
[TLS and server certificates](CONFIGURATION_REFERENCE.md#tls-and-server-certificates)
reference. Use both protections when RAG-LCC is remote from clients and model
providers.

When configuring where RAGChatService listens, set the appropriate hostname or IP address based on your deployment:

| Scenario | Use as `HOST` |
| --- | --- |
| **RAGChatService on host, OpenWebUI on same machine** | `localhost` or `127.0.0.1` |
| **RAGChatService in a VS Code Dev Container, with port forwarding** | `127.0.0.1`; keep forwarding local/private |
| **RAGChatService in Docker with standard published ports** | A specific container IP or `0.0.0.0`; restrict host-side publishing, e.g. `-p 127.0.0.1:11435:11435` |
| **OpenWebUI/browser on another machine** | Prefer `127.0.0.1` behind a controlled tunnel or HTTPS reverse proxy that also protects `/marked` |

`host.docker.internal` and bridge-gateway addresses are connection destinations
for clients inside Docker, not generally valid bind addresses inside a container.
Bind only to an address owned by the machine/container running RAGChatService.
The service defaults to loopback but currently does not enforce that restriction.
Changing `public_base_url` alone changes neither binding nor access control.

`_FRIENDLY_NAME` is set to `"RAGChatService"` so that compliance lookups
resolve to the correct detection profile in `Config_Banned_Detection.py`.

The chat prompt (`_PROMPT_CHAT`) is overridden with an OpenWebUI-specific
variant that instructs the LLM to suggest adjusting retrieval parameters
(available in the OpenWebUI Controls sidebar) when context is insufficient.

When `SHOW_CLI_LIKE_ALGO_RESULTS` is `True` (default), the filter chain
algo results — including the per-algorithm depth/breadth table and the
ensemble summary — are appended to the LLM answer in Markdown format.
This mirrors the diagnostic output normally shown in the RAGChat terminal,
making it visible directly inside the OpenWebUI chat window. Set to `False`
to return only the LLM answer.

> **Limitations.** `RAGChatService` deliberately exposes only a narrow
> subset of the OpenAI REST surface — tool calling, vision, audio,
> embeddings, image generation, file uploads, structured outputs, and the
> OpenWebUI Knowledge passthrough are not supported. See
> [ARCHITECTURE.md § RAGChatService — OpenAI Surface](ARCHITECTURE.md#-ragchatservice--openai-surface-intentional-restrictions-vs-known-gaps)
> for the full list and the rationale, and
> [LEGAL.md § No OpenAI / OpenWebUI Feature Parity](LEGAL.md#-no-openai--openwebui-feature-parity)
> for the disclaimer.

## 🔗 Connecting OpenWebUI to RAGChatService

> **Note:** Port `11435` is forwarded in docker. If `SERVE_OPENWEBUI_CHAT="1"` in `Configuration/Config_Internet_Env.py` requests from Open WebUI are served by `RAGChatService`.

1. **Enable the service** — set `SERVE_OPENWEBUI_CHAT` to `"1"` in
   `Configuration/Config_Internet_Env.py` (default used in this repository is `"1"`):

   ```python
   os.environ["SERVE_OPENWEBUI_CHAT"] = "1"
   ```

2. **Start RAGChatService**:

   ```powershell
   python ./src/Apps/RAGChatService.py
   ```

   The service listens on the configured host and port
   (default `127.0.0.1:11435`, configured via `_MODELS.ragchatservice._RAGCHATSERVICE.HOST` and `_MODELS.ragchatservice._RAGCHATSERVICE.PORT`)

   On first launch, `RAGChatService` runs through the same
   [Initial consent workflow](#-initial-consent-workflow) as `RAGLoad`,
   `RAGChat`, and `DocClassify` (hash confirmation and model license consent).

3. **Add the connection in OpenWebUI** — open
   `<your-openwebui-url>/admin/settings/connections` (or navigate to
   **Admin Panel → Settings → Connections**) and add a new **OpenAI API**
   connection (not under the Ollama API section below it):

   | Field | Value |
   | --- | --- |
   | URL | `http://127.0.0.1:11435/v1` |

   Click the **⚙️ gear icon** on the right-hand side of the new connection
   entry to open its detail settings. Set **API Type** to **Chat Completions**
   (RAGChatService implements `POST /v1/chat/completions`), and set **Auth** to
   **Bearer** with the **API Key** (Bearer token) configured here:

   | Field | Value |
   | --- | --- |
   | API Key | The value of `_MODELS.ragchatservice._RAGCHATSERVICE.API_KEY` (configured in `Config_Models.py`) |
   | API Type | Chat Completions |

   ![Open WebUI connection settings for RAGChatService with API Type set to Chat Completions](Documentation/Pics/OpenWebUI2RAGChatService.png)

4. **Select a collection** — after saving the connection, the Chroma DB
   collections loaded by `RAGLoad` appear as selectable models in the
   OpenWebUI model dropdown (`GET /v1/models`; only collections created with the active embedder, e.g. `Test_embedder_snowflake`). Pick a collection and
   start chatting.

5. **Disable follow-up prompt generation** — by default OpenWebUI
   automatically generates follow-up question suggestions after each
   model response. The follow-ups impose load for the LLM. So if you
   don't need the follow-ups, you should disable them in **one** of the
   following ways:

   - **Per-user (UI):** go to **Settings → Interface** and turn off
     **Follow-Up Auto-Generation** in the *Chat* section.
   - **Globally (Admin UI):** go to **Admin Panel → Settings → Interface** and turn off
     **Follow-Up Auto-Generation**.
   - **Environment variable:** set `ENABLE_FOLLOW_UP_GENERATION=False`
     before starting OpenWebUI.

   For details see the
   [Open WebUI Follow-Up Prompts documentation](https://docs.openwebui.com/features/chat-conversations/chat-features/follow-up-prompts)
   and the
   [`ENABLE_FOLLOW_UP_GENERATION` environment variable reference](https://docs.openwebui.com/reference/env-configuration#enable_follow_up_generation).

> **Note:** All `/v1/` endpoints require a valid `Authorization: Bearer <key>`
> header. The key must match `_MODELS.ragchatservice._RAGCHATSERVICE.API_KEY` in `Config_Models.py`.
> Change the default value before exposing the service beyond localhost.

## 🌍 About internet

See [Internet Access](#-internet-access) for details on how internet connectivity is configured and controlled.

## 🔑 Initial consent workflow

You will be guided through a two-step process which ensures that you:

1. Confirm changes to Config_Models.py, Config_Banned_Detection.py, Config_Banned_Content.py, Config_Banned_Prompts.py, Config_Load_Retrievers.py, Config_Load_Chunkers.py, Config_WebSearch.py, and Config_Internet_Env.py. See [Update the hashes](#-update-the-hashes).
2. Consent to the licenses belonging to the models used in Models.py, see [License consent](#-license-consent).
Both are recorded so in future runs these steps are skipped unless you make changes

## ▶️ Start RAGLoad.py

```python
./src/apps/RAGLoad.py
```

The expected configuration hashes are displayed:

## 🔒 Update the hashes

- `_CRITICAL_CONFIG_HASHES["Config_Models"] = "<new_hash>"` — update after editing `Configuration/Config_Models.py`
- `_CRITICAL_CONFIG_HASHES["Config_Banned_Detection"] = "<new_hash>"` — update after editing `Configuration/Config_Banned_Detection.py`
- `_CRITICAL_CONFIG_HASHES["Config_Banned_Content"] = "<new_hash>"` — update after editing `Configuration/Config_Banned_Content.py`
- `_CRITICAL_CONFIG_HASHES["Config_Banned_Prompts"] = "<new_hash>"` — update after editing `Configuration/Config_Banned_Prompts.py`
- `_CRITICAL_CONFIG_HASHES["Config_Load_Retrievers"] = "<new_hash>"` — update after editing `Configuration/Config_Load_Retrievers.py`
- `_CRITICAL_CONFIG_HASHES["Config_Load_Chunkers"] = "<new_hash>"` — update after editing `Configuration/Config_Load_Chunkers.py`
- `_CRITICAL_CONFIG_HASHES["Config_WebSearch"] = "<new_hash>"` — update after editing `Configuration/Config_WebSearch.py`
- `_CRITICAL_CONFIG_HASHES["Config_Internet_Env"] = "<new_hash>"` — update after editing `Configuration/Config_Internet_Env.py`

After any change in these config files, the new required hash is displayed at startup of RAGLoad, RAGChat or DocClassify.

You can either copy the expected value from the startup message into
`Config_Global.py` manually, or run the helper script which recomputes all
required hashes and rewrites `_CRITICAL_CONFIG_HASHES` in `Config_Global.py` in-place:

```powershell
python src/Scripts/RecalcConfigHashes.py
```

The script prints the old and new hash for each pinned config file and updates
the matching `_CRITICAL_CONFIG_HASHES[...]` entries accordingly.

## ▶️ Start RAGLoad.py again

```python
./src/apps/RAGLoad.py
```

If you see a `RequestsDependencyWarning` see [Troubleshooting](CONFIGURATION_REFERENCE.md#-troubleshooting).

## 📝 License consent

You are asked to consent to the licenses for the models defined in `Config_Models.py`. With the default used in this repository  `LICENSE_DOWNLOAD = "0"`, RAG‑LCC prompts you with `[y/N]` on each individual license download. You can also set `LICENSE_DOWNLOAD` to `"1"` in `Config_Internet_Env.py` to skip the per-fetch prompt if this is acceptable for your environment and policies. In this case licenses will be fetched online on every run.

This step is repeated for each **active** model that the started application actually requires. Only the models selected by the `_ACTIVE_*` slots in `Config_Models.py` (`_ACTIVE_LLM`, `_ACTIVE_LLM_CHK`, `_ACTIVE_LLM_REWRITE_PROMPT`, `_ACTIVE_LLM_JUDGE`, `_ACTIVE_EMBED`, `_ACTIVE_CROSS`, `_ACTIVE_ENDPOINT`) plus the fixed service entries `_OPENWEBUI` and `_RAGCHATSERVICE` are checked. Alternative models defined in `_MODELS` but not selected are ignored. Models whose `USED_BY` list does not include the launched application are also skipped; for example, `RAGChat` does not need the OpenWebUI entry, which is used only by `RAGChatService`. `_ACTIVE_ENDPOINT` adds the provider entry `_OLLAMA` or `_VLLM`.

Once consented, license consent is re-requested only when:

- you switch an `_ACTIVE_*` slot to a model that has not been consented yet. Switching back to a model you consented to earlier (with an unchanged configuration) does not prompt again;
- the `_MODELS` entry of an active model changes, for example its `REVISION`, `BASE_URL` or prompt keys. The prompt lists the names of the changed keys, not their values. With `LICENSE_DOWNLOAD = "0"` it uses the stored license text, so no internet access is needed. Changing an inactive model never prompts;
- a local license file is missing;
- when `LICENSE_DOWNLOAD` is enabled, the remote license text or TLS certificate has changed.

Independently, any edit to `Config_Models.py` still has to be confirmed with `RecalcConfigHashes.py`, because the file is protected by `_CRITICAL_CONFIG_HASHES`.

```text
🟡 License                        mistral._LLM: missing license or metadata
🟡 License                        License consent required
Press Enter to accept as-is or type your email/ID to override: y
🔵 License                        Mistral 7B: fetching LICENSE from https://huggingface.co/datasets/choosealicense/licenses/resolve/main/markdown/apache-2.0.md
🔵 License                        >>>> Internet connection is set to 'None'
🔵 License                        >>>> Do you allow to online fetch license for  [Mistral 7B] from URL:
↳                                 https://huggingface.co/datasets/choosealicense/licenses/resolve/main/markdown/apache-2.0.md

>>>>  [y/N] y
🔵 License                        Fetching license online from: https://huggingface.co/datasets/choosealicense/licenses/resolve/main/markdown/apache-2.0.md

🔵 License                        First time online fetch: [mistral._LLM] [Mistral 7B]

=​=====================================================================
  Model License Consent  (first online fetch)
  Section: mistral._LLM  /  Mistral 7B
=​=====================================================================

Press Enter to review the license ...
```

## 🌐 Internet Access

Internet access is configured in `Configuration/Config_Internet_Env.py`.

The same file also controls **inbound HTTP serving**. Local/offline operation
does not guarantee that RAG-LCC will not bind a socket or accept requests.
The development configuration currently sets all three `SERVE_*` switches below
to `"1"`; Setup defaults them off and deployment disables them.

| Environment Variable | Configuration value | Purpose |
| --- | --- | --- |
| `LICENSE_DOWNLOAD` | `"0"` | Allow online fetch of model license files defined in `Config_Models.py`. When `"0"`, the Compliance module prompts for per-fetch consent. |
| `RAG_LCC_NW_TRACE` | `"0"` | Socket-level network tracing (debug). |
| `RAG_LCC_STACK_TRACE` | `"1"`; `"0"` in deployment | Stack traces on errors. |
| `WEB_SEARCH_MODE` | `"1"`; `"0"` in deployment | Master switch permitting web search. |
| `HF_HUB_OFFLINE` | `"0"`; `"1"` in deployment | Set to `"1"` to disable Hugging Face Hub downloads; `"0"` allows model downloads. |
| `TRANSFORMERS_OFFLINE` | `"1"` | Disable transformers library hub access when `"1"`. |
| `HF_DATASETS_OFFLINE` | `"1"` | Disable HF datasets hub access when `"1"`. |
| `HF_XET_HIGH_PERFORMANCE` | `"1"` | Faster Hugging Face downloads through Xet. |
| `HF_HUB_DISABLE_PROGRESS_BARS` | `"0"` | `"1"` hides download progress bars. |
| `ARGOS_MODEL_PROVIDER` | `"OPENNMT"` | Force Argos Translate to use local packages only. |
| `TESSERACT_PATH` | Windows and Linux default paths | OCR executable, as `windows_path\|linux_path`. |
| `TOKENIZERS_PARALLELISM` | `"false"` | Avoid tokenizer warnings. |
| `SERVE_OPENWEBUI_CHAT` | `"1"` in development; `"0"` in Setup/deployment | Permit `RAGChatService.py` to start its HTTP API listener and accept requests on the configured host/port (default port `11435`). The document-serving switches do not disable this API listener. |
| `SERVE_RAGCHATSERVICE_GROUNDED_DOCS` | `"1"` in development; `"0"` in Setup/deployment | Enable `/marked` document requests on RAGChatService's existing listener. Complete capability links grant access; the `/v1/` API key does not protect these routes. |
| `SERVE_RAGCHAT_GROUNDED_DOCS` | `"1"` in development; `"0"` in Setup/deployment | Running RAGChat opens a separate loopback-only HTTP listener for HTML documents/answers (default `127.0.0.1:11436`, configured by `_LOCAL_SERVE_DOCS.port`). Independent of RAGChatService. |

Set a service API key before exposing `/v1/`, and protect `/marked` separately.
Review [document-server risks](SECURITY.md#in-memory-document-servers-risks-and-safe-operation)
before enabling or forwarding these listeners. Disabling downloads or web search
does not disable incoming HTTP requests.

For convenience, these values are displayed at startup.

```text
🔵 Environment variable           HF_HUB_OFFLINE=1
🔵 Environment variable           HF_DATASETS_OFFLINE=1
...
```

## 🔍 Enable Internet (Web) Search (Optional)

Deployment disables the web-search master switch; development settings may differ.
When enabled, depending on application and session settings, `RAGChat` / `RAGChatService` may issue outbound HTTPS
queries to a public search backend and merge the results into the retrieval
context alongside local ChromaDB chunks. Read
[LEGAL.md § Web / Internet Search](LEGAL.md#-web--internet-search--privacy-warning) and [SECURITY.md](SECURITY.md#-web--internet-search)
and review the settings before use.

### 1. Review the master switch

Edit `src/Configuration/Config_Internet_Env.py`:

```python
os.environ["WEB_SEARCH_MODE"] = "1"   # one of: "0", "1"
```

| Value | Behaviour |
| --- | --- |
| `"0"` | No internet leg. Web queries are blocked. |
| `"1"` | Permits the web leg; outbound HTTPS calls depend on application and session settings. |

The master switch overrides every other web-search setting, including
`_OPENWEB_UI_WEBSEARCH` (see step 4).

### 2. Recalculate the config hash

`Config_Internet_Env.py` is hash-pinned. After editing it, refresh
`_CRITICAL_CONFIG_HASHES["Config_Internet_Env"]` in `Config_Global.py`:

```powershell
python src/Scripts/RecalcConfigHashes.py
```

(or copy the expected hash from the startup error message into
`_CRITICAL_CONFIG_HASHES["Config_Internet_Env"]` manually — see [Update the hashes](#-update-the-hashes)).

### 3. Pick a backend (optional)

The active backend is configured inside the `_WEB_SEARCH` dict in
`Config_WebSearch.py`:

```python
_WEB_SEARCH = {
    "backend": "duckduckgo",   # duckduckgo | brave | tavily | bing
    "max_results": 10,
    "max_query_length": 500,
    "block_on_injection": True,
    "default_web_weight": 0.5,
    ...
}
```

`max_results` is the default fetch count and can be overridden per session or
per API request with `web_fetch_k`.

- `duckduckgo` is the default and requires **no API key**.
- `brave`, `tavily`, `bing` are recognised names but currently raise
  `NotImplementedError`. Adding a key for one of these is not enough — the
  backend implementation must be supplied first.

### 4. (OpenWebUI only) Auto-enable per request

Deployment disables automatic web search for OpenWebUI; development settings may differ.
To enable it for requests that do not specify a `web_search` parameter, subject to the
master switch and other checks, review `src/Configuration/Config_WebSearch.py`:

```python
_OPENWEB_UI_WEBSEARCH = True
```

This flag has **no effect** when `WEB_SEARCH_MODE` is `"0"`.
If you set it to `True` while the master switch is not `"1"`, a startup
warning is printed.

### 5. Per-session toggles

Once the master switch is `"1"`, end users can still control web search per
chat / per request:

- **RAGChat CLI:** type `web_search=local_and_web` (or `web_search=local_only`) at the
  prompt. `web_search=web_only` skips local indexes entirely. Boolean `True`/`False` is also accepted as shorthand for `local_and_web`/`local_only`. Also `web_weight=0.7` (RRF weight applied to web results) and
   `web_fetch_k=10` (override web documents fetched per query for this session/request), and
   `fetch_page_content=True` (download page bodies, not just snippets; the original snippet is always retained in metadata for cross-encoder scoring).
- **OpenWebUI Controls sidebar:** the same knobs appear as Advanced
   Parameters, including `web_fetch_k`.

### 6. Audit log

Every web search attempt — including ones blocked by the intent filter —
is appended to `_QUERY_LOG` (default `logs/RAGChat/queries.log`). Set
`_QUERY_LOG = ""` in `Config_RAGChat.py` to disable logging.

### 7. Extend the intent filter (optional)

The baseline classifier is in `src/Retrievers/WebSearchFilter.py`. Extend it with
`WEB_SEARCH_INTENT_EXTENSIONS` in `Config_WebSearch.py` (`entity_extensions`,
`entity_categories_extra`, `threshold_overrides`), then run
`python src/Scripts/RecalcConfigHashes.py`.

See also: [Web Search — Admin Knobs in CONFIGURATION_REFERENCE.md](CONFIGURATION_REFERENCE.md#-web-search--admin-knobs)
and [Intent-Filter Extensions](CONFIGURATION_REFERENCE.md#-intent-filter-extensions-web_search_intent_extensions).

## 🔌 Socket-Level Network Tracing

When `RAG_LCC_NW_TRACE` is set to `"1"`, RAG-LCC monkey-patches Python's `socket.connect` and `socket.getaddrinfo` at startup via `NetworkTracer`. Every DNS resolution and outgoing TCP connection is logged to the console with a timestamp, the destination host/port, resolved IP addresses (forward DNS) or hostname (reverse DNS), and a filtered stack trace showing only project frames (site-packages are excluded). This may assist operators in observing certain Python‑level network activity and associated code paths, but does not guarantee completeness or accuracy. Set `RAG_LCC_STACK_TRACE` to `"1"` alongside it to also get full Python stack traces on errors.

## 🤗 Hugging Face Models (Embedder + Cross-Encoder)

If you enable HF_HUB_OFFLINE="0" and accept the model licenses, RAG-LCC will download the required Hugging Face models (embedder and cross-encoder). In this case, a download consent is requested. Consent is recorded in the `ModelGovernance/consents` directory.

If internet is not reachable or HF_HUB_OFFLINE="1" you must install the HF models manually in the local HF cache.

In both cases, make sure the `_HF_HOME` and `_HF_HUB_CACHE` are set correctly:

```python
_HF_HOME = os.path.join(os.path.expanduser("~"), ".cache", "huggingface")
_HF_HUB_CACHE = os.path.join(_HF_HOME, "hub")
```

- If HF_HUB_OFFLINE="0", you are asked to give consent for the model download. Here the embedding model download.

```text
>>>> Missing model [Snowflake Arctic Embed L v2.0]

>>>> MODEL: snowflake/snowflake-arctic-embed-l-v2.0
>>>> REVISION: None
>>>> SOURCE: https://huggingface.co/Snowflake/snowflake-arctic-embed-l-v2.0

>>>> Do you accept downloading model [Snowflake Arctic Embed L v2.0]?

Proceed? [y/N]
```

Same for remaining models.

- If internet access is disabled, you get:

🔴 INTERNET ACCESS DISABLED       Model 'snowflake/snowflake-arctic-embed-l-v2.0' (revision 'None') was not found in the local cache. Searched cache:
↳                                 C:/Users/YOUR_USER/.cache/huggingface/hub Internet access is disabled (HF_HUB_OFFLINE="1"). Enable internet or place the model in
↳                                 the cache directory. (Probably change internet access flags in Configuration/Config_Internet_Env.py)

> **Note:** After completing these steps, internet access is typically no longer required,
> subject to configuration and third‑party behavior.

## 🌍 Argos

When language packages are installed with the install script (`python src/Scripts/ArgosTranslatePackages.py install`), the script requires license consent for Argos Translate before downloading any packages. The consent is recorded in `ModelGovernance/consents/argos_translate/`.

At runtime, consent metadata is verified for the active language-pair
configuration. If metadata is missing, stale, or no longer matches the active
pairs, execution is stopped and the operator is prompted to run the install
script again.

## 🏃 First run with data

## 📥 Load documents

Use the provided test documents in the `./TestDocs` directory. Load them into the Test Chroma DB collection.

```Windows
python ./src/Apps/RAGLoad.py --doc-dir TestDocs
or, since `Config_Global.py` defines `DOC_DIR` as "TestDocs"
python ./src/Apps/RAGLoad.py
```

The startup collection name is `COLLECTION` in `Config_Load_Retrievers.py`
(default: `"Test"`). Change it there when needed.

## 💬 Chat with the documents in the Test Collection

```Windows
python ./src/Apps/RAGChat.py
```

## 🏷️ Classify the documents in the TestDocs folder

```Windows
python ./src/Apps/DocClassify.py --doc-dir TestDocs
or, since `Config_Global.py` defines `DOC_DIR` as "TestDocs"
python ./src/Apps/DocClassify.py
```

The classification results can be viewed in the file ./logs/DocClassify/DocClassify_OK*
See also the hints that are displayed by `DocClassify.py` on completion.

To change the extracted fields, see [Prompt templates](CONFIGURATION_REFERENCE.md#-prompt-templates).

## 📂 Load classified documents into the vector database

After classifying documents with `DocClassify`, you can feed only the approved files
into `RAGLoad` by pointing it at a classification CSV. Pass
`--load-from-classify-csv` with the path of the CSV, absolute or relative to the current
directory:

```Windows
python ./src/Apps/RAGLoad.py --load-from-classify-csv logs/DocClassify/DocClassify_OK_20260325_141005.csv
```

To further narrow ingestion to only rows whose classification columns match a
condition, add `--classify-csv-query` with a SQL WHERE clause. The CSV is loaded
into an in-memory SQLite table, so standard SQLite syntax is supported (`LIKE`,
`AND`, `OR`, `NOT LIKE`, `=`, `!=`, `IN`, etc.):

```Windows
python ./src/Apps/RAGLoad.py --load-from-classify-csv logs/DocClassify/DocClassify_OK_20260325_141005.csv --classify-csv-query "Mammal LIKE '%%Yes%%'"
```

```Windows
python ./src/Apps/RAGLoad.py --load-from-classify-csv logs/DocClassify/DocClassify_OK_20260325_141005.csv --classify-csv-query "Mammal LIKE '%%Yes%%' AND Language = 'English'"
```

The same settings can be made permanent in `Config_RAGLoad.py`:

```python
LOAD_FROM_CLASSIFY_CSV = "logs/DocClassify/DocClassify_OK_20260325_141005.csv"
CLASSIFY_CSV_QUERY = "Mammal LIKE '%Yes%'"  # optional
```

When the classify‑then‑load filter is active, only file paths present in the CSV
are ingested; all other files in `DOC_DIR` are skipped. When a
`CLASSIFY_CSV_QUERY` is set, rows that do not satisfy the SQL condition are excluded
before the allow-set is built. Exclusion checks (`USE_EXCLUSIONS`) are bypassed
automatically because `DocClassify` already evaluated them during its run.

If the CSV file is not found, `RAGLoad` raises a `ClassifyCSVNotFoundError` and
stops immediately.
