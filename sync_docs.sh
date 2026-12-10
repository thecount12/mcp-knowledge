#!/usr/bin/env bash
set -euo pipefail

Base directory containing your cloned repositories

REPO_ROOT="{REPO_ROOT:-HOME/src}"
DOCS_OUT="./docs"
mkdir -p "$DOCS_OUT"/{lux,flux9,lumen9,pureC,aws}
link_if_exists() {
local src="$1"
local dest="$2"
if [ -f "$src" ]; then
ln -sf "src" "dest"
echo "Linked: src -> dest"
fi
}

1. Lux9 docs

for f in README.md SPEC.md AWS_API_GUIDE.md HTTP_REQUEST_GUIDE.md NDJSON.md NINEP.md LOAD.md FLOAT64_INTEGRATION.md; do
link_if_exists "\(REPO_ROOT/lux/\)f" "\(DOCS_OUT/lux/\)f"
done

2. flux9 docs

for f in README.md PLAN.md; do
link_if_exists "\(REPO_ROOT/flux9/\)f" "\(DOCS_OUT/flux9/\)f"
done

3. lumen9 docs

link_if_exists "\(REPO_ROOT/lumen9/README.md" "\)DOCS_OUT/lumen9/README.md"

4. pureC docs

for f in README.md AGENTS.md; do
link_if_exists "\(REPO_ROOT/pureC/\)f" "\(DOCS_OUT/pureC/\)f"
done

Create a starter AWS playbook if none exists yet

if [ ! -f "$DOCS_OUT/aws/PLAYBOOK.md" ]; then
cat << 'EOF' > "$DOCS_OUT/aws/PLAYBOOK.md"

Lux9 AWS Work Patterns


S3 with STS Temporary Credentials

Always pass sessionToken as the final optional argument when running inside IAM role environments:
• s3ListObjects(bucket, accessKey, secretKey, region, prefix, sessionToken)
• s3GetObject(bucket, key, accessKey, secretKey, region, sessionToken)
• s3PutObject(bucket, key, content, accessKey, secretKey, region, sessionToken)

Lambda Custom Runtime (Mangum)

Mount routes on Server(0) without calling server.start(), then pass to Mangum(server) from lib/mangum.lux.
EOF
echo "Created starter $DOCS_OUT/aws/PLAYBOOK.md"
fi
echo "Sync complete. Run 'python3 indexer.py' or POST /reindex to update SQLite."


