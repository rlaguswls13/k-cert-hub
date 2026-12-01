#!/usr/bin/env python3
"""
Idempotently upgrade & expand AWS 3 updated certifications to 2025-2026 official codes:
  - certs/aws/soa-c02 -> SOA-C03 (CloudOps Engineer - Associate, 5 domains 22/22/22/18/16%, 100 -> 120 Qs)
  - certs/aws/dva-c02 -> DVA-C03 (Developer - Associate, 4 domains 30/26/22/22%, 85 -> 105 Qs)
  - certs/aws/sap-c02 -> SAP-C03 (Solutions Architect - Professional, 5 domains 25/25/20/15/15%, 90 -> 110 Qs)

Preserves existing base questions (filtering out previously appended new rounds) and rebuilds
SQLite DBs, schema_and_data.sql dumps, and *_rdb_export.json files.
"""
from __future__ import annotations

import json
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def q_item_soa(qno, dom_id, qtype_id, title, stem, opts, correct_idx, kw, expl, note):
    letters = ["A", "B", "C", "D", "E"]
    ans_lines = [f"{letters[i]}. {opts[i]}" for i in correct_idx]
    return {
        "round_id": 5,
        "question_no": qno,
        "domain_id": dom_id,
        "qtype_id": qtype_id,
        "select_count": len(correct_idx),
        "title": title,
        "question_text": stem,
        "options": opts,
        "correct_indices": correct_idx,
        "answer_text": "\n".join(ans_lines),
        "core_keywords": kw,
        "explanation": expl,
        "source": "SOA-C03 공식 Exam Guide 핵심문제",
        "escalation_note": note,
    }


def expand_soa():
    data_dir = ROOT / "certs/aws/soa-c02/data"
    jp = data_dir / "soa_c02_rdb_export.json"
    dbp = data_dir / "soa_c02_exam.db"
    sqlp = data_dir / "schema_and_data.sql"

    raw = json.loads(jp.read_text(encoding="utf-8"))
    base_rounds = [r for r in raw["rounds"] if int(r["round_id"]) <= 4]
    base_qs = [q for q in raw["questions"] if int(q["round_id"]) <= 4]

    new_domains = [
        (1, "MON_LOG_PERF", "Domain 1. 모니터링·로깅·교정 및 성능 최적화 (Monitoring, Logging & Performance)", 22,
         "CloudWatch Application Signals/Metrics/Logs/Synthetics/OAM, Compute Optimizer, Cost Allocation Tags, EBS gp3/ElastiCache 성능·비용 최적화"),
        (2, "REL_BC", "Domain 2. 안정성 및 비즈니스 연속성 (Reliability & Business Continuity)", 22,
         "EC2 Auto Scaling(Warm Pools/Predictive), RDS Multi-AZ/Proxy, AWS Backup Air-gapped Vault, Route 53 ARC/Failover, FIS"),
        (3, "DEP_AUTO", "Domain 3. 배포·프로비저닝 및 자동화 (Deployment, Provisioning & Automation)", 22,
         "CloudFormation(StackSets/Drift), EventBridge Scheduler, Systems Manager(Change Calendar/Fleet Manager/Patch), Image Builder"),
        (4, "NET_CDN", "Domain 4. 네트워킹 및 콘텐츠 전송 (Networking & Content Delivery)", 18,
         "Transit Gateway, VPC Lattice/PrivateLink, VPC Flow Logs/Reachability Analyzer, CloudFront OAC/Origin Shield, NACL vs SG"),
        (5, "SEC_COMP", "Domain 5. 보안 및 규정 준수 (Security & Compliance)", 16,
         "IAM Permission Boundaries, Access Analyzer, AWS Config Conformance Packs, KMS/Secrets Manager, GuardDuty/Inspector"),
    ]
    dom_map_obj = {
        d[0]: {"domain_id": d[0], "domain_code": d[1], "domain_name": d[2], "weight_pct": d[3], "description": d[4]}
        for d in new_domains
    }
    remap = {1: 1, 2: 2, 3: 3, 4: 5, 5: 4, 6: 1}
    for q in base_qs:
        new_did = remap.get(int(q["domain_id"]), 1)
        d = dom_map_obj[new_did]
        q["domain_id"] = new_did
        q["domain_code"] = d["domain_code"]
        q["domain_name"] = d["domain_name"]
        q["weight_pct"] = d["weight_pct"]

    round5_meta = {
        "round_id": 5,
        "round_code": "SOA_C03_CLOUDOPS",
        "round_title": "Round 5 · SOA-C03 CloudOps 신규 도메인 핵심 (20선)",
        "exam_year": 2026,
        "agency": "AWS Exam Guide (SOA-C03)",
        "key_trend": "SOA-C03 5대 도메인(22/22/22/18/16%) 개편 반영: Application Signals, Change Calendar, Air-gapped Backup, FIS, CloudFront OAC, Config Conformance Packs",
    }

    r5_qs = [
        q_item_soa(1, 1, 1, "[SOA-C03 #1] CloudWatch Application Signals 기반 APM SLO 추적",
                   "A CloudOps engineer manages microservices on Amazon EKS and wants automatic application topology discovery, P99 latency metrics, and SLO burn-rate alerts without manually writing custom metrics.\n\nWhich AWS feature meets this requirement?",
                   ["Amazon CloudWatch Application Signals", "AWS CloudTrail Insights", "Amazon Inspector Agent", "AWS Resource Explorer"],
                   [0], "CloudWatch Application Signals, APM, SLO, OpenTelemetry",
                   "정답: A\n• CloudWatch Application Signals는 추가 커스텀 지표 작성 없이 서비스 토폴로지, 표준화된 RED 메트릭(호출 수·오류·지연시간)과 SLO(Service Level Objective) 소진율 알림을 자동 제공합니다.\n• CloudTrail Insights는 API 비정상 탐지, Inspector는 취약점 스캔 도구입니다.",
                   "SOA-C03 D1(22%) — 최신 CloudWatch APM/SLO 관리"),
        q_item_soa(2, 1, 1, "[SOA-C03 #2] CloudWatch OAM(Observability Access Manager) 멀티어카운트 통합",
                   "An enterprise operates 25 AWS member accounts in AWS Organizations and wants a centralized monitoring account to view CloudWatch Logs, Metrics, and X-Ray traces from all source accounts seamlessly.\n\nWhich configuration should the CloudOps engineer implement?",
                   ["Create an IAM User with AdministratorAccess in each account.", "Configure CloudWatch cross-account observability using OAM links from source accounts to a central sink.", "Export all CloudWatch logs to Glacier Deep Archive every hour.", "Deploy a NAT Gateway in every member account pointing to the hub VPC."],
                   [1], "CloudWatch OAM, Cross-Account Observability, Sink, Link",
                   "정답: B\n• CloudWatch Observability Access Manager(OAM)에서 중앙 모니터링 계정에 Sink를 생성하고 AWS Organizations 기반 Link를 연결하면 로그·메트릭·X-Ray 추적을 복제 비용 없이 단일 콘솔에서 조회할 수 있습니다.",
                   "SOA-C03 D1(22%) — 멀티어카운트 중앙 관측성(OAM)"),
        q_item_soa(3, 1, 1, "[SOA-C03 #3] AWS Compute Optimizer 기반 EBS/EC2 성능·비용 동시 최적화",
                   "CloudOps 팀이 프로덕션 EC2 및 EBS 볼륨의 CPU·메모리·IOPS 과다 할당을 분석해 다운사이징 권고안을 받고자 합니다. 메모리 지표까지 반영한 정확한 권고를 얻기 위해 추가로 수행해야 할 작업은?",
                   ["모든 인스턴스에 CloudWatch Agent를 설치해 메모리 메트릭(mem_used_percent) 수집 활성화", "EC2 Instance Metadata Service v1(IMDSv1) 강제 전환", "모든 EBS 볼륨 스냅샷을 S3 Glacier로 이동", "Trusted Advisor 무료 기본 체크만 활성화"],
                   [0], "Compute Optimizer, CloudWatch Agent, Rightsizing, 메모리 지표",
                   "정답: A\n• Compute Optimizer는 기본적으로 하이퍼바이저 CPU/네트워크만 보며, 인스턴스 OS 내부의 메모리 사용량까지 반영하려면 CloudWatch Agent를 통해 메모리 메트릭을 CloudWatch에 적재해야 합니다.",
                   "SOA-C03 D1(22%) — 구 D6 비용/성능이 D1으로 통합됨"),
        q_item_soa(4, 1, 2, "[SOA-C03 #4] CloudWatch Logs 민감정보 마스킹 및 Live Tail 분석 (2개 선택)",
                   "A CloudOps engineer must prevent credit card numbers and SSNs from being stored unmasked in Amazon CloudWatch Logs, while also monitoring live log streams during an incident.\n\nWhich TWO actions meet these requirements?",
                   ["Attach a CloudWatch Logs data protection policy to mask sensitive PII.", "Use CloudWatch Logs Live Tail to inspect incoming log events in real time.", "Replace CloudWatch Logs with Amazon Route 53 query logs.", "Enable S3 Object Lock on the CloudWatch agent binary.", "Disable IAM permissions for CloudWatch Log Groups."],
                   [0, 1], "CloudWatch Logs Data Protection, PII 마스킹, Live Tail",
                   "정답: A, B\n• CloudWatch Logs Data Protection Policy를 적용하면 신용카드·주민번호/SSN 등 민감 패턴을 자동 감지·마스킹(또는 감사)할 수 있으며, Live Tail로 장애 중 실시간 로그 스트림을 필터링해 추적할 수 있습니다.",
                   "SOA-C03 D1(22%) — 로그 보안 + 실시간 트러블슈팅"),
        q_item_soa(5, 2, 1, "[SOA-C03 #5] AWS Backup Logically Air-Gapped Vault 랜섬웨어 방어",
                   "계정 관리자가 탈취되는 최악의 랜섬웨어 침해 시에도 백업 복구 시점을 삭제하거나 암호화 키를 조작할 수 없도록, AWS가 관리하는 격리형 백업 볼트에 불변 백업을 보관하고 타 계정으로 안전하게 복구 공유하려면?",
                   ["Standard EFS Lifecycle Policy 적용", "AWS Backup Logically Air-Gapped Vault(WORM + AWS 소유 KMS 키 격리) 생성 및 RAM 공유", "EC2 인스턴스 스토어 볼륨 스냅샷 예약", "S3 Transfer Acceleration 활성화"],
                   [1], "AWS Backup, Logically Air-Gapped Vault, Ransomware, RAM",
                   "정답: B\n• AWS Backup Logically Air-Gapped Vault는 기본적으로 Vault Lock(불변성)이 활성화되며 AWS 소유 KMS 키로 격리 저장되어 계정 탈취 시에도 조기 삭제가 불가능하고, AWS RAM을 통해 클린 룸 계정으로 안전하게 복구 공유할 수 있습니다.",
                   "SOA-C03 D2(22%) — 최신 CloudOps 데이터 복원력"),
        q_item_soa(6, 2, 1, "[SOA-C03 #6] AWS Fault Injection Service(FIS)를 통한 장애 복원력 검증",
                   "프로덕션 전환 전 Auto Scaling Group과 Aurora Multi-AZ가 단일 AZ 장애 및 인위적 API 스로틀링 상황에서 설계된 RTO 내에 자동 복구되는지 안전하게 카오스 실험으로 검증하려는 경우 가장 적합한 AWS 서비스는?",
                   ["AWS Fault Injection Service (FIS)", "AWS Snowball Edge", "AWS Artifact", "Amazon AppFlow"],
                   [0], "AWS FIS, Chaos Engineering, Fault Injection, Stop Condition",
                   "정답: A\n• AWS FIS는 제어된 장애 주입(AZ 중단 시뮬레이션, EC2 강제 종료, CPU/네트워크 지연, API 오류)을 수행하고 CloudWatch Alarm 기반 Stop Condition으로 안전하게 실험을 중단하며 복원력을 검증합니다.",
                   "SOA-C03 D2(22%) — 장애 주입(Chaos Testing) 실무"),
        q_item_soa(7, 2, 1, "[SOA-C03 #7] Amazon RDS Proxy로 Lambda 서버리스 연결 폭주 완화",
                   "트래픽 급증 시 수천 개의 AWS Lambda 함수가 Aurora PostgreSQL DB에 동시 연결하면서 `too many connections` 오류가 발생합니다. 애플리케이션 로직 변경을 최소화해 커넥션 풀링을 제공하고 장애조치 시간을 단축하려면?",
                   ["Lambda 동시성을 1로 영구 제한", "Amazon RDS Proxy 배포 후 Lambda가 Proxy 엔드포인트에 연결하도록 구성", "Aurora DB 파라미터 max_connections를 1,000,000으로 상향", "CloudFront Cache TTL을 0초로 설정"],
                   [1], "RDS Proxy, Connection Pooling, Lambda, 장애조치 단축",
                   "정답: B\n• RDS Proxy는 데이터베이스 연결을 풀링·재사용해 Lambda 동시 호출로 인한 연결 고갈을 막고, Multi-AZ 장애조치 시 유휴 대기 없이 빠른 재연결을 지원합니다.",
                   "SOA-C03 D2(22%) — DB 연결 안정성 및 고가용성"),
        q_item_soa(8, 2, 2, "[SOA-C03 #8] Route 53 ARC Zonal Shift · Zonal Autoshift 활용 (2개 선택)",
                   "A financial workload runs across three Availability Zones behind an Application Load Balancer with cross-zone load balancing disabled. The CloudOps team wants both manual fast traffic evacuation from an impaired AZ and automated AWS-triggered traffic shifting during AWS-detected AZ issues.\n\nWhich TWO features should the team configure?",
                   ["Amazon Route 53 Application Recovery Controller (ARC) Zonal Shift", "Amazon Route 53 ARC Zonal Autoshift", "S3 Cross-Region Replication", "AWS Direct Connect Gateway", "EC2 Dedicated Host placement"],
                   [0, 1], "Route 53 ARC, Zonal Shift, Zonal Autoshift, ALB, 회색 장애",
                   "정답: A, B\n• Route 53 ARC Zonal Shift는 운영자가 장애 의심 AZ의 트래픽을 수십 초 내 타 정상 AZ로 대피시키며, Zonal Autoshift는 AWS가 AZ 이상 징후를 감지할 때 Practice Run 검증을 거쳐 자동으로 트래픽을 이동시킵니다.",
                   "SOA-C03 D2(22%) — 회색 장애(Gray Failure) AZ 격리"),
        q_item_soa(9, 3, 1, "[SOA-C03 #9] AWS Systems Manager Change Calendar로 변경 동결 제어",
                   "연말 대규모 쇼핑 이벤트 기간(Change Freeze) 동안 Systems Manager Automation Runbook이나 CI/CD 파이프라인이 실수로 프로덕션 인스턴스 패치·재부팅을 실행하지 못하도록 일정 기반 차단 게이트를 운영하려면?",
                   ["AWS Systems Manager Change Calendar를 CLOSED 상태로 이벤트 등록 및 Runbook 선행 조건 연동", "IAM Root 사용자 비밀번호 매일 변경", "VPC Security Group 모든 아웃바운드 포트 차단", "S3 Glacier Vault Lock 적용"],
                   [0], "SSM Change Calendar, Automation, Change Freeze",
                   "정답: A\n• SSM Change Calendar는 허용(OPEN)/동결(CLOSED) 시간대를 캘린더(.ics)로 관리하며, Automation Runbook·배포 파이프라인이 Change Calendar 상태를 확인해 동결 기간의 변경 작업을 자동 차단합니다.",
                   "SOA-C03 D3(22%) — 안전 배포 및 변경 통제 자동화"),
        q_item_soa(10, 3, 1, "[SOA-C03 #10] CloudFormation Drift Detection & Import로 수동 변경 정합성 복구",
                   "개발자가 장애 복구 중 콘솔에서 EC2 Security Group 규칙을 직접 수정한 뒤 CloudFormation 스택과 실제 인프라 상태가 어긋났습니다. 차이점을 식별하고 안전하게 관리 상태를 동기화하는 표준 절차는?",
                   ["스택 삭제 후 재배포", "Detect drift로 차이(Drift) 식별 후 템플릿/리소스 Import 또는 매개변수 업데이트 적용", "EC2 인스턴스 Terminate 실행", "CloudTrail 로그 삭제"],
                   [1], "CloudFormation Drift Detection, Stack Import, IaC 정합성",
                   "정답: B\n• CloudFormation Drift Detection은 템플릿과 실제 리소스 속성 간의 차이를 감지해 주며, 콘솔 변경 사항을 템플릿에 반영하거나 스택 업데이트/리소스 Import로 다운타임 없이 IaC 정합성을 복구할 수 있습니다.",
                   "SOA-C03 D3(22%) — IaC 드리프트 탐지 및 교정"),
        q_item_soa(11, 3, 1, "[SOA-C03 #11] Amazon EventBridge Scheduler로 수백만 일회성·반복 작업 실행",
                   "배치 서버 유지보수 부담 없이 타임존·서머타임(DST)을 자동 인식해 수십만 건의 동적 일회성 알림 및 일일 배치 작업을 1분 단위 오차 없이 Lambda·SQS·Step Functions로 전달하려면?",
                   ["Amazon EventBridge Scheduler", "EC2 t3.micro 크론탭 단일 서버", "AWS CloudHSM", "Amazon Athena"],
                   [0], "EventBridge Scheduler, Cron, 일회성 스케줄, DST",
                   "정답: A\n• EventBridge Scheduler는 타임존·서머타임을 네이티브 지원하며 대규모 일회성/반복 스케줄과 지수 백오프 재시도·DLQ를 관리형으로 제공합니다.",
                   "SOA-C03 D3(22%) — 서버리스 스케줄링 자동화"),
        q_item_soa(12, 3, 2, "[SOA-C03 #12] EC2 Image Builder 골든 AMI 파이프라인 자동화 (2개 선택)",
                   "A CloudOps team needs to produce hardened Linux and Windows Golden AMIs monthly, validate CIS benchmarks using automated tests, and distribute the encrypted AMIs to two AWS Regions and multiple organizational OUs.\n\nWhich TWO capabilities of EC2 Image Builder support this workflow?",
                   ["Define a Component/Recipe and Test component that runs validation before AMI publication.", "Configure Distribution settings to encrypt and copy AMIs to target Regions and OUs automatically.", "Use Image Builder as a relational OLTP database.", "Replace VPC peering with Image Builder pipelines.", "Disable KMS key rotation across all Regions."],
                   [0, 1], "EC2 Image Builder, Golden AMI, Distribution Settings, CIS",
                   "정답: A, B\n• EC2 Image Builder는 Build·Test 컴포넌트를 포함한 파이프라인으로 취약점·CIS 검증을 수행하고, Distribution 설정으로 멀티 리전·OU 단위 KMS 암호화 AMI 자동 배포를 지원합니다.",
                   "SOA-C03 D3(22%) — 이미지 빌드·테스트·배포 자동화"),
        q_item_soa(13, 4, 1, "[SOA-C03 #13] Amazon CloudFront Origin Access Control(OAC)으로 S3 비공개 보호",
                   "정적 웹 자산을 제공하는 비공개 S3 버킷이 KMS(SSE-KMS)로 암호화되어 있습니다. CloudFront 배포를 통해서만 S3 객체에 접근하게 강제하고 SSE-KMS 복호화를 공식 권장 방식으로 지원하려면?",
                   ["S3 버킷 퍼블릭 읽기 ACL 활성화", "CloudFront Origin Access Control(OAC) 구성 및 S3 버킷 정책·KMS 키 정책에 CloudFront 서비스 주체 허용", "레거시 OAI 사용 및 SSE-KMS 비활성화", "S3 Static Website Hosting 엔드포인트 직접 노출"],
                   [1], "CloudFront OAC, SSE-KMS, S3 Origin 보안",
                   "정답: B\n• 레거시 OAI와 달리 CloudFront OAC(Origin Access Control)는 SSE-KMS 암호화 버킷 및 모든 AWS 리전, S3 동적 요청 서명을 공식 지원합니다.",
                   "SOA-C03 D4(18%) — OAI → OAC 전환 필수 지식"),
        q_item_soa(14, 4, 1, "[SOA-C03 #14] VPC Reachability Analyzer로 네트워크 차단 구간 즉시 진단",
                   "프라이빗 서브넷 EC2에서 인터페이스 VPC 엔드포인트(PrivateLink)로 통신이 되지 않습니다. 트래픽 패킷을 실제 전송하지 않고 라우팅 테이블·NACL·Security Group·엔드포인트 정책 경로를 정적 모델링해 정확히 어느 규칙이 차단하는지 찾으려면?",
                   ["VPC Reachability Analyzer 실행", "EC2 인스턴스 SSH 접속 후 ping 루프 실행", "AWS Budgets 알림 설정", "S3 Inventory 활성화"],
                   [0], "VPC Reachability Analyzer, 네트워크 트러블슈팅, SG/NACL",
                   "정답: A\n• VPC Reachability Analyzer는 패킷을 실제로 보내지 않고 제어 평면 구성을 분석해 출발지-목적지 간 도달 가능 여부와 차단 중인 SG/NACL/라우팅 테이블 ID를 핀포인트로 찾아줍니다.",
                   "SOA-C03 D4(18%) — 제어 평면 경로 진단 도구"),
        q_item_soa(15, 4, 1, "[SOA-C03 #15] CloudFront Origin Shield로 오리진 부하 및 캐시 적중률 개선",
                   "전 세계 CloudFront 엣지 로케이션에서 다수의 지역 엣지 캐시(REC)가 동일한 동적 데이터를 오리진 ALB로 동시 요청해 오리진 부하가 급증합니다. 단일 통합 캐싱 계층을 추가해 캐시 적중률(Cache Hit Ratio)을 높이려면?",
                   ["CloudFront Origin Shield 활성화", "Route 53 TTL을 1초로 설정", "모든 엣지 로케이션을 Price Class 100으로 축소", "ALB Health Check 간격을 5초로 단축"],
                   [0], "CloudFront Origin Shield, Cache Hit Ratio, 오리진 보호",
                   "정답: A\n• CloudFront Origin Shield는 리전 엣지 캐시 앞단에 추가 중앙 캐싱 계층을 두어 여러 REC의 동일 요청을 1회 오리진 요청으로 병합(Collapse)해 오리진 부하를 줄여줍니다.",
                   "SOA-C03 D4(18%) — CDN 다층 캐싱 아키텍처"),
        q_item_soa(16, 4, 2, "[SOA-C03 #16] VPC Gateway Endpoint vs Interface Endpoint(PrivateLink) 트러블슈팅 (2개 선택)",
                   "A private EC2 instance must access Amazon S3 without traversing the internet AND must also consume an internal REST service hosted on an NLB in another VPC with overlapping CIDR blocks.\n\nWhich TWO endpoints should the CloudOps engineer configure?",
                   ["Configure a Gateway VPC Endpoint for Amazon S3 in the private subnet route table.", "Configure a PrivateLink Interface VPC Endpoint pointing to the NLB Endpoint Service.", "Use VPC Peering between overlapping CIDR VPCs.", "Assign Elastic IPs to private subnet instances without an IGW.", "Route S3 traffic through a single NAT Gateway in a public subnet to eliminate costs."],
                   [0, 1], "Gateway Endpoint, PrivateLink, Overlapping CIDR, S3",
                   "정답: A, B\n• S3는 무료 Gateway VPC Endpoint를 라우팅 테이블에 연결해 인터넷 경유 없이 접근할 수 있으며, CIDR이 중첩(Overlapping)된 타 VPC의 NLB 서비스는 PrivateLink Interface Endpoint로 연결할 수 있습니다(VPC Peering은 중첩 CIDR 불가).",
                   "SOA-C03 D4(18%) — S3 Gateway vs PrivateLink 비교"),
        q_item_soa(17, 5, 1, "[SOA-C03 #17] AWS Config Conformance Packs로 전사 규정 준수 패키징 배포",
                   "조직 내 수십 개 AWS 계정에 PCI-DSS 또는 내부 보안 표준에 따른 20개 AWS Config 규칙과 자동 교정(Remediation) SSM Runbook을 단일 YAML 템플릿 패키지로 일괄 배포하고 준수 점수를 추적하려면?",
                   ["AWS Config Conformance Packs 배포 (Organizational Conformance Pack)", "각 계정에 IAM Access Key CSV 배포", "CloudWatch Logs Retention을 1일로 설정", "EC2 UserData에 규정 준수 텍스트 저장"],
                   [0], "AWS Config Conformance Packs, 자동 교정, Organizations",
                   "정답: A\n• AWS Config Conformance Pack은 Config 규칙과 자동 교정 조치를 하나의 YAML 패키지로 묶어 단일 계정 또는 Organizations 전체 계정에 일괄 배포·집계합니다.",
                   "SOA-C03 D5(16%) — 규정 준수 코드화(Compliance as Code)"),
        q_item_soa(18, 5, 1, "[SOA-C03 #18] IAM Access Analyzer로 미사용 권한 및 외부 공유 탐지·최소권한 정책 생성",
                   "프로덕션 운영 Role에 과도한 `*:*` 권한이 남아 있습니다. 과거 90일간의 CloudTrail 실제 API 호출 이력을 분석해 실제로 사용한 액션만 포함한 최소 권한(Least Privilege) IAM 정책 초안을 자동 생성하고, 외부 S3/KMS 공유 여부를 검사하려면?",
                   ["IAM Access Analyzer 정책 생성(Policy Generation) 및 외부/미사용 액세스 분석기 활성화", "AWS WAF Rate-based Rule 활성화", "S3 Transfer Acceleration 켜기", "EC2 Placement Group을 Cluster로 변경"],
                   [0], "IAM Access Analyzer, Policy Generation, Least Privilege",
                   "정답: A\n• IAM Access Analyzer는 CloudTrail 활동 기반으로 최소 권한 정책 초안을 자동 생성하며, 외부 엔티티에 공유된 리소스 및 미사용 역할/자격증명을 지속 식별합니다.",
                   "SOA-C03 D5(16%) — 최소 권한 자동화 실무"),
        q_item_soa(19, 5, 1, "[SOA-C03 #19] AWS Secrets Manager 자동 교체(Rotation) 및 VPC 내 안전한 조회",
                   "외부 인터넷 연결이 차단된 프라이빗 서브넷 애플리케이션이 Amazon RDS 자격증명을 코드 하드코딩 없이 30일마다 자동 교체하면서 조회해야 합니다. 가장 안전한 구성은?",
                   ["AWS Secrets Manager 30일 자동 교체 구성 + Secrets Manager Interface VPC Endpoint 경유 조회", "Secrets Manager JSON을 S3 퍼블릭 버킷에 업로드", "SSM Parameter Store Standard String 평문 저장", "EC2 AMI 설명란에 비밀번호 기록"],
                   [0], "Secrets Manager, Auto Rotation, VPC Interface Endpoint",
                   "정답: A\n• Secrets Manager는 네이티브 RDS 비밀번호 자동 교체(Lambda rotation)를 제공하며, 프라이빗 서브넷에서는 Interface VPC Endpoint(PrivateLink)를 통해 인터넷 경유 없이 안전하게 비밀을 조회합니다.",
                   "SOA-C03 D5(16%) — 비밀 관리 및 프라이빗 네트워크 연동"),
        q_item_soa(20, 5, 2, "[SOA-C03 #20] CloudTrail Insights 및 S3 Object Lock으로 감사 로그 무결성 보장 (2개 선택)",
                   "A security audit requires detecting unusual spikes in IAM or KMS API activity automatically and guaranteeing that archived CloudTrail logs in Amazon S3 cannot be deleted or modified even by the root user for 7 years.\n\nWhich TWO actions meet these requirements?",
                   ["Enable AWS CloudTrail Insights on the organization trail.", "Enable S3 Object Lock in Compliance mode with a 7-year retention period on the archive S3 bucket.", "Configure S3 Versioning only without Object Lock.", "Switch CloudTrail logs from S3 to EC2 instance store.", "Disable CloudTrail log file validation."],
                   [0, 1], "CloudTrail Insights, S3 Object Lock Compliance Mode, 감사 무결성",
                   "정답: A, B\n• CloudTrail Insights는 관리 이벤트의 비정상 급증(Call/Error rate spike)을 자동 탐지하며, S3 Object Lock Compliance 모드는 루트 사용자를 포함한 누구도 보존 기간(7년) 만료 전 객체 삭제·변조를 불가능하게 합니다.",
                   "SOA-C03 D5(16%) — 비정상 API 탐지 + WORM 감사 보존"),
    ]

    all_rounds = base_rounds + [round5_meta]
    all_qs = []
    for q in base_qs + r5_qs:
        d = dom_map_obj[int(q["domain_id"])]
        qt = raw["qtypes"][int(q["qtype_id"]) - 1]
        r_obj = round5_meta if q["round_id"] == 5 else next(r for r in base_rounds if r["round_id"] == q["round_id"])
        q_copy = dict(q)
        q_copy["round_code"] = r_obj["round_code"]
        q_copy["round_title"] = r_obj["round_title"]
        q_copy["exam_year"] = r_obj["exam_year"]
        q_copy["agency"] = r_obj["agency"]
        q_copy["domain_code"] = d["domain_code"]
        q_copy["domain_name"] = d["domain_name"]
        q_copy["weight_pct"] = d["weight_pct"]
        q_copy["qtype_code"] = qt["qtype_code"]
        q_copy["qtype_name"] = qt["qtype_name"]
        all_qs.append(q_copy)

    for idx, q in enumerate(all_qs, start=1):
        q["question_id"] = idx

    total_q = len(all_qs)
    analytics = []
    for d in new_domains:
        did = d[0]
        dqs = [q for q in all_qs if q["domain_id"] == did]
        kw_cnt = Counter(kw.strip() for q in dqs for kw in q["core_keywords"].split(",") if kw.strip())
        analytics.append({
            "domain_id": did,
            "domain_name": d[2],
            "official_weight_pct": d[3],
            "total_questions": len(dqs),
            "share_pct": round(len(dqs) * 100.0 / total_q, 1),
            "single_count": sum(1 for q in dqs if q["select_count"] == 1),
            "multi_count": sum(1 for q in dqs if q["select_count"] > 1),
            "round_appearances": len({q["round_id"] for q in dqs}),
            "primary_topics": ", ".join(k for k, _ in kw_cnt.most_common(5)),
        })

    if dbp.exists():
        dbp.unlink()
    conn = sqlite3.connect(dbp)
    conn.executescript("""
        CREATE TABLE exam_rounds (round_id INTEGER PRIMARY KEY, round_code TEXT NOT NULL UNIQUE, round_title TEXT NOT NULL, exam_year INTEGER NOT NULL, agency TEXT NOT NULL, key_trend TEXT NOT NULL);
        CREATE TABLE categories_domain (domain_id INTEGER PRIMARY KEY, domain_code TEXT NOT NULL UNIQUE, domain_name TEXT NOT NULL, weight_pct INTEGER NOT NULL, description TEXT NOT NULL);
        CREATE TABLE categories_qtype (qtype_id INTEGER PRIMARY KEY, qtype_code TEXT NOT NULL UNIQUE, qtype_name TEXT NOT NULL, description TEXT NOT NULL);
        CREATE TABLE questions (question_id INTEGER PRIMARY KEY AUTOINCREMENT, round_id INTEGER NOT NULL REFERENCES exam_rounds(round_id), question_no INTEGER NOT NULL, domain_id INTEGER NOT NULL REFERENCES categories_domain(domain_id), qtype_id INTEGER NOT NULL REFERENCES categories_qtype(qtype_id), select_count INTEGER NOT NULL, title TEXT NOT NULL, question_text TEXT NOT NULL, options_json TEXT NOT NULL, correct_indices_json TEXT NOT NULL, answer_text TEXT NOT NULL, core_keywords TEXT NOT NULL, explanation TEXT NOT NULL, source TEXT NOT NULL, escalation_note TEXT NOT NULL, UNIQUE(round_id, question_no));
        CREATE TABLE domain_analytics (domain_id INTEGER PRIMARY KEY REFERENCES categories_domain(domain_id), domain_name TEXT NOT NULL, official_weight_pct INTEGER NOT NULL, total_questions INTEGER NOT NULL, share_pct REAL NOT NULL, single_count INTEGER NOT NULL, multi_count INTEGER NOT NULL, round_appearances INTEGER NOT NULL, primary_topics TEXT NOT NULL);
    """)
    conn.executemany("INSERT INTO exam_rounds VALUES (?,?,?,?,?,?)", [(r["round_id"], r["round_code"], r["round_title"], r["exam_year"], r["agency"], r["key_trend"]) for r in all_rounds])
    conn.executemany("INSERT INTO categories_domain VALUES (?,?,?,?,?)", new_domains)
    conn.executemany("INSERT INTO categories_qtype VALUES (?,?,?,?)", [(qt["qtype_id"], qt["qtype_code"], qt["qtype_name"], qt["description"]) for qt in raw["qtypes"]])
    conn.executemany(
        "INSERT INTO questions (question_id, round_id, question_no, domain_id, qtype_id, select_count, title, question_text, options_json, correct_indices_json, answer_text, core_keywords, explanation, source, escalation_note) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(q["question_id"], q["round_id"], q["question_no"], q["domain_id"], q["qtype_id"], q["select_count"], q["title"], q["question_text"], json.dumps(q["options"], ensure_ascii=False), json.dumps(q["correct_indices"]), q["answer_text"], q["core_keywords"], q["explanation"], q["source"], q["escalation_note"]) for q in all_qs]
    )
    conn.executemany("INSERT INTO domain_analytics VALUES (?,?,?,?,?,?,?,?,?)", [(a["domain_id"], a["domain_name"], a["official_weight_pct"], a["total_questions"], a["share_pct"], a["single_count"], a["multi_count"], a["round_appearances"], a["primary_topics"]) for a in analytics])
    conn.commit()
    with open(sqlp, "w", encoding="utf-8") as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")
    conn.close()

    out = {
        "meta": {
            "cert_id": "aws-soa-c02",
            "exam_code": "SOA-C03",
            "legacy_code": "SOA-C02 (2025.09.29 폐지)",
            "title": "AWS Certified CloudOps Engineer - Associate (SOA-C03 · 구 SOA-C02) RDB",
            "level": "Associate",
            "cert_group": "AWS 클라우드 자격",
            "exam_stage": "필기",
            "exam_format": "객관식 단일/복수선택 65문항 · 130분 · 합격 720/1000점 (5대 도메인 개편)",
            "rounds_count": len(all_rounds),
            "questions_count": total_q,
            "domains_count": len(new_domains),
            "sources_summary": {
                "AWS Official Sample Questions PDF": 10,
                "Exam Guide 도메인 핵심문제": 30,
                "MIT Open Bank": 60,
                "SOA-C03 CloudOps 신규 도메인 핵심": 20,
            },
            "updated_at": "2026-12-02",
        },
        "rounds": all_rounds,
        "domains": [dom_map_obj[d[0]] for d in new_domains],
        "qtypes": raw["qtypes"],
        "analytics": analytics,
        "questions": all_qs,
    }
    jp.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"SOA-C03 expanded: {len(all_rounds)} rounds, {total_q} questions, 5 domains")


def q_item_dva(qno, dom_id, is_multi, title, stem, opts, correct_keys, kw, expl, code_or_log=""):
    opt_objs = [{"key": ["A", "B", "C", "D", "E"][i], "text": t} for i, t in enumerate(opts)]
    ans_lines = [f"{o['key']}) {o['text']}" for o in opt_objs if o["key"] in correct_keys]
    return {
        "round_id": 5,
        "question_no": qno,
        "domain_id": dom_id,
        "qtype_id": 2 if is_multi else 1,
        "is_multi_select": is_multi,
        "select_count": len(correct_keys),
        "title": title,
        "question_text": stem,
        "code_or_log": code_or_log,
        "options": opt_objs,
        "correct_keys": correct_keys,
        "answer_text": "\n".join(ans_lines),
        "core_keywords": kw,
        "explanation": expl,
        "source": "DVA-C03 공식 Exam Guide 핵심문제",
    }


def expand_dva():
    data_dir = ROOT / "certs/aws/dva-c02/data"
    jp = data_dir / "dva_c02_rdb_export.json"
    dbp = data_dir / "dva_c02_exam.db"
    sqlp = data_dir / "schema_and_data.sql"

    raw = json.loads(jp.read_text(encoding="utf-8"))
    base_rounds = [r for r in raw["rounds"] if int(r["round_id"]) <= 4]
    base_qs = [q for q in raw["questions"] if int(q["round_id"]) <= 4]

    new_domains = [
        (1, "D1_DEV", "Domain 1: Development with AWS Services (30%)", 30,
         "AWS Lambda, API Gateway, DynamoDB, Bedrock SDK, EventBridge, Step Functions 기반 서버리스 및 AI 통합 개발"),
        (2, "D2_SEC", "Domain 2: Security (26%)", 26,
         "IAM STS/Role, Cognito, KMS, Secrets Manager, Bedrock Guardrails, API Gateway Authorizer 보안 구현"),
        (3, "D3_TEST_DEP", "Domain 3: Testing and Deployment (22%)", 22,
         "AWS SAM, CloudFormation, CodePipeline, CodeDeploy, AppConfig Feature Flags, Q Developer·Unit/Integration 테스트"),
        (4, "D4_TROUBLE_OPT", "Domain 4: Troubleshooting and Optimization (22%)", 22,
         "CloudWatch Logs Insights/EMF/X-Ray, AWS Lambda SnapStart/Powertools, DynamoDB DAX/GSI 최적화 및 디버깅"),
    ]
    dom_map_obj = {
        d[0]: {"domain_id": d[0], "domain_code": d[1], "domain_name": d[2], "weight_pct": d[3], "description": d[4]}
        for d in new_domains
    }
    for q in base_qs:
        d = dom_map_obj[int(q["domain_id"])]
        q["domain_code"] = d["domain_code"]
        q["domain_name"] = d["domain_name"]
        q["weight_pct"] = d["weight_pct"]

    round5_meta = {
        "round_id": 5,
        "round_title": "실전 세트 4회 — DVA-C03 (2026.12 개정) AI 개발·클라우드 네이티브 (20문항)",
        "source_type": "DVA-C03 공식 Exam Guide 핵심문제",
        "question_count": 20,
        "description": "DVA-C03(2026.12 시행) 4대 도메인(30/26/22/22%): Amazon Bedrock SDK, Q Developer, Lambda SnapStart/Response Streaming, EventBridge Pipes, EMF",
    }

    r5_qs = [
        q_item_dva(1, 1, False, "[DVA-C03 #1] Amazon Bedrock Runtime Converse API로 다중 파운데이션 모델 통합",
                   "A developer is building an AI summarization microservice that must switch seamlessly between Anthropic Claude and Amazon Nova foundation models without rewriting request/response parsing code for each model provider.\n\nWhich Amazon Bedrock API operation meets this requirement?",
                   ["Amazon Bedrock Runtime Converse / ConverseStream API", "Amazon S3 Multipart Upload API", "AWS Glue StartJobRun API", "Amazon EC2 RunInstances API"],
                   ["A"], "Amazon Bedrock, Converse API, Multi-model, GenAI SDK",
                   "정답: A\n• Bedrock Runtime `Converse` / `ConverseStream` API는 모델 제공사마다 다른 페이로드 형식을 단일 표준 인터페이스로 추상화해 모델 전환 비용을 없앱니다."),
        q_item_dva(2, 1, False, "[DVA-C03 #2] AWS Lambda Response Streaming으로 첫 바이트 지연(TTFB) 단축",
                   "서버리스 API에서 대용량 CSV/LLM 텍스트 응답을 생성할 때 일반 Lambda 6MB 페이로드 제한과 10초대 첫 바이트 지연(TTFB) 문제를 해결해 토큰을 생성 즉시 스트리밍 반환하려면?",
                   ["Lambda Response Streaming + Function URL / API Gateway HTTP 응답 스트리밍 적용", "Lambda 메모리를 128MB로 하향", "DynamoDB 테이블에 Base64 저장 후 5분 주기 폴링", "SQS Standard Queue로 HTTP 응답 직접 반환"],
                   ["A"], "Lambda Response Streaming, TTFB, 6MB Limit, Function URL",
                   "정답: A\n• Lambda Response Streaming은 최대 20MB까지 점진적 스트리밍 응답을 지원하며, LLM 추론 등 긴 응답에서 TTFB를 수백 ms대로 획기적으로 낮춥니다."),
        q_item_dva(3, 1, False, "[DVA-C03 #3] EventBridge Pipes로 DynamoDB Streams → SQS 직접 연계(Glue 코드 제거)",
                   "DynamoDB Streams의 특정 `eventName == INSERT` 레코드만 필터링하고 필드를 일부 변환한 뒤 SQS FIFO 큐로 전달하려 합니다. 중간에 커스텀 Lambda 폴러 코드를 작성·유지보수하지 않는 서버리스 패턴은?",
                   ["Amazon EventBridge Pipes (Source: DynamoDB Streams → Filter/Enrichment → Target: SQS FIFO)", "EC2 Auto Scaling Group에서 Python while-loop 데몬 실행", "AWS Batch 컨테이너 1분 주기 크론 실행", "Amazon Redshift UNLOAD 스크립트"],
                   ["A"], "EventBridge Pipes, DynamoDB Streams, Filter, Zero-Code",
                   "정답: A\n• EventBridge Pipes는 Point-to-Point 소스와 대상을 연결하며 내장 이벤트 필터링·Step Functions/API Enrichment를 Lambda 글루 코드 없이 제공합니다."),
        q_item_dva(4, 1, True, "[DVA-C03 #4] Step Functions Distributed Map으로 S3 수백만 파일 병렬 처리 (2개 선택)",
                   "A developer must process 5 million JSON files stored in an Amazon S3 bucket within 15 minutes using AWS Lambda functions.\n\nWhich TWO Step Functions Distributed Map features support this scale cleanly?",
                   ["Iterate directly over an S3 prefix or S3 Inventory manifest with up to 10,000 concurrent child executions.", "Export execution batch outputs automatically back to an S3 location for large result payloads.", "Limit concurrency strictly to 40 parallel iterations using Standard Map only.", "Store all 5 million JSON files inside a single Step Functions state payload (256 KB).", "Disable IAM permissions on child workflow executions."],
                   ["A", "B"], "Step Functions Distributed Map, S3 Batch, MaxConcurrency 10000",
                   "정답: A, B\n• Step Functions Distributed Map은 최대 10,000개 동시 하위 실행과 256KB 상태 크기 제약을 우회하는 S3 결과 내보내기를 네이티브 지원합니다."),
        q_item_dva(5, 1, False, "[DVA-C03 #5] Amazon Bedrock Knowledge Bases(RAG) SDK RetrieveAndGenerate 활용",
                   "사내 규정 PDF 문서를 S3에 적재한 뒤 별도 벡터 DB 인프라 구축·청킹·임베딩 코드 없이 단일 API 호출로 출처 인용 포함 RAG 응답을 얻으려면?",
                   ["Amazon Bedrock Knowledge Bases (`RetrieveAndGenerate` API)", "Amazon RDS MySQL LIKE '%keyword%' 쿼리", "AWS CloudFormation ValidateTemplate API", "Amazon Route 53 Hosted Zone"],
                   ["A"], "Bedrock Knowledge Bases, RAG, RetrieveAndGenerate, OpenSearch Serverless",
                   "정답: A\n• Bedrock Knowledge Bases는 S3 문서의 자동 청킹·임베딩·벡터 검색 및 `RetrieveAndGenerate` 단일 API 출처 기반 응답을 완전 관리형으로 제공합니다."),
        q_item_dva(6, 1, False, "[DVA-C03 #6] DynamoDB Event Source Mapping 필터링으로 불필요 Lambda 호출 비용 절감",
                   "DynamoDB Streams가 연결된 Lambda 함수가 `MODIFY`나 `REMOVE` 이벤트에도 매번 트리거되어 호출 비용이 낭비됩니다. Lambda 코드가 실행되기 전에 AWS 측에서 `INSERT`이면서 `status == 'PAID'`인 이벤트만 필터링하려면?",
                   ["Lambda Event Source Mapping에 FilterCriteria JSON 패턴 설정", "Lambda 핸들러 내부 첫 줄에 if문 배치 (호출 요금 발생)", "DynamoDB GSI 삭제", "S3 Lifecycle 규칙 추가"],
                   ["A"], "Lambda Event Source Mapping, FilterCriteria, DynamoDB Streams",
                   "정답: A\n• Event Source Mapping 레벨의 FilterCriteria는 조건 불일치 이벤트를 Lambda 호출 전에 폐기하므로 불필요한 Lambda 실행 시간 및 호출 요금이 0원이 됩니다."),
        q_item_dva(7, 2, False, "[DVA-C03 #7] Amazon Bedrock Guardrails로 프롬프트 인젝션 및 PII 유출 차단",
                   "생성형 AI 챗봇 개발 시 사용자가 시스템 프롬프트 탈취(Prompt Injection)를 시도하거나 모델 응답에 주민등록번호·금지 주제가 포함되는 것을 애플리케이션 계층에서 일관되게 차단·마스킹하려면?",
                   ["Amazon Bedrock Guardrails 생성 후 ApplyGuardrail 또는 InvokeModel 파라미터에 연결", "CloudFront Cache Policy TTL 상향", "EC2 Security Group 443 포트 차단", "DynamoDB TTL을 1일로 설정"],
                   ["A"], "Bedrock Guardrails, Prompt Attack, PII Masking, GenAI Security",
                   "정답: A\n• Amazon Bedrock Guardrails는 유해 콘텐츠·거부 주제·프롬프트 공격(Prompt Attack) 탐지 및 PII 익명화/차단을 모델과 독립적인 정책으로 강제합니다."),
        q_item_dva(8, 2, False, "[DVA-C03 #8] API Gateway HTTP API + Cognito JWT Authorizer 최소 지연 인증",
                   "SPA 웹 앱이 Amazon Cognito User Pools에서 발급받은 JWT Access Token을 검증해 백엔드 Lambda를 호출하려 합니다. 커스텀 Authorizer Lambda 유지보수 비용과 콜드 스타트 지연을 없애려면?",
                   ["API Gateway HTTP API에 네이티브 JWT Authorizer(Cognito Issuer URL + Audience) 구성", "모든 Lambda 함수 안에 RSA 공개키 하드코딩", "Cognito User Pool 비밀번호 평문 헤더 전송", "VPC NACL에 JWT 정규표현식 등록"],
                   ["A"], "API Gateway HTTP API, JWT Authorizer, Cognito, Zero Lambda",
                   "정답: A\n• API Gateway HTTP API의 네이티브 JWT Authorizer는 별도 Authorizer Lambda 호출 없이 Cognito JWKS를 자동 검증해 지연 시간과 비용을 크게 절감합니다."),
        q_item_dva(9, 2, False, "[DVA-C03 #9] IAM Roles Anywhere로 온프레미스 개발 서버에 단기 STS 자격증명 발급",
                   "외부 온프레미스 빌드 에이전트가 정적 IAM Access Key를 파일로 보관하지 않고, 사내 X.509 클라이언트 인증서(PKI)를 기반으로 AWS STS 임시 자격증명을 발급받아 ECR·S3에 접근하려면?",
                   ["IAM Roles Anywhere (Private CA / Trust Anchor + Profile) 구성", "Root 계정 Access Key 생성 및 환경변수 영구 저장", "EC2 Key Pair(.pem)를 빌드 스크립트에 커밋", "S3 버킷 AllUsers Public Write 허용"],
                   ["A"], "IAM Roles Anywhere, STS Temporary Credentials, X.509",
                   "정답: A\n• IAM Roles Anywhere는 AWS 외부 워크로드가 X.509 인증서를 제시하면 IAM Role을 Assume해 단기 STS 자격증명을 받도록 해 정적 Access Key 제거가 가능합니다."),
        q_item_dva(10, 2, True, "[DVA-C03 #10] AWS KMS Client-Side Encryption vs Envelope Encryption 개발 패턴 (2개 선택)",
                   "A developer must encrypt sensitive 250 MB medical records before uploading to S3 and cannot send plaintext data keys over the network repeatedly.\n\nWhich TWO AWS KMS Envelope Encryption practices apply?",
                   ["Call KMS `GenerateDataKey` to receive a plaintext data key and an encrypted data key.", "Encrypt the 250 MB payload locally with the plaintext data key, store the encrypted data key as metadata/envelope, and wipe the plaintext key from memory.", "Pass the entire 250 MB payload directly to the KMS `Encrypt` API call (4 KB limit).", "Store the plaintext data key unencrypted next to the S3 object name.", "Hardcode one static AES key inside container image layers."],
                   ["A", "B"], "KMS Envelope Encryption, GenerateDataKey, 4KB Limit",
                   "정답: A, B\n• KMS `Encrypt` API는 최대 4KB 페이로드 제한이 있으므로, 대용량 파일은 `GenerateDataKey`로 발급받은 DEK로 로컬 암호화한 뒤 암호화된 DEK를 함께 저장하고 평문 DEK는 즉시 메모리에서 폐기(봉투 암호화)합니다."),
        q_item_dva(11, 2, False, "[DVA-C03 #11] VPC PrivateLink + IAM Condition `aws:SourceVpce`로 내부 API 격리",
                   "프라이빗 API Gateway 엔드포인트가 인가된 특정 VPC 엔드포인트(`vpce-12345678`)에서 유입된 요청만 허용하고 동일 리전 내 다른 VPC에서의 우회 호출을 원천 차단하려면?",
                   ["API Gateway 리소스 정책에 `Condition: StringEquals: aws:SourceVpce: vpce-12345678` Deny 규칙 추가", "API Gateway Endpoint Type을 EDGE로 변경", "CORS Access-Control-Allow-Origin: * 설정", "Route 53 가중치 라우팅 100% 설정"],
                   ["A"], "Private API Gateway, aws:SourceVpce, Resource Policy",
                   "정답: A\n• Private API Gateway의 리소스 정책에서 `aws:SourceVpce` 조건 키를 검증하면 허용된 VPC 엔드포인트 외 모든 트래픽을 거부할 수 있습니다."),
        q_item_dva(12, 3, False, "[DVA-C03 #12] AWS AppConfig Feature Flag 배포 및 자동 롤백 전략",
                   "새로운 추천 알고리즘 코드를 재배포나 서버 재시작 없이 특정 비율(카나리아 10%) 사용자에게 점진 노출하고, CloudWatch Error Alarm 발생 시 1분 이내 자동 원복(Rollback)하는 기능 플래그 서비스는?",
                   ["AWS AppConfig (Feature Flags + Deployment Strategy + CloudWatch Validator/Monitor)", "AWS CloudFormation DeletionPolicy: Retain", "Amazon S3 Glacier Instant Retrieval", "AWS Direct Connect"],
                   ["A"], "AWS AppConfig, Feature Flags, Canary Rollback, Lambda Extension",
                   "정답: A\n• AWS AppConfig는 JSON Schema 검증, 점진적 배포 전략, CloudWatch 경보 연동 자동 롤백과 Lambda Extension 캐싱을 지원하는 관리형 기능 플래그 서비스입니다."),
        q_item_dva(13, 3, False, "[DVA-C03 #13] AWS SAM `sam sync --watch`와 로컬/클라우드 통합 테스트 개발 루프",
                   "서버리스 앱 개발 시 IAM·DynamoDB·Step Functions 등 실제 클라우드 리소스와의 통합을 로컬 모킹 한계 없이 빠르게 테스트하기 위해 코드 저장 시 클라우드의 개발 스택에 증분 변경을 즉시 동기화하는 SAM CLI 기능은?",
                   ["`sam sync --watch` (AWS SAM Accelerate)", "`sam package --offline-only`", "`aws s3 cp --recursive`", "`git rebase --interactive`"],
                   ["A"], "AWS SAM Accelerate, sam sync, Developer Productivity",
                   "정답: A\n• `sam sync --watch`는 전체 CloudFormation 변경 세트 배포를 거치지 않고 Lambda 코드 API 등을 직접 업데이트해 개발 테스트 피드백 루프를 수 초 단위로 단축합니다."),
        q_item_dva(14, 3, True, "[DVA-C03 #14] Amazon Q Developer · 단위 테스트 자동 생성 및 보안 스캔 활용 (2개 선택)",
                   "A development team adopts Amazon Q Developer in their IDE and CodePipeline workflow under the DVA-C03 Testing & Deployment domain.\n\nWhich TWO tasks are key supported capabilities?",
                   ["Generate unit tests and inline code suggestions directly inside the IDE.", "Perform automated code security vulnerability scanning and suggest remediation patches.", "Bypass IAM Role permissions to write directly to another customer's AWS account.", "Physically replace AWS Hardware Security Modules (CloudHSM).", "Store customer plaintext passwords inside Git commit history."],
                   ["A", "B"], "Amazon Q Developer, Unit Testing, Security Scan, DVA-C03",
                   "정답: A, B\n• DVA-C03에서는 Amazon Q Developer 등 AI 기반 개발 도구를 활용한 단위 테스트 작성, 코드 리팩토링, 보안 취약점 스캔 및 수정 제안 역량을 다룹니다."),
        q_item_dva(15, 3, False, "[DVA-C03 #15] CodePipeline V2 Trigger 필터링과 Rollback Stage 제어",
                   "모노레포(Git)에서 `/services/billing/**` 경로가 변경될 때만 Billing 파이프라인을 자동 실행하고, 배포 실패 시 직전 정상 실행 스테이지 상태로 되돌리려면?",
                   ["AWS CodePipeline V2 Git Push Trigger (`filePaths` include 필터) 및 스테이지 롤백 구성", "모든 서비스가 단일 S3 버킷 덮어쓰기 실행", "EC2 인스턴스 수동 SSH 배포", "Route 53 Health Check 삭제"],
                   ["A"], "CodePipeline V2, Trigger Filters, Monorepo, Rollback",
                   "정답: A\n• CodePipeline V2는 Git 파일 경로·브랜치·태그 기반 Trigger 필터링과 선언적 스테이지 롤백, 파이프라인 변수를 네이티브 지원합니다."),
        q_item_dva(16, 4, False, "[DVA-C03 #16] AWS Lambda SnapStart로 Java/.NET/Python 콜드 스타트 90% 이상 단축",
                   "Java Spring Boot 기반 AWS Lambda 함수가 Init 단계의 클래스 로딩으로 인해 콜드 스타트 지연(4~6초)을 겪고 있습니다. Provisioned Concurrency의 상시 과금 부담 없이 마이크로VM 메모리·디스크 스냅샷 복원으로 초기화 지연을 수백 ms로 줄이려면?",
                   ["published Lambda 버전에 AWS Lambda SnapStart 활성화 (`Runtime` Init 스냅샷)", "Lambda 메모리를 최저치인 128MB로 제한", "X-Ray 트레이싱 비활성화", "API Gateway 타임아웃을 1초로 설정"],
                   ["A"], "Lambda SnapStart, Cold Start, Firecracker Snapshot",
                   "정답: A\n• Lambda SnapStart는 함수 버전 게시 시 초기화 단계를 실행해 Firecracker microVM 스냅샷을 캐싱하므로 상시 프로비저닝 비용 없이 콜드 스타트를 크게 단축합니다(단, 스냅샷 복원 시 고유성·네트워크 연결 재수립 Hook 주의)."),
        q_item_dva(17, 4, False, "[DVA-C03 #17] CloudWatch Embedded Metric Format(EMF)으로 비동기 커스텀 지표 기록",
                   "고성능 Lambda 함수가 동기식 `PutMetricData` API 호출에 따른 네트워크 지연·비용 없이 CloudWatch Logs 표준 출력(JSON)만으로 커스텀 비즈니스 지표를 자동 추출·시각화하려면?",
                   ["CloudWatch Embedded Metric Format (EMF) JSON 로그 출력 (Lambda Powertools Metrics 활용)", "1초마다 CloudFormation CreateStack 호출", "DynamoDB Scan 전체 테이블 주기적 호출", "S3 Select로 로그 실시간 변환"],
                   ["A"], "CloudWatch EMF, Lambda Powertools, Custom Metrics",
                   "정답: A\n• CloudWatch EMF는 구조화된 JSON 로그를 stdout에 기록하면 CloudWatch Logs가 백그라운드에서 비동기로 커스텀 메트릭을 추출하므로 API 호출 대기 지연이 발생하지 않습니다."),
        q_item_dva(18, 4, False, "[DVA-C03 #18] DynamoDB Hot Partition 탐지 및 Write Sharding 해결",
                   "특정 이벤트 날짜(`2026-12-01`)를 Partition Key로 사용하는 DynamoDB 테이블에서 온디맨드/프로비저닝 용량이 충분함에도 `ProvisionedThroughputExceededException` 스로틀링이 집중 발생합니다. 근본 원인과 해결책은?",
                   ["Hot Partition 현상 → Partition Key 끝에 랜덤/해시 접미사(`#0`~`#9`)를 붙이는 Write Sharding 적용", "Sort Key 제거 후 Scan 전환", "모든 속성을 KMS 고객 관리형 키 10개로 다중 암호화", "CloudFront Cache TTL 늘리기"],
                   ["A"], "DynamoDB, Hot Partition, Write Sharding, Throttling",
                   "정답: A\n• 단일 파티션 키에 트래픽이 쏠리면 파티션당 초당 처리 한도(WCUs 1,000 / RCUs 3,000)에 걸려 스로틀링이 발생하며, Write Sharding으로 키를 여러 물리 파티션에 분산해야 해결됩니다."),
        q_item_dva(19, 4, True, "[DVA-C03 #19] AWS X-Ray Annotation vs Metadata 활용한 분산 추적 디버깅 (2개 선택)",
                   "A developer instruments Lambda and ECS services with AWS X-Ray / OpenTelemetry and needs to filter traces by `tenantId == 'acme'` in the X-Ray console while attaching full debug JSON payloads for engineers.\n\nWhich TWO practices should be used?",
                   ["Record `tenantId` as an X-Ray **Annotation** so it is indexed and searchable via filter expressions.", "Attach the large diagnostic debug JSON object as X-Ray **Metadata** (not indexed).", "Store full debug JSON payloads inside an Annotation expecting unlimited indexing.", "Turn off active sampling permanently for 100% of health check pings at high QPS.", "Replace trace headers by deleting `X-Amzn-Trace-Id`."],
                   ["A", "B"], "AWS X-Ray, Annotation, Metadata, Distributed Tracing",
                   "정답: A, B\n• X-Ray에서 **Annotation**은 key-value 문자열/숫자/불리언으로 색인되어 필터 검색이 가능하고, **Metadata**는 색인되지 않는 대용량 디버그 JSON 객체 첨부 용도입니다."),
        q_item_dva(20, 4, False, "[DVA-C03 #20] Lambda SQS `ReportBatchItemFailures` 부분 배치 실패 처리",
                   "SQS 배치(Size 10)를 처리하는 Lambda 함수에서 9개 메시지는 성공하고 1개 메시지만 DB 일시 오류로 실패했습니다. 이미 처리 완료된 9개 메시지가 중복 재실행되지 않고 실패한 1건만 재시도되도록 하려면?",
                   ["Event Source Mapping에서 `FunctionResponseTypes: ['ReportBatchItemFailures']` 활성화 후 실패한 `itemIdentifier`만 `batchItemFailures` 배열로 반환", "Lambda가 전체 배치에 예외를 던져 10건 모두 재처리", "SQS Visibility Timeout을 0초로 설정", "DLQ(Dead Letter Queue) 제거"],
                   ["A"], "Lambda SQS, ReportBatchItemFailures, Partial Batch Response",
                   "정답: A\n• `ReportBatchItemFailures`를 활성화하고 실패한 메시지의 `messageId`만 `batchItemFailures`로 반환하면 성공한 메시지는 SQS에서 정상 삭제되고 실패 항목만 재시도(이후 DLQ 이동)됩니다."),
    ]

    all_rounds = base_rounds + [round5_meta]
    all_qs = []
    for q in base_qs + r5_qs:
        d = dom_map_obj[int(q["domain_id"])]
        qt = raw["qtypes"][int(q["qtype_id"]) - 1]
        r_obj = round5_meta if q["round_id"] == 5 else next(r for r in base_rounds if r["round_id"] == q["round_id"])
        q_copy = dict(q)
        q_copy["round_title"] = r_obj["round_title"]
        q_copy["domain_code"] = d["domain_code"]
        q_copy["domain_name"] = d["domain_name"]
        q_copy["weight_pct"] = d["weight_pct"]
        q_copy["qtype_name"] = qt["qtype_name"]
        all_qs.append(q_copy)

    for idx, q in enumerate(all_qs, start=1):
        q["question_id"] = idx

    total_q = len(all_qs)
    analytics = []
    for d in new_domains:
        did = d[0]
        dqs = [q for q in all_qs if q["domain_id"] == did]
        analytics.append({
            "domain_id": did,
            "domain_name": d[2],
            "weight_pct": d[3],
            "total_questions": len(dqs),
            "share_pct": round(len(dqs) * 100.0 / total_q, 1),
            "single_count": sum(1 for q in dqs if not q["is_multi_select"]),
            "multi_count": sum(1 for q in dqs if q["is_multi_select"]),
            "official_pdf_count": sum(1 for q in dqs if "PDF" in q["source"]),
            "guide_core_count": sum(1 for q in dqs if "PDF" not in q["source"]),
        })

    if dbp.exists():
        dbp.unlink()
    conn = sqlite3.connect(dbp)
    conn.executescript("""
        CREATE TABLE exam_rounds (round_id INTEGER PRIMARY KEY, round_title TEXT NOT NULL, source_type TEXT NOT NULL, question_count INTEGER NOT NULL, description TEXT NOT NULL);
        CREATE TABLE categories_domain (domain_id INTEGER PRIMARY KEY, domain_code TEXT NOT NULL UNIQUE, domain_name TEXT NOT NULL, weight_pct INTEGER NOT NULL, description TEXT NOT NULL);
        CREATE TABLE categories_qtype (qtype_id INTEGER PRIMARY KEY, qtype_code TEXT NOT NULL UNIQUE, qtype_name TEXT NOT NULL, is_multi_select INTEGER NOT NULL, description TEXT NOT NULL);
        CREATE TABLE questions (question_id INTEGER PRIMARY KEY AUTOINCREMENT, round_id INTEGER NOT NULL REFERENCES exam_rounds(round_id), question_no INTEGER NOT NULL, domain_id INTEGER NOT NULL REFERENCES categories_domain(domain_id), qtype_id INTEGER NOT NULL REFERENCES categories_qtype(qtype_id), select_count INTEGER NOT NULL, title TEXT NOT NULL, question_text TEXT NOT NULL, code_or_log TEXT DEFAULT '', options_json TEXT NOT NULL, correct_keys_json TEXT NOT NULL, answer_text TEXT NOT NULL, core_keywords TEXT NOT NULL, explanation TEXT NOT NULL, source TEXT NOT NULL);
        CREATE TABLE domain_analytics (domain_id INTEGER PRIMARY KEY REFERENCES categories_domain(domain_id), domain_name TEXT NOT NULL, weight_pct INTEGER NOT NULL, total_questions INTEGER NOT NULL, share_pct REAL NOT NULL, single_count INTEGER NOT NULL, multi_count INTEGER NOT NULL, official_pdf_count INTEGER NOT NULL, guide_core_count INTEGER NOT NULL);
    """)
    conn.executemany("INSERT INTO exam_rounds VALUES (?,?,?,?,?)", [(r["round_id"], r["round_title"], r["source_type"], r["question_count"], r["description"]) for r in all_rounds])
    conn.executemany("INSERT INTO categories_domain VALUES (?,?,?,?,?)", new_domains)
    conn.executemany("INSERT INTO categories_qtype VALUES (?,?,?,?,?)", [(qt["qtype_id"], qt["qtype_code"], qt["qtype_name"], 1 if qt["is_multi_select"] else 0, qt["description"]) for qt in raw["qtypes"]])
    conn.executemany(
        "INSERT INTO questions (question_id, round_id, question_no, domain_id, qtype_id, select_count, title, question_text, code_or_log, options_json, correct_keys_json, answer_text, core_keywords, explanation, source) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(q["question_id"], q["round_id"], q["question_no"], q["domain_id"], q["qtype_id"], q["select_count"], q["title"], q["question_text"], q.get("code_or_log") or "", json.dumps(q["options"], ensure_ascii=False), json.dumps(q["correct_keys"]), q["answer_text"], q["core_keywords"], q["explanation"], q["source"]) for q in all_qs]
    )
    conn.executemany("INSERT INTO domain_analytics VALUES (?,?,?,?,?,?,?,?,?)", [(a["domain_id"], a["domain_name"], a["weight_pct"], a["total_questions"], a["share_pct"], a["single_count"], a["multi_count"], a["official_pdf_count"], a["guide_core_count"]) for a in analytics])
    conn.commit()
    with open(sqlp, "w", encoding="utf-8") as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")
    conn.close()

    out = {
        "meta": {
            "cert_id": "aws-dva-c02",
            "exam_code": "DVA-C03",
            "legacy_code": "DVA-C02 (2026.11.30 폐지)",
            "level": "Associate",
            "cert_group": "AWS 클라우드 자격",
            "exam_stage": "필기",
            "title": "AWS Certified Developer - Associate (DVA-C03 · 구 DVA-C02) 전용 RDB 플랫폼",
            "subtitle": "AWS 공식 Sample PDF 10문항 + DVA-C02/C03 Exam Guide 4대 도메인 핵심문제 95문항 (총 105문항)",
            "rounds_count": len(all_rounds),
            "questions_count": total_q,
            "official_pdf_count": sum(1 for q in all_qs if "PDF" in q["source"]),
            "exam_guide_count": sum(1 for q in all_qs if "PDF" not in q["source"]),
            "exam_format": "객관식 단일선택 & 복수선택 (65문항 / 130분 / 합격 720점 · DVA-C03 AI·클라우드 네이티브 반영)",
            "sources": ["AWS Official Sample Questions PDF", "DVA-C02/C03 공식 Exam Guide 도메인 핵심문제"],
            "updated_at": "2026-12-02",
        },
        "rounds": all_rounds,
        "domains": [dom_map_obj[d[0]] for d in new_domains],
        "qtypes": raw["qtypes"],
        "analytics": analytics,
        "questions": all_qs,
    }
    jp.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"DVA-C03 expanded: {len(all_rounds)} rounds, {total_q} questions")


def q_item_sap(qno, dom_id, qtype_id, title, stem, ctx, opts, correct_labels, kw, expl, tip, diff="SAP-C03 Core"):
    labels = ["A", "B", "C", "D", "E"]
    opt_objs = [{"label": labels[i], "text": t} for i, t in enumerate(opts)]
    ans_lines = [f"{o['label']}) {o['text']}" for o in opt_objs if o["label"] in correct_labels]
    return {
        "round_id": 7,
        "question_no": qno,
        "domain_id": dom_id,
        "qtype_id": qtype_id,
        "select_count": len(correct_labels),
        "source": "SAP-C03 공식 Exam Guide 아키텍처 시나리오",
        "difficulty": diff,
        "title": title,
        "question_text": stem,
        "architecture_context": ctx,
        "options": opt_objs,
        "correct_options": correct_labels,
        "answer_text": "\n".join(ans_lines),
        "core_keywords": kw,
        "explanation": expl,
        "exam_tip": tip,
    }


def classify_sap_c03_domain(q: dict) -> int:
    old_id = int(q["domain_id"])
    txt = f"{q.get('title','')} {q.get('core_keywords','')} {q.get('question_text','')}".lower()
    if old_id == 1:
        if any(k in txt for k in ("scp", "security", "iam", "kms", "guardduty", "firewall", "shield", "waf", "compliance", "audit", "identity center", "macie", "nacl")):
            return 2
        return 1
    if old_id == 2:
        if any(k in txt for k in ("rpo", "rto", "disaster", "dr", "backup", "pilot light", "warm standby", "failover", "global tables", "aurora global", "resilience")):
            return 5
        if any(k in txt for k in ("security", "enclaves", "kms", "zero trust", "oac")):
            return 2
        return 1
    if old_id == 3:
        if any(k in txt for k in ("cost", "finops", "cur", "savings", "tiering", "glacier", "pricing", "parquet", "비용")):
            return 4
        return 3
    if old_id == 4:
        return 5
    return 1


def expand_sap():
    data_dir = ROOT / "certs/aws/sap-c02/data"
    jp = data_dir / "sap_c02_rdb_export.json"
    dbp = data_dir / "sap_c02_exam.db"
    sqlp = data_dir / "schema_and_data.sql"

    raw = json.loads(jp.read_text(encoding="utf-8"))
    base_rounds = [r for r in raw["rounds"] if int(r["round_id"]) <= 6]
    base_qs = [q for q in raw["questions"] if int(q["round_id"]) <= 6]

    new_domains = [
        (1, "D1_ARCH_CLOUD", "Domain 1: Architecture Design and Implementation Built for the Cloud (25%)", 25,
         "멀티어카운트 아키텍처, 하이브리드 네트워킹(TGW/DX/VPC Lattice), GenAI·Agentic AI 플랫폼 및 서버리스·컨테이너 확장 설계"),
        (2, "D2_SEC_GOV", "Domain 2: Security, Compliance, and Governance (25%)", 25,
         "AWS Organizations SCP/RCP, IAM Identity Center, Zero Trust(Verified Access), PQC(양자내성암호), KMS/Control Tower 거버넌스"),
        (3, "D3_OPEX_AUTO", "Domain 3: Operational Excellence and Automation (20%)", 20,
         "CloudFormation StackSets, CloudWatch OAM, Terraform/CDK IaC 파이프라인, 자동 복구 및 대규모 운영 observability"),
        (4, "D4_COST_OPT", "Domain 4: Cost-Optimized Architecture Design (15%)", 15,
         "Enterprise FinOps, Savings Plans/RI 전략, S3 Express One Zone/Intelligent-Tiering, 데이터 전송 비용 및 분석 파이프라인 최적화"),
        (5, "D5_RESIL_MIG", "Domain 5: Resilience, Migration, and Business Continuity (15%)", 15,
         "Multi-Region Active-Active(Aurora Global/DynamoDB Global), Route 53 ARC, AWS Resilience Hub, MGN/DMS 대규모 마이그레이션·7Rs"),
    ]
    dom_map_obj = {
        d[0]: {"domain_id": d[0], "domain_code": d[1], "domain_name": d[2], "weight_pct": d[3], "description": d[4]}
        for d in new_domains
    }
    for q in base_qs:
        new_did = classify_sap_c03_domain(q)
        d = dom_map_obj[new_did]
        q["domain_id"] = new_did
        q["domain_code"] = d["domain_code"]
        q["domain_name"] = d["domain_name"]
        q["weight_pct"] = d["weight_pct"]

    round7_meta = {
        "round_id": 7,
        "round_code": "SET_6_SAP_C03",
        "round_title": "Set 6 · SAP-C03 (2026.11 개정) GenAI · PQC · RCP · Resilience (20문항)",
        "source_type": "SAP-C03 공식 Exam Guide 아키텍처 시나리오",
        "focus_topics": "Bedrock/Agentic AI 멀티어카운트 설계, PQC(ML-KEM), Organizations RCP, VPC Lattice, Verified Access, Resilience Hub, Zonal Autoshift",
        "question_count": 20,
    }

    r7_qs = [
        q_item_sap(1, 1, 1, "[SAP-C03 #1] 중앙 GenAI Gateway 계정에서 멀티어카운트 Bedrock RAG 및 비용 추적 설계",
                   "엔터프라이즈 50개 사업부 계정이 Amazon Bedrock 모델과 사내 문서 RAG 파이프라인을 호출해야 합니다. 팀별 토큰 사용량 과금 분리, 모델 버전 중앙 통제, 프라이빗 VPC 트래픽 유지를 동시에 만족하는 아키텍처는?",
                   "Architecture Context:\n- 50 Member Accounts + Shared AI Platform Account\n- Strict Private Network Policy (No Public Internet)\n- Centralized Guardrails & Per-BU Cost Attribution",
                   [
                       "각 멤버 계정에 독립 OpenSearch 클러스터와 Bedrock 모델을 중복 구축한다.",
                       "공유 AI 플랫폼 계정에 API Gateway/ALB+Bedrock Proxy 및 Knowledge Bases를 구축하고, AWS PrivateLink(VPC Lattice)로 멤버 계정과 연결하며 Cross-Account Inference Profile·Application Inference Profiles로 사업부별 태깅 추적을 적용한다.",
                       "모든 멤버 계정이 단일 IAM Root Access Key를 공유해 Bedrock Public 엔드포인트를 호출한다.",
                       "S3 퍼블릭 버킷에 모든 사내 문서를 올려 외부 LLM API로 전송한다.",
                   ], ["B"], "Bedrock Inference Profiles, PrivateLink, Multi-Account GenAI, VPC Lattice",
                   "정답: B\n• 공유 AI 플랫폼 계정에서 Application Inference Profiles(비용 추적 태그)와 Guardrails를 중앙 제어하고 PrivateLink/VPC Lattice를 통해 멤버 계정이 비공개 호출하도록 설계하는 것이 엔터프라이즈 표준 패턴입니다.",
                   "SAP-C03 D1(25%) — 멀티어카운트 생성형 AI 허브-스포크 설계"),
        q_item_sap(2, 1, 1, "[SAP-C03 #2] Amazon VPC Lattice 기반 이기종 컴퓨팅(EKS/ECS/Lambda/EC2) 제로트러스트 서비스 메시",
                   "서로 다른 VPC(일부 CIDR 대역 중복 포함)에 배포된 EKS Pod, Lambda 함수, ECS 태스크 간 mTLS/IAM 인증 기반 L7 라우팅을 VPC Peering 풀메시나 사이드카 프록시 오버헤드 없이 구성하려면?",
                   "Architecture Context:\n- Overlapping VPC CIDRs across 30 microservices\n- Cross-compute (EKS + Lambda + ECS) HTTP/gRPC traffic\n- Need IAM Auth Policy per service without Istio sidecars",
                   [
                       "30개 VPC 전체를 435개 VPC Peering으로 연결하고 모든 서버에 HAProxy를 설치한다.",
                       "Amazon VPC Lattice Service Network를 구성해 타겟 그룹을 등록하고, Auth Policy(IAM)로 서비스 간 인증·인가와 블루/그린 가중치 라우팅을 수행한다.",
                       "모든 서비스에 퍼블릭 IP와 Internet Gateway를 연결한다.",
                       "Direct Connect 회선을 모든 VPC마다 신규 30회선 포설한다.",
                   ], ["B"], "VPC Lattice, Overlapping CIDR, IAM Auth Policy, Service Mesh",
                   "정답: B\n• Amazon VPC Lattice는 CIDR 중복 VPC 간에도 네트워크 연결·DNS 해석·IAM 기반 서비스 인증/인가·트래픽 가중치 라우팅을 사이드카 없이 L7 제어 평면에서 통합 처리합니다.",
                   "SAP-C03 D1(25%) — 최신 클라우드 네이티브 서비스 네트워크"),
        q_item_sap(3, 1, 1, "[SAP-C03 #3] Agentic AI 워크플로우의 장시간 추론 및 도구 호출(Tool Use) 상태 오케스트레이션",
                   "기업 고객 지원 Agentic AI 시스템이 다단계 CRM 조회, 환불 API 호출, 고위험 결제 시 Human-in-the-Loop(승인 대기 최대 24시간)를 포함합니다. 장애 시 정확한 단계에서 재개·보상 트랜잭션을 실행하는 설계는?",
                   "Architecture Context:\n- Stateful multi-step AI agent tool orchestration\n- Human approval pause up to 24 hours\n- Audit trail & idempotency required",
                   [
                       "단일 API Gateway 동기 REST 호출(최대 29초)에서 사람 승인을 기다린다.",
                       "AWS Step Functions Standard Workflow(`waitForTaskToken` 콜백 + DynamoDB 상태 저장 + Bedrock Agents/Action Group 연계)로 오케스트레이션한다.",
                       "EC2 인메모리 Python 전역 변수에만 승인 상태를 보관한다.",
                       "CloudWatch Logs 1일 보존으로 워크플로우 상태를 대체한다.",
                   ], ["B"], "Step Functions, waitForTaskToken, Agentic AI, Human-in-the-Loop",
                   "정답: B\n• Step Functions Standard Workflow는 `waitForTaskToken`으로 수 시간~수 일간 사람의 승인을 과금 없이 대기하고, 감사 이력과 Retry/Catch 보상 로직을 완벽히 제공합니다.",
                   "SAP-C03 D1(25%) — Agentic AI + HITL 아키텍처"),
        q_item_sap(4, 1, 2, "[SAP-C03 #4] AWS Cloud WAN(Global Network) 멀티리전 세그멘테이션 설계 (2개 선택)",
                   "A global enterprise spans US, EU, and AP Regions with Dev, Prod, and Shared-Services VPCs. Corporate compliance strictly forbids traffic between Dev and Prod segments globally while allowing both to reach Shared-Services.\n\nWhich TWO AWS Cloud WAN capabilities deliver this architecture?",
                   "Architecture Context:\n- Global multi-region enterprise (US/EU/AP)\n- Strict Prod vs Dev isolation, shared reachability to Shared-Services",
                   [
                       "Define separate `Prod`, `Dev`, and `Shared` segments in the Cloud WAN Core Network Policy.",
                       "Attach VPCs via tag-based attachment policies and configure `share` rules only between `Prod↔Shared` and `Dev↔Shared` (isolating `Prod` from `Dev`).",
                       "Bridge Dev and Prod inside a single flat Transit Gateway Route Table with `0.0.0.0/0` default propagation.",
                       "Eliminate BGP by using static public IPs across Regions.",
                       "Require manual SSH tunnels between every Dev and Prod EC2 instance.",
                   ], ["A", "B"], "AWS Cloud WAN, Core Network Policy, Network Segmentation",
                   "정답: A, B\n• AWS Cloud WAN의 JSON Core Network Policy를 사용하면 리전 간 글로벌 백본에서 태그 기반 자동 VPC 어태치먼트와 세그먼트 격리(`Prod` ↔ `Dev` 차단)를 선언적으로 통제할 수 있습니다.",
                   "SAP-C03 D1(25%) — 글로벌 네트워크 세그멘테이션"),
        q_item_sap(5, 2, 1, "[SAP-C03 #5] AWS Organizations RCP(Resource Control Policies)로 외부 계정 S3/KMS 유출 원천 차단",
                   "조직 내 수백 개 계정의 개발자가 S3 버킷 정책이나 KMS 키 정책을 잘못 설정해 조직(Org ID `o-abc123`) 외부의 알 수 없는 AWS 계정이 데이터에 접근할 수 있는 위험이 발견되었습니다. 모든 리소스 기반 정책 상단에 데이터 경계(Data Perimeter)를 일괄 강제하려면?",
                   "Architecture Context:\n- Prevent cross-organization access even if local bucket/KMS policy allows `*`\n- Managed centrally from Organizations management account",
                   [
                       "AWS Organizations Resource Control Policy (RCP)를 루트/OU에 연결해 `aws:PrincipalOrgID != o-abc123` 외부 주체의 S3·STS·KMS·SQS 접근을 Deny한다.",
                       "개발자마다 매주 구두 보안 교육을 실시한다.",
                       "CloudTrail 이벤트 1건 발생 시마다 계정을 삭제한다.",
                       "IAM Password Policy 최소 길이를 32자로 늘린다.",
                   ], ["A"], "Organizations RCP, Data Perimeter, aws:PrincipalOrgID, SCP vs RCP",
                   "정답: A\n• SCP가 조직 내 주체(IAM Principal)의 최대 권한 상한선이라면, **RCP(Resource Control Policies)**는 조직 내 리소스(S3, KMS, STS 등)에 대한 최대 권한 경계를 중앙에서 강제해 잘못된 리소스 기반 정책으로도 외부 유출을 막아줍니다.",
                   "SAP-C03 D2(25%) — 최신 Data Perimeter 핵심 RCP"),
        q_item_sap(6, 2, 1, "[SAP-C03 #6] 양자내성암호(PQC, Hybrid ML-KEM) TLS 적용 전략",
                   "금융·국방 규제기관이 향후 복호화 공격(Harvest Now, Decrypt Later)에 대비해 전송 구간 암호화에 NIST 표준 기반 하이브리드 양자내성암호(X25519 + ML-KEM)를 즉시 적용하도록 요구합니다. AWS 엣지·내부 서비스 구간 우선 적용 방식은?",
                   "Architecture Context:\n- Mitigate Harvest-Now-Decrypt-Later quantum threat\n- Endpoints: CloudFront, ALB, KMS, Secrets Manager",
                   [
                       "CloudFront·ALB·KMS·Secrets Manager 등 지원 AWS 엔드포인트에서 PQ-TLS 하이브리드 키 교환 정책(`ELBSecurityPolicy-TLS13-1-2-PQ-*` / s2n-tls ML-KEM)을 활성화하고 클라이언트 TLS 1.3을 적용한다.",
                       "모든 HTTPS 통신을 평문 HTTP 80 포트로 다운그레이드한다.",
                       "DES 56비트 암호화로 전환한다.",
                       "인증서 유효기간을 50년으로 고정한다.",
                   ], ["A"], "Post-Quantum Cryptography, ML-KEM, Harvest Now Decrypt Later, TLS 1.3",
                   "정답: A\n• SAP-C03 보안 영역은 전송·저장 계층에서의 하이브리드 양자내성암호(PQC, X25519+ML-KEM) 도입과 TLS 1.3 지원 AWS 엔드포인트/클라이언트 구성을 평가합니다.",
                   "SAP-C03 D2(25%) — PQC 전환 아키텍처"),
        q_item_sap(7, 2, 1, "[SAP-C03 #7] AWS Verified Access로 VPN 없는 Zero Trust 사내 웹 앱 접속 구현",
                   "원격 근무자가 기존 IPSec VPN 클라이언트 없이 HTTPS 브라우저로 사내 인트라넷 ALB 애플리케이션에 접속하되, 매 요청마다 IdP 사용자 신원(Okta/IAM Identity Center) + 엔드포인트 보안 상태(CrowdStrike/Jamf 기기 신뢰도)를 평가하려면?",
                   "Architecture Context:\n- Replace Client VPN for HTTP corporate apps\n- Policy combines User Identity + Device Posture (EDR)\n- Built with Cedar policy language",
                   [
                       "AWS Verified Access + Trust Providers(IdP + Device Trust) 연동 및 Cedar 기반 접근 정책 적용",
                       "사내 ALB를 0.0.0.0/0 인터넷에 인증 없이 직접 개방",
                       "모든 직원의 집 공유기에 Site-to-Site Hardware VPN 장비 배송",
                       "S3 Static Hosting에 사내 DB를 JSON으로 공개 업로드",
                   ], ["A"], "AWS Verified Access, Zero Trust, Cedar Policy, Device Trust",
                   "정답: A\n• AWS Verified Access는 VPN 없이 사용자 신원과 디바이스 보안 상태를 실시간 검증하는 Zero Trust 네트워크 액세스(ZTNA) 관리형 서비스입니다.",
                   "SAP-C03 D2(25%) — VPN 대체 ZTNA 설계"),
        q_item_sap(8, 2, 2, "[SAP-C03 #8] AWS Control Tower + Security Hub 전사 멀티어카운트 보안 가드레일 (2개 선택)",
                   "A Chief Security Officer requires automatic enforcement that S3 buckets cannot become public in newly vended accounts AND unified CIS/FSBP compliance score aggregation in a dedicated Security Tooling account.\n\nWhich TWO architectural choices satisfy these requirements?",
                   "Architecture Context:\n- Multi-account AWS Control Tower Landing Zone\n- Preventive guardrails + Delegated Security Hub Admin",
                   [
                       "Enable AWS Control Tower Preventive and Proactive Controls (SCP/CloudFormation Hooks) on target OUs.",
                       "Designate the Security Tooling account as the AWS Security Hub delegated administrator across the organization.",
                       "Run a manual spreadsheet audit every 6 months.",
                       "Disable AWS Config across all member accounts to save log volume.",
                       "Use Root credentials inside CI/CD deployment jobs.",
                   ], ["A", "B"], "Control Tower Controls, Security Hub Delegated Admin, Guardrails",
                   "정답: A, B\n• Control Tower Controls(예방 SCP + 선제적 Hooks + 탐지 Config 규칙)와 Security Hub 위임 관리자(Delegated Admin) 지정이 전사 거버넌스의 정석 조합입니다.",
                   "SAP-C03 D2(25%) — Control Tower + Security Hub 위임 관리"),
        q_item_sap(9, 2, 1, "[SAP-C03 #9] Nitro Enclaves + KMS Cryptographic Attestation으로 기밀 데이터 연산 보호",
                   "금융 데이터 분석 파트너사와 공동 연산을 수행할 때, 호스트 EC2 OS 관리자(`root`)나 SSH 접근자조차도 메모리 내 복호화된 평문 주민번호에 접근할 수 없도록 하드웨어 격리 환경에서만 KMS 복호화를 허용하려면?",
                   "Architecture Context:\n- Zero host-OS/root visibility into plaintext memory\n- KMS Key Policy must cryptographically verify signed enclave image PCR0",
                   [
                       "AWS Nitro Enclaves에 격리된 연산 프로세스를 배포하고, KMS Key Policy에 `kms:RecipientAttestation:PCR0` 조건을 강제한다.",
                       "호스트 EC2 `/tmp` 디렉터리 chmod 777 설정 후 평문 저장",
                       "SSH 포트를 전체 개방하고 비밀번호 로그인 허용",
                       "RDS Parameter Group 로그 레벨을 ALL로 설정",
                   ], ["A"], "Nitro Enclaves, KMS Attestation, PCR0, Confidential Computing",
                   "정답: A\n• Nitro Enclaves는 네트워크·스토리지·SSH가 제거된 CPU/메모리 격리 환경이며, KMS가 Enclave의 해시 증명값(`PCR0`)을 검증해 호스트 root 사용자에게도 평문을 노출하지 않습니다.",
                   "SAP-C03 D2(25%) — 기밀 컴퓨팅(Confidential Computing)"),
        q_item_sap(10, 3, 1, "[SAP-C03 #10] CloudFormation StackSets 서비스 관리형(Service-Managed) 전사 OU 자동 배포",
                   "AWS Organizations의 특정 OU에 새로운 멤버 계정이 생성될 때마다 관리자의 수동 개입 없이 표준 IAM Guardrails·VPC Flow Logs·Config 설정이 자동으로 배포되고, 계정이 OU에서 이동하면 자동 삭제되게 하려면?",
                   "Architecture Context:\n- Dynamic Organizations Account Vending\n- Auto-deploy on OU join, auto-delete on OU leave",
                   [
                       "CloudFormation StackSets를 `SERVICE_MANAGED` 권한 모델 + `AutoDeployment(Enabled=true, RetainStacksOnAccountRemoval=false)`로 OU 대상 생성",
                       "신규 계정마다 수동으로 AWS 콘솔 로그인 후 CLI 스크립트 실행",
                       "Self-managed StackSets로 모든 계정에 수동 IAM Execution Role 미리 복붙",
                       "S3 버킷에 템플릿 파일만 업로드",
                   ], ["A"], "StackSets, SERVICE_MANAGED, AutoDeployment, Organizations",
                   "정답: A\n• StackSets의 `SERVICE_MANAGED` + AutoDeployment를 OU 단위로 지정하면 신규 계정 합류 시 자동 스택 생성·이탈 시 자동 정리가 완전 자동화됩니다.",
                   "SAP-C03 D3(20%) — 멀티어카운트 자동 프로비저닝"),
        q_item_sap(11, 3, 1, "[SAP-C03 #11] 대규모 멀티어카운트 IaC 상태 분리 및 Terraform/CDK Drift·보안 검증 파이프라인",
                   "엔터프라이즈 100개 서비스가 단일 거대 CloudFormation/Terraform 상태 파일로 관리되어 1개 마이크로서비스 배포 시 전체 잠금(Lock)과 블라스트 반경 위험이 발생합니다. 운영 우수성을 높이는 개선안은?",
                   "Architecture Context:\n- Monolithic IaC state bottleneck\n- Need blast radius isolation and automated pre-deploy policy checks",
                   [
                       "계정·환경·워크로드 단위로 IaC 상태를 분할(Layered Stacks)하고 PR 단계에서 `cfn-guard`/OPA 정책 검증 및 Drift Detection 자동화를 통합한다.",
                       "모든 100개 서비스를 수동 콘솔 클릭 운영으로 회귀한다.",
                       "IaC State 잠금(DynamoDB Lock)을 제거하고 동시 덮어쓰기를 허용한다.",
                       "운영 DB와 개발 네트워크를 단일 스택에 영구 결합한다.",
                   ], ["A"], "Layered IaC, Blast Radius, cfn-guard, Drift Automation",
                   "정답: A\n• 상태 분할(네트워크 계층/데이터 계층/앱 계층 분리)과 선언적 정책 검증(Policy as Code)이 대규모 운영 자동화의 핵심입니다.",
                   "SAP-C03 D3(20%) — 대규모 IaC 분할 및 Policy-as-Code"),
        q_item_sap(12, 3, 2, "[SAP-C03 #12] AWS Well-Architected 운영 자동화 — EventBridge + Systems Manager 자가 치유 (2개 선택)",
                   "An operations team wants failed compliance rules and degraded EC2 instance health checks to self-heal automatically with full audit trails.\n\nWhich TWO AWS capabilities enable automated remediation?",
                   "Architecture Context:\n- Large fleet automated remediation\n- Compliance drift & instance health self-healing",
                   [
                       "AWS Config Auto-Remediation triggered via Systems Manager Automation Runbooks.",
                       "Amazon EventBridge rules matching EC2/Health events to invoke Lambda or SSM Automation.",
                       "Manual Slack message polling without Automation APIs.",
                       "Disabling all CloudWatch Alarms to reduce ticket volume.",
                       "Hardcoding admin passwords inside EC2 UserData scripts.",
                   ], ["A", "B"], "EventBridge, SSM Automation, Config Remediation, Self-Healing",
                   "정답: A, B\n• Config Auto-Remediation과 EventBridge → SSM Automation/Lambda 연계는 탐지 즉시 표준 Runbook으로 복구·감사 추적을 남기는 운영 우수성 표준입니다.",
                   "SAP-C03 D3(20%) — 자가 치유(Self-Healing) 아키텍처"),
        q_item_sap(13, 4, 1, "[SAP-C03 #13] NAT Gateway 및 Cross-AZ 데이터 전송 비용 대규모 절감 아키텍처",
                   "월 AWS 청구서 분석 결과 S3/DynamoDB 대용량 ETL 트래픽이 NAT Gateway를 통과하고, EKS Pod들이 3개 AZ에 걸쳐 Cross-AZ DB/서비스 호출을 반복해 데이터 전송 비용이 컴퓨팅 비용을 초과하고 있습니다. 가장 효과적인 비용 절감 조합은?",
                   "Architecture Context:\n- Heavy S3/DynamoDB traffic passing through NAT Gateway ($0.045/GB)\n- Chatty microservices causing Cross-AZ transfer ($0.02/GB roundtrip)",
                   [
                       "S3/DynamoDB용 무료 Gateway VPC Endpoint를 추가하고, EKS/ALB에 Topology Aware Routing(AZ Affinity)을 적용하며, 잦은 서비스 호출은 동일 AZ 우선 배치한다.",
                       "NAT Gateway 개수를 각 서브넷당 5개씩 추가 증설한다.",
                       "모든 트래픽을 Internet Gateway를 거쳐 외부 리전으로 우회한다.",
                       "EC2 인스턴스 타입을 전부 p5 GPU 인스턴스로 상향한다.",
                   ], ["A"], "Gateway Endpoint, Cross-AZ Data Transfer, Topology Aware Routing, FinOps",
                   "정답: A\n• Gateway VPC Endpoint는 시간·GB당 요금이 완전 무료이므로 NAT Gateway S3 트래픽 비용을 즉시 0원으로 만들며, AZ Locality/Topology Aware Routing은 Cross-AZ 트래픽 요금을 대폭 줄여줍니다.",
                   "SAP-C03 D4(15%) — 실무 1순위 AWS 네트워크 비용 최적화"),
        q_item_sap(14, 4, 1, "[SAP-C03 #14] AI/ML 학습용 대용량 고성능 S3 Express One Zone 활용 및 비용 균형",
                   "수십 TB 규모의 모델 체크포인트 읽기/쓰기 지연시간(한 자릿수 ms)이 병목이 되어 고가 GPU 인스턴스 유휴 시간이 발생하고 있습니다. GPU 총비용을 낮추기 위한 최적 스토리지 아키텍처는?",
                   "Architecture Context:\n- GPU training jobs stalled on S3 Standard object latency\n- Frequent reads/writes of active training shards and checkpoints",
                   [
                       "활성 학습 핫셋은 단일 AZ S3 Express One Zone 디렉터리 버킷에 캐싱해 ms 미만 지연을 확보하고, 완료된 아카이브 데이터는 S3 Standard-IA/Glacier로 이동한다.",
                       "모든 학습 샤드를 S3 Glacier Deep Archive에 보관한 채 실시간 학습을 시도한다.",
                       "EBS sc1 콜드 HDD 볼륨 1개를 모든 노드가 순차 마운트한다.",
                       "GPU 인스턴스를 t4g.nano로 교체한다.",
                   ], ["A"], "S3 Express One Zone, Directory Bucket, GPU Cost Optimization",
                   "정답: A\n• S3 Express One Zone은 S3 Standard 대비 최대 10배 빠른 한 자릿수 ms 지연과 50% 낮은 요청 비용을 제공해 GPU 유휴 대기 시간을 줄여 전체 총소유비용(TCO)을 낮춥니다.",
                   "SAP-C03 D4(15%) — AI/HPC 스토리지 성능-비용 최적화"),
        q_item_sap(15, 4, 2, "[SAP-C03 #15] FinOps 전사 거버넌스 — Compute Savings Plans · CUR 2.0 · Data Exports (2개 선택)",
                   "A FinOps lead wants to achieve up to 66% compute savings while retaining flexibility to migrate workloads across EC2 families, Fargate, and Lambda, AND query granular line-item billing with SQL.\n\nWhich TWO AWS solutions meet these requirements?",
                   "Architecture Context:\n- Multi-account FinOps across EC2/Fargate/Lambda\n- Line-item SQL billing analytics pipeline",
                   [
                       "Purchase 1-year or 3-year **Compute Savings Plans** from the Organizations management/payer account.",
                       "Configure **AWS Data Exports (CUR 2.0)** delivered as Parquet to Amazon S3 and analyze via Amazon Athena / QuickSight.",
                       "Purchase zonal Standard Reserved Instances tied rigidly to one EC2 instance type and AZ only.",
                       "Disable Consolidated Billing across member accounts.",
                       "Estimate annual usage manually on paper without Cost Explorer.",
                   ], ["A", "B"], "Compute Savings Plans, CUR 2.0, Data Exports, FinOps",
                   "정답: A, B\n• Compute Savings Plans는 EC2 패밀리·리전·Fargate·Lambda 간 자동 유연 적용을 제공하며, CUR 2.0(Data Exports Parquet) + Athena는 세밀한 FinOps SQL 분석의 표준입니다.",
                   "SAP-C03 D4(15%) — FinOps 구매 유연성 + CUR 2.0"),
        q_item_sap(16, 5, 1, "[SAP-C03 #16] AWS Resilience Hub를 통한 지속적 RPO/RTO 검증 및 CI/CD 게이트",
                   "핵심 결제 애플리케이션의 목표 RTO(15분)·RPO(1분)가 신규 인프라 변경 후에도 여전히 충족되는지 배포 전후 지속적으로 평가하고, 단일 장애 지점(SPOF) 개선 권고를 자동 받으려면?",
                   "Architecture Context:\n- Continuous RTO/RPO posture validation\n- Integration with Terraform/CloudFormation stacks & FIS Chaos Tests",
                   [
                       "AWS Resilience Hub에 애플리케이션과 목표 RTO/RPO 복원력 정책을 등록해 주기적 평가 및 FIS 실험을 연동한다.",
                       "연 1회 수동 PPT 문서 점검으로 대체한다.",
                       "모든 RDS 백업을 비활성화한다.",
                       "EC2 인스턴스를 단일 가용 영역(AZ)에만 몰아 배치한다.",
                   ], ["A"], "AWS Resilience Hub, RTO/RPO, SPOF, Continuous Resilience",
                   "정답: A\n• AWS Resilience Hub는 스택·리소스 토폴로지를 분석해 목표 RTO/RPO 대비 복원력 갭을 식별하고 FIS 테스트 및 경보 생성을 일원화합니다.",
                   "SAP-C03 D5(15%) — 복원력 엔지니어링(Resilience Hub)"),
        q_item_sap(17, 5, 1, "[SAP-C03 #17] Multi-Region Active-Active(Aurora Global + DynamoDB Global Tables + ARC Routing Control)",
                   "글로벌 결제 서비스가 RPO 1초 이내·RTO 60초 이내로 두 리전(`ap-northeast-2` ↔ `ap-southeast-1`) 간 리전 단위 재해 복구를 수행해야 합니다. DNS 캐싱 지연 없이 안전하고 확정적인 트래픽 페일오버를 제어하려면?",
                   "Architecture Context:\n- Dual-region Active-Active / Fast Failover (RTO < 60s, RPO ~1s)\n- Avoid split-brain during Region failover",
                   [
                       "Aurora Global Database(Write Forwarding) + DynamoDB Global Tables + AWS Global Accelerator / Route 53 ARC Routing Control(클러스터 헬스체크 & Safety Rule)을 결합한다.",
                       "단일 리전 EBS 스냅샷을 다른 리전에 주 1회 수동 복사한다.",
                       "Route 53 TTL을 86,400초(24시간)로 고정한다.",
                       "Snowcone 장치를 항공 배송해 복구한다.",
                   ], ["A"], "Route 53 ARC Routing Control, Aurora Global DB, Global Accelerator",
                   "정답: A\n• Route 53 ARC Routing Control은 데이터 평면 안정성이 보장된 분산 클러스터(5개 리전 엔드포인트)에서 Safety Rule(예: 최소 1개 리전 활성 보장)로 Split-Brain 없이 리전 페일오버를 제어합니다.",
                   "SAP-C03 D5(15%) — 미션 크리티컬 리전 전환 제어"),
        q_item_sap(18, 5, 1, "[SAP-C03 #18] 레거시 메인프레임/VMware 대규모 무중단 클라우드 전환 (AWS MGN + DMS CDC)",
                   "온프레미스 VMware 400대 가상머신(Oracle 50TB 포함)을 6개월 내 AWS로 이관해야 합니다. 애플리케이션 재컴파일 없이 블록 수준 실시간 복제로 컷오버 다운타임을 15분 내로 줄이고 Oracle은 PostgreSQL로 이관하려면?",
                   "Architecture Context:\n- 400 VMs Lift-and-Shift (Rehost) with minimal cutover window\n- Heterogenous DB modernization: Oracle -> Aurora PostgreSQL",
                   [
                       "애플리케이션 서버는 AWS Application Migration Service(MGN)로 Rehost하고, Oracle DB는 Schema Conversion Tool(SCT) 변환 후 AWS DMS(Full Load + CDC)로 Aurora PostgreSQL에 무중단 동기화한다.",
                       "400대 서버 전체를 처음부터 수동 재설치하고 2주간 서비스를 전면 중단한다.",
                       "Oracle 덤프 파일을 USB에 담아 전송한다.",
                       "모든 서버를 AWS Lambda 함수 1개로 합친다.",
                   ], ["A"], "AWS MGN, DMS CDC, SCT, Heterogeneous Migration",
                   "정답: A\n• 서버 Rehost의 표준은 AWS MGN(블록 단위 연속 복제), 이기종 DB 전환(Replatform/Refactor)의 표준은 SCT + DMS Full Load & CDC입니다.",
                   "SAP-C03 D5(15%) — 대규모 병행 마이그레이션 패턴"),
        q_item_sap(19, 5, 2, "[SAP-C03 #19] 다중 리전 데이터 정합성 — DynamoDB Global Tables + S3 CRR RTC (2개 선택)",
                   "A multi-region SaaS requires customer session writes in `us-east-1` and `eu-west-1` to replicate automatically with last-writer-wins conflict resolution, AND requires S3 compliance attachments to finish cross-region replication within 15 minutes with SLA tracking.\n\nWhich TWO configurations meet these requirements?",
                   "Architecture Context:\n- Active-active SaaS (`us-east-1` + `eu-west-1`)\n- 15-min deterministic S3 replication SLA",
                   [
                       "Use **Amazon DynamoDB Global Tables** for active-active multi-region key-value replication.",
                       "Enable **S3 Cross-Region Replication (CRR) with Replication Time Control (RTC)** and S3 Replication Metrics.",
                       "Build custom EC2 cron rsync jobs every 24 hours across public S3 buckets.",
                       "Disable S3 Versioning on both source and destination buckets.",
                       "Store global sessions in local `/tmp` files inside Lambda.",
                   ], ["A", "B"], "DynamoDB Global Tables, S3 CRR RTC, 15분 SLA",
                   "정답: A, B\n• DynamoDB Global Tables는 다중 리전 활성-활성 복제를 기본 제공하며, S3 CRR + RTC(Replication Time Control)는 99.99% 객체 15분 내 복제 SLA와 지연 메트릭을 보장합니다.",
                   "SAP-C03 D5(15%) — S3 RTC 15분 SLA + Global Tables"),
        q_item_sap(20, 5, 1, "[SAP-C03 #20] AWS Elastic Disaster Recovery(DRS)로 온프레미스 DR RPO 초 단위·저비용 유지",
                   "온프레미스 데이터센터 150대 서버의 재해복구(DR)를 AWS에 구축하되, 평상시에는 경량 스테이징 영역(저비용 EBS)만 유지하다 재해 선언 시 수분 내 프로덕션 스펙 EC2로 일괄 기동하고 재해 해소 후 Failback까지 지원하려면?",
                   "Architecture Context:\n- 150 on-premises servers\n- Low steady-state DR cost (Pilot-light style block replication)\n- Fast recovery & Failback required",
                   [
                       "AWS Elastic Disaster Recovery (AWS DRS) 연속 블록 복제 및 Launch Template 구성",
                       "평시에도 150대 동일 사양 EC2 Dedicated Host를 유휴 가동",
                       "CloudFront 캐시에 서버 OS 디스크 저장",
                       "Route 53만 다른 IP로 변경",
                   ], ["A"], "AWS Elastic Disaster Recovery, DRS, Pilot Light, Failback",
                   "정답: A\n• AWS DRS는 평소 경량 스테이징 EC2+EBS로 저렴하게 연속 복제를 유지하다가 재해 시 지정된 Launch Template 사양의 EC2를 자동 기동하고 온프레미스 Failback까지 지원합니다.",
                   "SAP-C03 D5(15%) — 온프레미스→AWS DR 표준 서비스"),
    ]

    all_rounds = base_rounds + [round7_meta]
    all_qs = []
    for q in base_qs + r7_qs:
        d = dom_map_obj[int(q["domain_id"])]
        qt = raw["qtypes"][int(q["qtype_id"]) - 1]
        r_obj = round7_meta if q["round_id"] == 7 else next(r for r in base_rounds if r["round_id"] == q["round_id"])
        q_copy = dict(q)
        q_copy["round_code"] = r_obj["round_code"]
        q_copy["round_title"] = r_obj["round_title"]
        q_copy["domain_code"] = d["domain_code"]
        q_copy["domain_name"] = d["domain_name"]
        q_copy["weight_pct"] = d["weight_pct"]
        q_copy["qtype_code"] = qt["qtype_code"]
        q_copy["qtype_name"] = qt["qtype_name"]
        all_qs.append(q_copy)

    for idx, q in enumerate(all_qs, start=1):
        q["question_id"] = idx

    total_q = len(all_qs)
    analytics = []
    for d in new_domains:
        did = d[0]
        dqs = [q for q in all_qs if q["domain_id"] == did]
        analytics.append({
            "domain_id": did,
            "domain_code": d[1],
            "domain_name": d[2],
            "official_weight_pct": d[3],
            "total_questions": len(dqs),
            "rdb_share_pct": round(len(dqs) * 100.0 / total_q, 1),
            "official_count": sum(1 for q in dqs if "PDF" in q["source"]),
            "scenario_count": sum(1 for q in dqs if "PDF" not in q["source"]),
            "single_count": sum(1 for q in dqs if q["select_count"] == 1),
            "multi_count": sum(1 for q in dqs if q["select_count"] > 1),
        })

    if dbp.exists():
        dbp.unlink()
    conn = sqlite3.connect(dbp)
    conn.executescript("""
        CREATE TABLE exam_rounds (round_id INTEGER PRIMARY KEY, round_code TEXT NOT NULL UNIQUE, round_title TEXT NOT NULL, source_type TEXT NOT NULL, focus_topics TEXT NOT NULL);
        CREATE TABLE categories_domain (domain_id INTEGER PRIMARY KEY, domain_code TEXT NOT NULL UNIQUE, domain_name TEXT NOT NULL, weight_pct INTEGER NOT NULL, description TEXT NOT NULL);
        CREATE TABLE categories_qtype (qtype_id INTEGER PRIMARY KEY, qtype_code TEXT NOT NULL UNIQUE, qtype_name TEXT NOT NULL, select_count_label TEXT NOT NULL, description TEXT NOT NULL);
        CREATE TABLE questions (question_id INTEGER PRIMARY KEY AUTOINCREMENT, round_id INTEGER NOT NULL REFERENCES exam_rounds(round_id), question_no INTEGER NOT NULL, domain_id INTEGER NOT NULL REFERENCES categories_domain(domain_id), qtype_id INTEGER NOT NULL REFERENCES categories_qtype(qtype_id), select_count INTEGER NOT NULL, source TEXT NOT NULL, difficulty TEXT NOT NULL, title TEXT NOT NULL, question_text TEXT NOT NULL, architecture_context TEXT NOT NULL, options_json TEXT NOT NULL, correct_options_json TEXT NOT NULL, answer_text TEXT NOT NULL, core_keywords TEXT NOT NULL, explanation TEXT NOT NULL, exam_tip TEXT NOT NULL, UNIQUE(round_id, question_no));
        CREATE TABLE domain_analytics (domain_id INTEGER PRIMARY KEY REFERENCES categories_domain(domain_id), domain_code TEXT NOT NULL, domain_name TEXT NOT NULL, official_weight_pct INTEGER NOT NULL, total_questions INTEGER NOT NULL, rdb_share_pct REAL NOT NULL, official_count INTEGER NOT NULL, scenario_count INTEGER NOT NULL, single_count INTEGER NOT NULL, multi_count INTEGER NOT NULL);
    """)
    conn.executemany("INSERT INTO exam_rounds VALUES (?,?,?,?,?)", [(r["round_id"], r["round_code"], r["round_title"], r["source_type"], r["focus_topics"]) for r in all_rounds])
    conn.executemany("INSERT INTO categories_domain VALUES (?,?,?,?,?)", new_domains)
    conn.executemany("INSERT INTO categories_qtype VALUES (?,?,?,?,?)", [(qt["qtype_id"], qt["qtype_code"], qt["qtype_name"], qt["select_count_label"], qt["description"]) for qt in raw["qtypes"]])
    conn.executemany(
        "INSERT INTO questions (question_id, round_id, question_no, domain_id, qtype_id, select_count, source, difficulty, title, question_text, architecture_context, options_json, correct_options_json, answer_text, core_keywords, explanation, exam_tip) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(q["question_id"], q["round_id"], q["question_no"], q["domain_id"], q["qtype_id"], q["select_count"], q["source"], q["difficulty"], q["title"], q["question_text"], q.get("architecture_context") or "", json.dumps(q["options"], ensure_ascii=False), json.dumps(q["correct_options"]), q["answer_text"], q["core_keywords"], q["explanation"], q["exam_tip"]) for q in all_qs]
    )
    conn.executemany("INSERT INTO domain_analytics VALUES (?,?,?,?,?,?,?,?,?,?)", [(a["domain_id"], a["domain_code"], a["domain_name"], a["official_weight_pct"], a["total_questions"], a["rdb_share_pct"], a["official_count"], a["scenario_count"], a["single_count"], a["multi_count"]) for a in analytics])
    conn.commit()
    with open(sqlp, "w", encoding="utf-8") as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")
    conn.close()

    out = {
        "meta": {
            "cert_id": "aws-sap-c02",
            "exam_code": "SAP-C03",
            "legacy_code": "SAP-C02 (2026.11.16 폐지)",
            "level": "Professional",
            "cert_group": "AWS 클라우드 자격",
            "exam_stage": "필기",
            "title": "AWS Certified Solutions Architect - Professional (SAP-C03 · 구 SAP-C02) 아키텍처 RDB",
            "official_exam_url": "https://aws.amazon.com/certification/certified-solutions-architect-professional/",
            "sample_pdf_url": raw["meta"].get("sample_pdf_url", ""),
            "exam_duration_min": 180,
            "exam_questions_count": 75,
            "passing_score": 750,
            "rounds_count": len(all_rounds),
            "questions_count": total_q,
            "official_sample_count": sum(1 for q in all_qs if "PDF" in q["source"]),
            "scenario_count": sum(1 for q in all_qs if "PDF" not in q["source"]),
            "updated_at": "2026-12-02",
        },
        "rounds": all_rounds,
        "domains": [dom_map_obj[d[0]] for d in new_domains],
        "qtypes": raw["qtypes"],
        "analytics": analytics,
        "questions": all_qs,
    }
    jp.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"SAP-C03 expanded: {len(all_rounds)} rounds, {total_q} questions, 5 domains")


def main():
    expand_soa()
    expand_dva()
    expand_sap()


if __name__ == "__main__":
    main()
