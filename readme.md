# README

## Overview

Data platform to ingest trading212 portfolio data

**Board:** [Project Board](https://github.com/users/akin-mustapha/projects/13)

## Requirements

### Functional Requirements

______________________________________________________________________

**Trading 212 Data Lake:**

|ID|Milestone|Description|Acceptance criteria|Status|
|--|---------|-----------|-------------------|------|
|DL-001|v1.0.0|Account Summary: Ingestion|x|x|
|DL-002|v1.0.0|Portfolio Snapshot: Ingestion|x|x|
|DL-003|v1.0.0|Data Transformation|x|x|
|DL-004|v1.0.0|Data Processing|x|x|
|DL-005|v1.0.0|Data orchestration|x|x|
|DL-006|v1.0.0|Medallion data lake|x|x|
|DL-007|v1.0.0|Notification|x|x|

**Automation:**

______________________________________________________________________

|ID|Milestone|Description|Acceptance criteria|Status|
|--|---------|-----------|-------------------|------|
|AU-00|v1.0.0|DCA automation|x|x|
|AU-002|v1.0.0|DCA Notification|x|x|

### Nonfunctional Requirements

______________________________________________________________________

|ID|Milestone|Cateogry|Description|Acceptance criteria|Status|
|--|---------|--------|-----------|-------------------|------|
|NF-001|v1.0.0|Monitoring|Cloud watch Logs|x|x|
|NF-002|v1.0.0|Monitoring|Cloud watch Alarm|x|x|
|NF-003|v1.0.0|Security|Least Privilege Access|x|x|
|NF-004|v1.0.0|Security|Secret Manager to store api secrets|x|x|
|NF-005|v1.0.0|Maintainability|IAC - Terraform|x|x|
|NF-006|v1.0.0|Maintainability|CI/CD - GitAction|x|x|

## Architecture

![alt text](./docs/img/architecture-diagram-v1.0.0.png)

### Tech Stack

- Python
- React
- Terraform
- Docker
- AWS
- GitHub

**Infrastructure:**

- Event Schedular
- Lambda
- S3
- Glue Python Shell Job
- Glue Data Catalog
- Athena
- Cloud Watch Alarm
- Cloud Watch Log
- Cloud Watch Dashboard

## Design

**Design Here:**

## Setup and Installations

### Setup Python Environment

```bash
python3 -m venv .venv

touch requirements.txt
```

### Terraform Installation

[Terraform Docs](https://developer.hashicorp.com/terraform/docs)
[Step Function IAC](https://docs.aws.amazon.com/step-functions/latest/dg/terraform-sfn.html)

```txt
brew install tfenv
tfenv install latest
tfenv use latest
```

**Pin verson:** Update `terraform/environments/dev/main.tf`

**Set up State:**

```txt
# Versioned, private S3 bucket for state files
aws s3api create-bucket \
  --bucket t212-terraform-state-861580917950 \
  --region eu-west-1 \
  --create-bucket-configuration LocationConstraint=eu-west-1

aws s3api put-bucket-versioning \
  --bucket t212-terraform-state-861580917950 \
  --versioning-configuration Status=Enabled

aws s3api put-bucket-encryption \
  --bucket t212-terraform-state-861580917950 \
  --server-side-encryption-configuration '{
    "Rules": [{"ApplyServerSideEncryptionByDefault": {"SSEAlgorithm": "AES256"}}]
  }'

aws s3api put-public-access-block \
  --bucket t212-terraform-state-861580917950 \
  --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true

```

**Add Backend:**

**Initialize terraform:**

```txt
  cd terraform/environments/dev
  terraform init 
```

## Format md File

```sh
pip3 install mdformat

mdformat README.md
```

## Grafana Setup

- Create workspace
- Create AWS IAM Identity Center USER
- Make admin if need
- Sign in
- Add connection / data source