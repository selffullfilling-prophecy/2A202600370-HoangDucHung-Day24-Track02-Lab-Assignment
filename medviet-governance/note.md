# Manual Notes

Các phần tool local đã được xử lý:

1. `git-secrets`: đã cài hook, đăng ký pattern VN/AWS và chạy `git secrets --scan` không có finding.
2. `trufflehog`: đã chạy bằng `C:\Tools\trufflehog\trufflehog.exe git file://. --only-verified`, kết quả `verified_secrets=0`, `unverified_secrets=0`.
3. OPA CLI: đã chạy `opa check` và các eval case cho admin/ml_engineer/data_analyst/intern, kết quả đúng kỳ vọng.

Phần còn lại cần thao tác trên hệ thống/cloud thật:

1. Hạ tầng compliance thật: data localization, backup tại VN, DPO contact, consent store, CloudTrail/cloud audit logs và Prometheus/Grafana production alerting cần cấu hình trên cloud/org thực tế.
