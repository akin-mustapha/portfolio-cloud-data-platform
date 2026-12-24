# README

## IAM role that GitHub Actions can assume

**Add the identity provider (once per account):**

Go to IAM → Identity providers → Add provider → OpenID Connect.

```txt
Provider URL: https://token.actions.githubusercontent.com
Audience: sts.amazonaws.com
```

```txt

aws iam create-open-id-connect-provider \
  --url https://token.actions.githubusercontent.com \
  --client-id-list sts.amazonaws.com
```

OpenIDConnectProviderArn": "arn:aws:iam::861580917950:oidc-provider/token.actions.githubusercontent.com

**Create the role:**

Go to IAM → Roles → Create role → Custom trust policy, and paste this, replacing the account ID, org and repo:

```json
{
	"Version": "2012-10-17",
	"Statement": [
		{
			"Effect": "Allow",
			"Principal": {
				"Federated": "arn:aws:iam::861580917950:oidc-provider/token.actions.githubusercontent.com"
			},
			"Action": "sts:AssumeRoleWithWebIdentity",
			"Condition": {
				"StringEquals": {
					"token.actions.githubusercontent.com:sub": [
				          "repo:akin-mustapha@62252572/portfolio-cloud-data-platform@1334632232:ref:refs/heads/master",
				          "repo:akin-mustapha@62252572/portfolio-cloud-data-platform@1334632232:ref:refs/heads/**"
				        ],
					"token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
				}
			}
		}
	]
}
```

**Add the permission:**

Create the role, then add this as an inline policy:

```json
{
	"Version": "2012-10-17",
	"Statement": [
		{
			"Effect": "Allow",
			"Action": "s3:PutObject",
			"Resource": "arn:aws:s3:::portfolio-dev-data-lake/resources/*"
		}
	]
}
```

**Save the ARN in GitHub:**

Copy the role ARN, then in your repo go to Settings → Secrets and variables → Actions, and add it as AWS_ROLE_ARN.

If you get Not authorized to perform sts:AssumeRoleWithWebIdentity, check the sub value first. It's case-sensitive, and some repos (notably newer ones) include numeric IDs, as in repo:my-org@123/my-repo@456:ref:refs/heads/master. It also changes if the job uses a GitHub environment, or if you switch to the pull_request trigger.
