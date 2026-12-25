## 1. Keyword-Based Retrieval of Potential Security-Related Issues

Retrieves potentially security-related issues from a selected project through case-insensitive keyword matching across issue summaries, descriptions, and labels. Returns the repository name, project name, issue ID, labels, summary, and description for further analysis.

```
[
  {
    $match:
    {
      $or:
      [
        {
          'fields.summary':
          {
            $regex: 'security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b',
            $options: 'i'
          }
        },
        {
          'fields.description':
          {
            $regex: 'security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b',
            $options: 'i'
          }
        },
        {
          'fields.labels':
          {
            $regex: 'security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b',
            $options: 'i'
          }
        }
      ]
    }
  },
  {
    $project:
    {
      _id: 0,
      repo_name:
      {
        $arrayElemAt:
        [
          { $split: ["$self", "/"] },
          2
        ]
      },
      project_name: '$fields.project.name',
      issue_id: '$id',
      label: '$fields.labels',
      summary: '$fields.summary',
      description: '$fields.description'
    }
  }
]
```

## 2. Keyword-Based Retrieval of Potential Non-Security-Related Issues
Retrieves potentially non-security-related issues from a selected project by excluding issues that match security-related keywords through case-insensitive matching across issue summaries, descriptions, and labels. Returns the repository name, project name, issue ID, labels, summary, and description for further analysis.

```
[
  {
    $match:
    {
      $nor:
      [
        {
          'fields.summary':
          {
            $regex: 'security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b',
            $options: 'i'
          }
        },
        {
          'fields.description':
          {
            $regex: 'security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b',
            $options: 'i'
          }
        },
        {
          'fields.labels':
          {
            $regex: 'security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b',
            $options: 'i'
          }
        }
      ]
    }
  },
  {
    $project:
    {
      _id: 0,
      repo_name:
      {
        $arrayElemAt:
        [
          { $split: ["$self", "/"] },
          2
        ]
      },
      project_name: '$fields.project.name',
      issue_id: '$id',
      label: '$fields.labels',
      summary: '$fields.summary',
      description: '$fields.description'
    }
  }
]
```

## 3. Project-Level Distribution of Potential Security-Related Issues

Identifies potentially security-related issues through case-insensitive keyword matching across issue summaries, descriptions, and labels. Groups the results by project and reports the total issue count, number of security candidates, number of other issues, and percentage of security candidates, sorted by security candidates count in descending order.

```
[
  {
    $addFields:
    {
      _summaryText:
      {
        $convert:
        {
          input: '$fields.summary',
          to: 'string',
          onError: '',
          onNull: ''
        }
      },
      _descriptionText:
      {
        $convert:
        {
          input: '$fields.description',
          to: 'string',
          onError: '',
          onNull: ''
        }
      },
      _labelsText:
      {
        $cond:
        {
          if: { $isArray: '$fields.labels' },
          then:
          {
            $reduce:
            {
              input: '$fields.labels',
              initialValue: '',
              in:
              {
                $concat:
                [
                  '$$value',
                  ' ',
                  {
                    $convert:
                    {
                      input: '$$this',
                      to: 'string',
                      onError: '',
                      onNull: ''
                    }
                  }
                ]
              }
            }
          },
          else: ''
        }
      }
    }
  },
  {
    $addFields:
    {
      _isSecurityCandidate:
      {
        $regexMatch:
        {
          input:
          {
            $concat:
            [
              '$_summaryText',
              ' ',
              '$_descriptionText',
              ' ',
              '$_labelsText'
            ]
          },
          regex: 'security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b',
          options: 'i'
        }
      }
    }
  },
  {
    $group:
    {
        _id: '$fields.project.key',
        projectName: { $first: '$fields.project.name' },
        issueCount: { $sum: 1 },
        securityCandidates:
        {
            $sum:
            {
                $cond: ['$_isSecurityCandidate', 1, 0]
            }
        }
    }
  },
  {
    $addFields:
    {
      otherIssues:
      {
        $subtract:
        [
          '$issueCount',
          '$securityCandidates'
        ]
      },
      candidateRate:
      {
        $round:
        [
          {
            $multiply:
            [
              {
                $divide:
                [
                  '$securityCandidates',
                  '$issueCount'
                ]
              },
              100
            ]
          },
          2
        ]
      }
    }
  },
  {
    $project:
    {
        _id: 0,
        projectKey: '$_id',
        projectName: 1,
        issueCount: 1,
        securityCandidates: 1,
        otherIssues: 1,
        candidateRate: 1
    }
  },
  { $sort: { securityCandidates: -1 } }
]
```

## 4. Repository-Level Distribution of Potential Security-Related Issues

Identifies potentially security-related issues through case-insensitive keyword matching across issue summaries, descriptions, and labels. Aggregates the results at the repository level and reports the total issue count, number of security candidates, number of other issues, and percentage of security candidates for each repository. The results are sorted by security candidates count in descending order. The execution timeout (`maxTimeMS`) should be adjusted as needed.

```
const repositories = db.getCollectionNames();
const results = [];

repositories.forEach(repository =>
{
  const result = db.getCollection(repository).aggregate(
  [
    {
      $addFields:
      {
        _summaryText:
        {
          $convert:
          {
            input: '$fields.summary',
            to: 'string',
            onError: '',
            onNull: ''
          }
        },
        _descriptionText:
        {
          $convert:
          {
            input: '$fields.description',
            to: 'string',
            onError: '',
            onNull: ''
          }
        },
        _labelsText:
        {
          $cond:
          {
            if: { $isArray: '$fields.labels' },
            then:
            {
              $reduce:
              {
                input: '$fields.labels',
                initialValue: '',
                in:
                {
                  $concat:
                  [
                    '$$value',
                    ' ',
                    {
                      $convert:
                      {
                        input: '$$this',
                        to: 'string',
                        onError: '',
                        onNull: ''
                      }
                    }
                  ]
                }
              }
            },
            else: ''
          }
        }
      }
    },
    {
      $addFields:
      {
        _isSecurityCandidate:
        {
          $regexMatch:
          {
            input:
            {
              $concat:
              [
                '$_summaryText',
                ' ',
                '$_descriptionText',
                ' ',
                '$_labelsText'
              ]
            },
            regex: 'security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b',
            options: 'i'
          }
        }
      }
    },
    {
      $group:
      {
        _id: null,
        issueCount: { $sum: 1 },
        securityCandidates:
        {
          $sum:
          {
            $cond: ['$_isSecurityCandidate', 1, 0]
          }
        }
      }
    },
    {
      $addFields:
      {
        otherIssues:
        {
          $subtract:
          [
            '$issueCount',
            '$securityCandidates'
          ]
        },
        candidateRate:
        {
          $round:
          [
            {
              $multiply:
              [
                {
                  $divide:
                  [
                    '$securityCandidates',
                    '$issueCount'
                  ]
                },
                100
              ]
            },
            2
          ]
        }
      }
    },
    {
      $project:
      {
        _id: 0,
        repositoryName: { $literal: repository },
        issueCount: 1,
        securityCandidates: 1,
        otherIssues: 1,
        candidateRate: 1
      }
    }
  ],
  { maxTimeMS: 60000, allowDiskUse: true }
  ).toArray();

  results.push(
    result[0] ||
    {
      repositoryName: repository,
      issueCount: 0,
      securityCandidates: 0,
      otherIssues: 0,
      candidateRate: null
    }
  );
});

results.sort((a, b) => b.securityCandidates - a.securityCandidates);

printjson(results);
```

## 5. Field Completeness Assessment Across Candidate Repositories

This query evaluates the completeness of selected issue-management fields by classifying their values as populated, empty, null, or missing. It calculates the percentage of populated values for each field to assess the suitability of candidate repositories for subsequent empirical analysis. The hardcoded repository name in the `$project` stage must be updated accordingly before executing the query against each repository's collection.
```
[
  {
    "$project":
    {
      "assessment":
      [
        {
          "field": "priority",
          "value": "$fields.priority",
          "type": { "$type": "$fields.priority" }
        },
        {
          "field": "fixVersions",
          "value": "$fields.fixVersions",
          "type": { "$type": "$fields.fixVersions" }
        },
        {
          "field": "created",
          "value": "$fields.created",
          "type": { "$type": "$fields.created" }
        },
        {
          "field": "resolutiondate",
          "value": "$fields.resolutiondate",
          "type": { "$type": "$fields.resolutiondate" }
        },
        {
          "field": "resolution.name",
          "value": "$fields.resolution.name",
          "type": { "$type": "$fields.resolution.name" }
        },
        {
          "field": "assignee",
          "value": "$fields.assignee",
          "type": { "$type": "$fields.assignee" }
        },
        {
          "field": "changelog.histories",
          "value": "$changelog.histories",
          "type": { "$type": "$changelog.histories" }
        },
        {
          "field": "timeoriginalestimate",
          "value": "$fields.timeoriginalestimate",
          "type": { "$type": "$fields.timeoriginalestimate" }
        },
        {
          "field": "timespent",
          "value": "$fields.timespent",
          "type": { "$type": "$fields.timespent" }
        }
      ]
    }
  },
  {
    "$unwind": "$assessment"
  },
  {
    "$set":
    {
      "status":
      {
        "$switch":
        {
          "branches":
          [
            {
              "case":
              {
                "$eq": ["$assessment.type", "missing"]
              },
              "then": "missing"
            },
            {
              "case":
              {
                "$eq": ["$assessment.type", "null"]
              },
              "then": "null"
            },
            {
              "case":
              {
                "$in": ["$assessment.value", ["", [], {}]]
              },
              "then": "empty"
            }
          ],
          "default": "populated"
        }
      }
    }
  },
  {
    "$group":
    {
      "_id": "$assessment.field",
      "totalIssues": { "$sum": 1 },
      "populated":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "populated"] },
            1,
            0
          ]
        }
      },
      "empty":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "empty"] },
            1,
            0
          ]
        }
      },
      "null":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "null"] },
            1,
            0
          ]
        }
      },
      "missing":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "missing"] },
            1,
            0
          ]
        }
      }
    }
  },
  {
    "$project":
    {
      "_id": 0,
      "repository": { "$literal": "Sonatype" },
      "field": "$_id",
      "totalIssues": 1,
      "populated": 1,
      "empty": 1,
      "null": 1,
      "missing": 1,
      "fillingRatio":
      {
        "$round":
        [
          {
            "$multiply":
            [
              { "$divide": ["$populated", "$totalIssues"] },
              100
            ]
          },
          2
        ]
      }
    }
  },
  {
    "$sort":
    {
      "field": 1
    }
  }
]
```

## 6. Field Completeness Assessment of Candidate Security-Related Issues

This query evaluates the completeness of selected issue-management fields for issues identified as potentially security-related through keyword-based filtering. It classifies field values as populated, empty, null, or missing and calculates the percentage of populated values for each field to assess the suitability of candidate repositories for subsequent empirical analysis. The hardcoded repository name in the `$project` stage must be updated accordingly before executing the query against each repository's collection.

```
[
  {
    "$match":
    {
      "$or":
      [
        {
          "fields.summary":
          {
            "$regex": "security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b",
            "$options": "i"
          }
        },
        {
          "fields.description":
          {
            "$regex": "security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b",
            "$options": "i"
          }
        },
        {
          "fields.labels":
          {
            "$regex": "security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b",
            "$options": "i"
          }
        }
      ]
    }
  },
  {
    "$project":
    {
      "assessment":
      [
        {
          "field": "priority",
          "value": "$fields.priority",
          "type": { "$type": "$fields.priority" }
        },
        {
          "field": "fixVersions",
          "value": "$fields.fixVersions",
          "type": { "$type": "$fields.fixVersions" }
        },
        {
          "field": "created",
          "value": "$fields.created",
          "type": { "$type": "$fields.created" }
        },
        {
          "field": "resolutiondate",
          "value": "$fields.resolutiondate",
          "type": { "$type": "$fields.resolutiondate" }
        },
        {
          "field": "resolution.name",
          "value": "$fields.resolution.name",
          "type": { "$type": "$fields.resolution.name" }
        },
        {
          "field": "assignee",
          "value": "$fields.assignee",
          "type": { "$type": "$fields.assignee" }
        },
        {
          "field": "changelog.histories",
          "value": "$changelog.histories",
          "type": { "$type": "$changelog.histories" }
        },
        {
          "field": "timeoriginalestimate",
          "value": "$fields.timeoriginalestimate",
          "type": { "$type": "$fields.timeoriginalestimate" }
        },
        {
          "field": "timespent",
          "value": "$fields.timespent",
          "type": { "$type": "$fields.timespent" }
        }
      ]
    }
  },
  {
    "$unwind": "$assessment"
  },
  {
    "$set":
    {
      "status":
      {
        "$switch":
        {
          "branches":
          [
            {
              "case":
              {
                "$eq": ["$assessment.type", "missing"]
              },
              "then": "missing"
            },
            {
              "case":
              {
                "$eq": ["$assessment.type", "null"]
              },
              "then": "null"
            },
            {
              "case":
              {
                "$in": ["$assessment.value", ["", [], {}]]
              },
              "then": "empty"
            }
          ],
          "default": "populated"
        }
      }
    }
  },
  {
    "$group":
    {
      "_id": "$assessment.field",
      "totalIssues": { "$sum": 1 },
      "populated":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "populated"] },
            1,
            0
          ]
        }
      },
      "empty":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "empty"] },
            1,
            0
          ]
        }
      },
      "null":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "null"] },
            1,
            0
          ]
        }
      },
      "missing":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "missing"] },
            1,
            0
          ]
        }
      }
    }
  },
  {
    "$project":
    {
      "_id": 0,
      "repository": { "$literal": "Sonatype" },
      "field": "$_id",
      "totalIssues": 1,
      "populated": 1,
      "empty": 1,
      "null": 1,
      "missing": 1,
      "fillingRatio":
      {
        "$round":
        [
          {
            "$multiply":
            [
              { "$divide": ["$populated", "$totalIssues"] },
              100
            ]
          },
          2
        ]
      }
    }
  },
  {
    "$sort":
    {
      "field": 1
    }
  }
]
```

## 7. Field Completeness Assessment of Candidate Non-Security-Related Issues

This query evaluates the completeness of selected issue-management fields for issues that do not match the predefined security-related keywords. It classifies field values as populated, empty, null, or missing and calculates the percentage of populated values for each field to assess the suitability of candidate repositories for subsequent comparative empirical analysis. The hardcoded repository name in the `$project` stage must be updated accordingly before executing the query against each repository's collection.

```
[
  {
    "$match":
    {
      "$nor":
      [
        {
          "fields.summary":
          {
            "$regex": "security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b",
            "$options": "i"
          }
        },
        {
          "fields.description":
          {
            "$regex": "security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b",
            "$options": "i"
          }
        },
        {
          "fields.labels":
          {
            "$regex": "security|vulnerab|CVE-|CWE-|exploit|\\bXSS\\b|\\bCSRF\\b|injection|attack|zero-day|\\bRCE\\b",
            "$options": "i"
          }
        }
      ]
    }
  },
  {
    "$project":
    {
      "assessment":
      [
        {
          "field": "priority",
          "value": "$fields.priority",
          "type": { "$type": "$fields.priority" }
        },
        {
          "field": "fixVersions",
          "value": "$fields.fixVersions",
          "type": { "$type": "$fields.fixVersions" }
        },
        {
          "field": "created",
          "value": "$fields.created",
          "type": { "$type": "$fields.created" }
        },
        {
          "field": "resolutiondate",
          "value": "$fields.resolutiondate",
          "type": { "$type": "$fields.resolutiondate" }
        },
        {
          "field": "resolution.name",
          "value": "$fields.resolution.name",
          "type": { "$type": "$fields.resolution.name" }
        },
        {
          "field": "assignee",
          "value": "$fields.assignee",
          "type": { "$type": "$fields.assignee" }
        },
        {
          "field": "changelog.histories",
          "value": "$changelog.histories",
          "type": { "$type": "$changelog.histories" }
        }
      ]
    }
  },
  {
    "$unwind": "$assessment"
  },
  {
    "$set":
    {
      "status":
      {
        "$switch":
        {
          "branches":
          [
            {
              "case":
              {
                "$eq": ["$assessment.type", "missing"]
              },
              "then": "missing"
            },
            {
              "case":
              {
                "$eq": ["$assessment.type", "null"]
              },
              "then": "null"
            },
            {
              "case":
              {
                "$in": ["$assessment.value", ["", [], {}]]
              },
              "then": "empty"
            }
          ],
          "default": "populated"
        }
      }
    }
  },
  {
    "$group":
    {
      "_id": "$assessment.field",
      "totalIssues": { "$sum": 1 },
      "populated":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "populated"] },
            1,
            0
          ]
        }
      },
      "empty":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "empty"] },
            1,
            0
          ]
        }
      },
      "null":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "null"] },
            1,
            0
          ]
        }
      },
      "missing":
      {
        "$sum":
        {
          "$cond":
          [
            { "$eq": ["$status", "missing"] },
            1,
            0
          ]
        }
      }
    }
  },
  {
    "$project":
    {
      "_id": 0,
      "repository": { "$literal": "Sonatype" },
      "field": "$_id",
      "totalIssues": 1,
      "populated": 1,
      "empty": 1,
      "null": 1,
      "missing": 1,
      "fillingRatio":
      {
        "$round":
        [
          {
            "$multiply":
            [
              { "$divide": ["$populated", "$totalIssues"] },
              100
            ]
          },
          2
        ]
      }
    }
  },
  {
    "$sort":
    {
      "field": 1
    }
  }
]
```
