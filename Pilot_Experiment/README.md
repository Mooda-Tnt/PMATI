# Pilot Study

## Sample Generation

### Overview

To generate the samples to be provided to the LLM during the pilot study, the corresponding security and non-security candidate records from the four selected repositories in `JiraResearchDB` were exported as JSON files through MongoDB Compass using Queries #1 and #2 from the [Queries.md](../Queries.md) file. The resulting eight JSON files were then provided as inputs to the Python sampling script, [select_random_entries.py](./select_random_entries.py).

### Execution Environment

- Operating system: Windows
- Command-line shell: PowerShell
- Python version: Python 3.11.4

### Execution Command

Run the following command in PowerShell from the directory containing the script and the eight input JSON files:

```powershell
    python .\select_random_entries.py `
    .\JiraResearchDB.Jira_Security.json `
    .\JiraResearchDB.Jira_Non_Security.json `
    .\JiraResearchDB.Apache_Security.json `
    .\JiraResearchDB.Apache_Non_Security.json `
    .\JiraResearchDB.RedHat_Security.json `
    .\JiraResearchDB.RedHat_Non_Security.json `
    .\JiraResearchDB.Spring_Security.json `
    .\JiraResearchDB.Spring_Non_Security.json
```

### Note

- To reproduce the same sample, provide the JSON files to the sampling script in the exact order specified above.
- To reproduce the same sample in CSV format, export the issue reports from MongoDB as CSV files and provide the resulting files to [select_random_entries_csv.py](./select_random_entries_csv.py) in the same order specified above.

## Pilot Study Code and Results

The pilot study was conducted in two stages. The Python scripts, classification prompts, and corresponding LLM outputs for each stage are provided in separate directories to ensure transparency and reproducibility.

### Original Pilot

The [Original_Pilot](https://github.com/Mooda-Tnt/PMATI/tree/master/Pilot_Experiment/Original_Pilot) directory contains the initial implementation of the pilot study, which was used to assess the feasibility of LLM-based issue classification and identify potential ambiguities in the classification criteria and prompt.

### Frozen Pilot

The [Freezed_Pilot](https://github.com/Mooda-Tnt/PMATI/tree/master/Pilot_Experiment/Freezed_Pilot) directory contains the implementation used to rerun the pilot study after refining and freezing both the classification prompt and the LLM configuration parameters. This stage was intended to evaluate the finalized classification procedure and assess agreement between the LLM-generated and manual classifications.

### Directory Contents

Each directory contains its corresponding:

- Python script used to execute the classification process.
- Classification prompt provided to the LLM.
- Output files generated during the experiment.
