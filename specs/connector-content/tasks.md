# CONN-PORTAINER-AGENT-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Tasks run producer first; a checked task has landed.

- [x] T001 [US1] CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R001 Default content.
- [x] T002 [US2] CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R002 Declare access contracts for the competency reads of portainer-agent.
- [x] T003 [US1] CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R003 Served dispatch targets exist.
- [x] T004 [US1] CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R004 Kubernetes RBAC and Helm chart reads call served routes.
- [ ] T005 [US1] CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R005 Adopt scion-sdk 0.10.0 import paths. Size: S, 1 PR, 30 minutes.
- [x] T006 [US1] CONN-PORTAINER-AGENT-CONNECTOR-CONTENT-R006 Serve the scion-sdk 0.16 line: move the pin, relock, and bind the test.
