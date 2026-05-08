# K8s-Artemis-Tuner Skill
Description: Specialized configurations for Artemis in K8s.

## Knowledge
- **Headless Services:** Use for Artemis to allow workers to discover individual broker nodes.
- **Persistence:** Always use `StorageClass` with `ReadWriteOnce` for the Postgres and Artemis data volumes.
- **Scaling:** When scaling workers, use Horizontal Pod Autoscaler (HPA) based on custom metrics (Queue Depth) rather than just CPU/RAM.

## Prompt Snippets
- "Generate a Helm chart that includes a Secret for the Artemis admin password."
- "Create a Dockerfile using python:3.12-slim that installs `uv` and syncs the lockfile."
