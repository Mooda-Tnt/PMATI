import json
from pymongo import MongoClient

MONGO_URI = "mongodb://localhost:27017/"
SOURCE_DB = "JiraReposAnon"
TARGET_DB = "JiraResearchDB"
MANIFEST = "selected_projects.json"

PROJECT_FIELD = "fields.project.key"

with open(MANIFEST, "r", encoding="utf-8") as file:
    selected_projects = json.load(file)

client = MongoClient(MONGO_URI)

source_db = client[SOURCE_DB]
target_db = client[TARGET_DB]

# Prevent accidental overwriting.
if TARGET_DB in client.list_database_names():
    raise RuntimeError("Target database already exists.")
  
# Validate source data before copying anything.
for repo, projects in selected_projects.items():

    project_keys = [p["projectKey"] for p in projects]

    expected_count = sum(p["issueCount"] for p in projects)

    query = {
        PROJECT_FIELD: {"$in": project_keys}
    }

    actual_count = source_db[repo].count_documents(query)

    print(f"{repo}:")
    print(f"  Expected issues: {expected_count:,}")
    print(f"  Actual issues:   {actual_count:,}")

    if actual_count != expected_count:
        raise RuntimeError(f"{repo}: Issue count mismatch.")

    actual_keys = set(
        source_db[repo].distinct(PROJECT_FIELD, query)
    )

    if actual_keys != set(project_keys):
        raise RuntimeError(f"{repo}: Project key mismatch.")

print("\nSource validation successful.")

# Extract selected projects.
for repo, projects in selected_projects.items():

    project_keys = [p["projectKey"] for p in projects]

    print(f"\nExtracting {repo}...")

    pipeline = [
        {
            "$match": {
                PROJECT_FIELD: {"$in": project_keys}
            }
        },
        {
            "$out": {
                "db": TARGET_DB,
                "coll": repo
            }
        }
    ]

    list(source_db[repo].aggregate(pipeline))

    print(f"{repo}: Extraction completed.")

client.close()
