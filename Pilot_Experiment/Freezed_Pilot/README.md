# Frozen Pilot Study

This directory contains the revised classification prompt and inference settings used to rerun all 48 issues from the [original pilot study](../Original_Pilot/), including issues that previously failed.

## Execution Environment

- Operating system: Windows
- Command-line shell: PowerShell
- Inference engine: Ollama
- Model: `mistral:7b-instruct-v0.3-q4_K_M`
- Inference settings: `temperature=0`, `seed=42`, `num_ctx=16384`, `num_predict=256`

## Artifact Integrity

The following SHA-256 hashes identify the frozen pilot artifacts.

### Frozen Prompt (Embedded and [prompt.md](./prompt.md))

```text
d29dd97b1f1b2a593cc4cf744dd5c202a8ae6e8f02bfc2c13135ca90020a565b
```

### Classification Script ([mistral_pilot.py](./mistral_pilot.py))

```text
3429677ada69de5e409a170334f7444c45716c7d4ad91f1625f2ba498e078b19
```

> The script uses the embedded prompt during classification and saves a copy as `prompt.md` in the run directory. The embedded prompt and the standalone file are byte-for-byte identical.

## Execution

Start Ollama with the specified model available locally. Place the original 48-issue sample in `Freezed_Pilot` as `input.json`. Run the following command from that directory using PowerShell.

```powershell
python -u .\mistral_pilot.py --json .\input.json --out .\Pilot_Run_Frozen 2>&1 | Tee-Object -FilePath .\terminal_output.log
```

The script requires a new output directory. For subsequent runs, change both the directory name and the log filename to preserve earlier results.

## Execution Output

- [Pilot_Run_Frozen](./Pilot_Run_Frozen) — Generated experimental artifacts.
- [terminal_output.log](./terminal_output.log) — Standard output and standard error, including execution progress and elapsed time.

The script reports total elapsed time in `HH.MM.SS` format (hours, minutes, seconds), measured from immediately before calling `main()` until it completes or fails.

## Hash Verification

Run the following PowerShell commands to verify the repository artifacts.

```powershell
Get-FileHash .\mistral_pilot.py -Algorithm SHA256
Get-FileHash .\prompt.md -Algorithm SHA256
```

After execution, verify that the saved prompt matches the frozen prompt hash above.

```powershell
Get-FileHash .\Pilot_Run_Frozen\prompt.md -Algorithm SHA256
```

> The repository hashes use LF line endings. Automatic conversion to CRLF on Windows may produce different local file hashes.
