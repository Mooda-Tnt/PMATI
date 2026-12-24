# Pilot Study Sample Generation

## Overview

To generate the samples to be provided to the LLM during the pilot study, the corresponding security and non-security candidate records from the four selected repositories in `JiraResearchDB` were exported as JSON files using MongoDB Compass. The eight JSON files were then provided as inputs to the Python sampling script, `select_random_entries.py`.

## Execution Environment

- Operating system: Windows
- Command-line shell: PowerShell
- Python version: Python 3.11.4

## Execution Command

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


