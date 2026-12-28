# Original Pilot Study

## Execution Environment

- Operating system: Windows
- Command-line shell: PowerShell
- Inference engine: Ollama
- Model: `mistral:7b-instruct-v0.3-q4_K_M`

## Artifact Integrity

The following SHA-256 hashes identify the artifacts used in the original pilot study.

### Original Prompt (Embedded)

```text
7e5c73669fa20962ff28ac52a950b46368844fb215b6f5fc6152b2343a66eef8
```

### Original Prompt (prompt.md)

```text
3ee4dbe928048401e3c89c5cd2192510da9a3203e324343ad31958732b881cca
```

### Classification Script (mistral_pilot.py)

```text
163027fc09ca7d2ae7ea7cc0925de62d64840854fb065c9e9eb83d2fdc414ac7
```

> The standalone prompt.md contains one additional trailing
> newline compared with the embedded prompt, resulting in
> different SHA-256 hashes. The embedded prompt is used
> during classification.

## Execution

Run the following command from the Original_Pilot directory using PowerShell.

```powershell
python -u .\mistral_pilot.py --json .\input.json --out .\Pilot_Run_Original 2>&1 | Tee-Object -FilePath .\terminal_output.log
```

## Execution Output

- [Pilot_Run_Original](./Pilot_Run_Original/) — Generated experimental artifacts.
- [terminal_output.log](./terminal_output.log)` — Standard output and standard error, including execution progress and elapsed time.

The total elapsed time is reported in HH.MM.SS format (Hours.Minutes.Seconds), measured from immediately before the invocation of main() until its completion or failure.

## Hash Verification

The following PowerShell commands can be used to verify the integrity of the repository artifacts.

```powershell
Get-FileHash .\mistral_pilot.py -Algorithm SHA256
Get-FileHash .\prompt.md -Algorithm SHA256
```

To verify the actual prompt used during execution:

```powershell
Get-FileHash .\Pilot_Run_Original\prompt.md -Algorithm SHA256
```

> Repository hashes are calculated using LF line endings.
> Automatic conversion to CRLF on Windows may produce
> different local file hashes.
