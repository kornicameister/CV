# iac/

CloudFormation stacks for one-time manual infrastructure setup. Not integrated with CI/CD.

## Stacks

### `oidc-bedrock.yml`

Creates a GitHub Actions OIDC identity provider and an IAM role that allows a CI translation job to call AWS Bedrock (Claude Haiku) for CV translation.

> The translation jobs are currently removed from `ci.yml` because the Polish CV is postponed. No workflow uses this role or the secrets below until the jobs are restored.

**Deploy (once):**

```bash
cp .env.example .env        # fill in real values
aws cloudformation deploy \
  --template-file iac/oidc-bedrock.yml \
  --stack-name cv-translator-oidc \
  --capabilities CAPABILITY_NAMED_IAM \
  --parameter-overrides $(cat iac/.env | tr '\n' ' ') \
  --profile <your-profile>
```

**Parameters** (set in `iac/.env`, never committed):

| Parameter | Description |
|---|---|
| `GitHubOrg` | GitHub user or org (e.g. `kornicameister`) |
| `GitHubRepo` | Repository name (e.g. `CV`) |
| `GitHubBranch` | Branch to trust (default: `master`) |
| `AwsAccountId` | Your AWS account ID |
| `BedrockRegion` | Region for Bedrock calls (default: `eu-central-1`) |
| `CreateOIDCProvider` | `true` first time; `false` if OIDC provider already exists |

`iac/.env` is gitignored — see `.env.example` for the template.

## GitHub Secrets Required

Needed only when the translation jobs are enabled. Add these in Settings → Secrets and variables → Actions:

| Secret | Value |
|---|---|
| `AWS_ROLE_ARN` | `arn:aws:iam::<AwsAccountId>:role/cv-translator-github-actions` |
| `AWS_BEDROCK_REGION` | `eu-central-1` |
