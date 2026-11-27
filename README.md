# Handwritten Digitization Framework (Gemma 4)

Transcribes handwritten medical prescriptions and OPD notes with **Gemma 4 31B**, zero-shot.

One page image and one fixed prompt go in. The model's text comes out and is stored exactly as produced.
Everything runs on the local machine. There is no OCR, cropping, retrieval or automatic correction.

## Architecture

```mermaid
flowchart LR
    A[Page image] --> B[image_loader]
    P[model_prompt.txt] --> C[prompt_loader]
    B --> D[Gemma 4 31B adapter]
    C --> D
    D --> E[raw_output.txt]
    D --> H[metadata.json]
```

1. **Input.** The original image is used as it is (only the EXIF rotation is applied). The prompt is read
   byte for byte and fingerprinted with SHA-256.
2. **Model.** Gemma 4 31B is loaded from a local snapshot with Transformers, at a pinned revision. Greedy
   decoding, visual token budget 1120, thinking off.
3. **Output.** The model's answer is saved unchanged. The metadata records the settings, timing and memory
   of the run.

```
rxbench/                 the framework
├── inference/           image and prompt loading, the run loop
├── models/              the model registry and the Gemma 4 adapter
├── storage/             one folder per page
├── hardware/            machine and memory checks
├── evaluation/          CER, WER and other metrics
└── cli.py               the commands
app/                     Streamlit interface
prompts/                 model_prompt.txt
config.yaml              settings
model_registry.yaml      the model and its pinned revision
scripts/                 run_verbatim_gemma4.sh: run a folder of images
tests/
results/                 10 pages: the input image and Gemma 4's output
└── EXP_0001/
    ├── input/original_prescription.jpg
    └── gemma4_31b/raw_output.txt, metadata.json
```
