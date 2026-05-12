# NĐ13/2023 Compliance Checklist — MedViet AI Platform

## A. Data Localization
- [ ] Tất cả patient data lưu trên servers đặt tại Việt Nam
- [ ] Backup cũng phải ở trong lãnh thổ VN
- [ ] Log việc transfer data ra ngoài nếu có

## B. Explicit Consent
- [ ] Thu thập consent trước khi dùng data cho AI training
- [ ] Có mechanism để user rút consent (Right to Erasure)
- [ ] Lưu consent record với timestamp

## C. Breach Notification (72h)
- [ ] Có incident response plan
- [ ] Alert tự động khi phát hiện breach
- [ ] Quy trình báo cáo đến cơ quan có thẩm quyền trong 72h

## D. DPO Appointment
- [ ] Đã bổ nhiệm Data Protection Officer
- [ ] DPO có thể liên hệ tại: dpo@medviet.example

## E. Technical Controls (mapping từ requirements)
| NĐ13 Requirement | Technical Control | Status | Owner |
|-----------------|-------------------|--------|-------|
| Data minimization | PII anonymization pipeline (Presidio) | ✅ Done | AI Team |
| Access control | RBAC (Casbin) + ABAC (OPA) | ✅ Done | Platform Team |
| Encryption | AES-256-GCM envelope encryption for sensitive columns; TLS 1.3 at ingress/load balancer | ✅ Done locally / Infra pending | Infra Team |
| Audit logging | Structured API access logs with user, role, resource, action, decision, request_id; forward to SIEM/CloudTrail equivalent | 🚧 Design ready | Platform Team |
| Breach detection | Prometheus metrics for 401/403 spikes, anomalous export volume, failed decrypts; Grafana alerts to incident channel | 🚧 Design ready | Security Team |

## F. Technical Solution For Remaining Operational Items

### Audit logging
- Add FastAPI middleware to emit JSON access logs for every request.
- Include `timestamp`, `username`, `role`, `resource`, `action`, `status_code`, `client_ip`, `request_id`.
- Send logs to a centralized log sink with immutable retention and restricted admin access.
- Add quarterly review of raw PII access by admin users.

### Breach detection
- Export API counters to Prometheus: auth failures, denied RBAC decisions, bulk reads, delete attempts, decrypt failures.
- Configure Grafana alerts for abnormal spikes over rolling 5-minute and 1-hour windows.
- Connect alerts to incident response workflow and 72-hour NĐ13 notification checklist.

### Data localization and consent
- Host primary database, object storage and backups in VN regions/providers where contractually available.
- Store consent records with `patient_id`, consent scope, timestamp, source channel and revocation timestamp.
- Block AI training jobs from loading records with missing or revoked consent.
