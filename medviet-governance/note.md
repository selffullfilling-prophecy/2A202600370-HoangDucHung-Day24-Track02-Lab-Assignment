# Manual Notes

Các phần sau cần thao tác thủ công với tool hoặc hệ thống bên thứ ba nên chưa thể xác nhận 100% trong môi trường hiện tại:

1. `git-secrets`: máy hiện chưa có lệnh `git secrets`. Cần cài `git-secrets`, chạy `git secrets --install`, add các pattern trong README, sau đó copy `.github/hooks/pre-commit` vào `.git/hooks/pre-commit`.
2. `trufflehog`: máy hiện chưa có lệnh `trufflehog`. Cần cài TruffleHog rồi chạy `trufflehog git file://. --only-verified` để tạo/ghi lại kết quả scan history.
3. OPA CLI: máy hiện chưa có lệnh `opa`. Cần cài OPA rồi chạy policy test trong README với `policies/opa_policy.rego`.
4. Hạ tầng compliance thật: data localization, backup tại VN, DPO contact, consent store, CloudTrail/cloud audit logs và Prometheus/Grafana production alerting cần cấu hình trên cloud/org thực tế.
