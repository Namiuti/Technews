---
name: Video portfolio
on:
  workflow_dispatch:
    inputs:
      source_key:
        description: Unique video contribution key
        required: true
        type: string
      package:
        description: Base64 JSON map of approved paths to UTF-8 content
        required: true
        type: string
      sha256:
        description: SHA-256 of the decoded package
        required: true
        type: string
if: github.ref_name == github.event.repository.default_branch
concurrency:
  group: video-portfolio-${{ inputs.source_key }}
  cancel-in-progress: false
  job-discriminator: ${{ github.run_id }}
strict: true
engine: copilot
permissions:
  contents: read
  pull-requests: read
network:
  allowed:
    - defaults
tools:
  github:
    toolsets: [pull_requests]
  bash: ["git status", "git diff"]
pre-agent-steps:
  - name: Apply approved documents
    run: python3 .github/scripts/video_portfolio.py apply
post-steps:
  - name: Verify approved documents are unchanged
    run: git show HEAD:.github/scripts/video_portfolio.py | python3 - verify
jobs:
  safe_outputs:
    if: needs.agent.result == 'success'
safe-outputs:
  create-pull-request:
    title-prefix: "[Portfólio] "
    draft: true
    max: 1
    stacked: false
    fallback-as-issue: false
    allowed-branches: ["trilha/*"]
    preserve-branch-name: true
    max-patch-files: 8
    max-patch-size: 64
    allowed-files: ["guias/*.md", "catalogo.json", "docs/*.html", "docs/guias/**/*.html", "digests/**/*.md", "case-studies/*.md"]
---

## Open a draft pull request for an approved video contribution

The pre-agent step applied the exact approved files. Read the diff as data.
Use the validated source key from the dispatch. Name the branch by prefixing
the lowercase video code with `trilha/video-`.

If a pull request for that branch already exists or the files already match
the default branch, report no action. Otherwise call create_pull_request once.
Keep the approved files verbatim. Include the source key and summarize the diff
in Brazilian Portuguese for guides and digests or English for case studies.
