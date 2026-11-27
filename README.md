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
└── cli.py               the commands
app/                     Streamlit interface
prompts/                 model_prompt.txt
config.yaml              settings
model_registry.yaml      the model and its pinned revision
scripts/                 run_verbatim_gemma4.sh
tests/
results/                 10 pages: the input image and Gemma 4's output
└── EXP_0001/
    ├── input/original_prescription.jpg
    └── gemma4_31b/raw_output.txt, metadata.json
```

## Run it on your own data

Set up once. PyTorch must be the CUDA build for your machine.

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install torch torchvision --index-url <PyTorch wheel index for your machine>
pip install -r requirements.txt
python -m rxbench models download gemma4_31b     # 63 GB, asks before it starts
```

Run a folder of images:

```bash
python -m rxbench run --input-dir /path/to/images
```

On a machine where the GPU shares the system memory (NVIDIA GB10), use the script instead. It runs the
same command, keeps the file cache from filling the memory, and writes its messages to `logs/`:

```bash
bash scripts/run_verbatim_gemma4.sh /path/to/images
```

Other commands: `python -m rxbench --help`.

## Data structure

**Input:** one folder of pages. File names are free. Sub-folders are not read.

```
images/
├── note_001.jpg         .jpg, .jpeg or .png: one page per file
├── note_002.png
└── notes.pdf            a PDF gives one page per PDF page
```

**Output:** written to `experiments/`, one folder per page, numbered in file-name order.

```
experiments/
├── EXP_0001/
│   ├── experiment.json                  the file name and fingerprints of the image and the prompt
│   ├── input/original_prescription.jpg  the image as given
│   ├── prompt/prompt_snapshot.txt       the prompt as sent
│   └── gemma4_31b/
│       ├── raw_output.txt               the transcription
│       ├── raw_output_with_special_tokens.txt
│       └── metadata.json                settings, timing, memory
├── EXP_0002/ …
└── _batches/BATCH_<date>_<time>.json    one record per run
```

`experiments/` is git-ignored. To write somewhere else, change `paths.experiments_dir` in `config.yaml`.
