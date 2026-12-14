# Archived GCS-queue design (2026-10-17)

An earlier draft used a GCS bucket (`gs://whop-factory-queue`) as the job queue
with jobs seeded manually via gsutil, code deployed via scp, and /opt/factory layout.

Archived because it doesn't fit the security policy: the main agent cannot hold
GCP credentials, so it could never push jobs itself — every batch would need the
owner to seed it by hand, killing autonomy. It also required editing yt_upload.py's
hardcoded token path.

The canonical design (parent dir) uses a GitHub repo as the queue: the agent pushes
jobs via the GitHub connector (no secrets), the VM pulls/pushes via deploy key,
and the code layout matches the pipeline's existing paths with zero code drift.
