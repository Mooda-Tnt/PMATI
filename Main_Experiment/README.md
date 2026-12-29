# Main Study

## Sample Generation

### Overview

To generate the samples to be provided to the LLM during the Main study, the corresponding security and non-security candidate records from the four selected repositories in `JiraResearchDB` were exported as JSON files through MongoDB Compass using Queries #1 and #2 from the [Queries.md](../Queries.md) file. The resulting eight JSON files were then provided as inputs to the Python sampling script, [select_main_sample.py](./select_main_sample.py).

### Execution Environment

- Operating system: Windows
- Command-line shell: PowerShell
- Python version: Python 3.11.4

### Execution Command

Place [ids.py](./ids.py) in the same directory as [select_main_sample.py](./select_main_sample.py). Each input JSON file should contain an array of issue records. Run the following command in PowerShell from the directory containing the script and the eight input JSON files:

```powershell
    python .\select_main_sample.py `
    .\JiraResearchDB.Apache_Security.json `
    .\JiraResearchDB.Apache_Non_Security.json `
    .\JiraResearchDB.RedHat_Security.json `
    .\JiraResearchDB.RedHat_Non_Security.json `
    .\JiraResearchDB.Spring_Security.json `
    .\JiraResearchDB.Spring_Non_Security.json `
    .\JiraResearchDB.Jira_Security.json `
    .\JiraResearchDB.Jira_Non_Security.json 
```

### Note

- To reproduce the same sample, provide the JSON files to the sampling script in the exact order specified above.

## Sample Preprocessing

### Execution Command

Run [preprocessing.py](./preprocessing.py) in PowerShell to preprocess the generated sample before submitting it to the LLM.

```powershell
python .\preprocessing.py .\Main_Sample\final_entries.json .\Main_Sample\preprocessed_entries.json
```
