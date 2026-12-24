#!/usr/bin/env python3
"""
Idempotently expand AWS CLF-C02 (140 -> 155) and SAA-C03 (150 -> 165)
with 2026-2027 updated services & GenAI/RAG architecture scenarios.
"""
from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LETTERS = ["A", "B", "C", "D", "E"]


def expand_clf_c02() -> tuple[int, int]:
    path = ROOT / "certs/aws/clf-c02/data/clf_c02_rdb_export.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    base_rounds = [r for r in d["rounds"] if int(r["round_id"]) <= 3]
    base_qs = [q for q in d["questions"] if int(q["round_id"]) <= 3]
    before = len(base_qs)
    next_qid = max(int(q["question_id"]) for q in base_qs) + 1
    dom_map = {int(x["domain_id"]): x for x in d["domains"]}

    r4 = {
        "round_id": 4,
        "round_title": "2026~2027 최신 서비스·GenAI 핵심 (15선)",
        "exam_year": 2026,
        "exam_date": "2026-12-25",
        "agency": "AWS Exam Guide (CLF-C02 최신 반영)",
        "source_type": "AWS CLF-C02 Official Guide (2026)",
        "key_trend": "Amazon Bedrock·Q Business/Developer, GenAI 공동 책임 모델, IAM Identity Center, Cost Optimization Hub, CloudFront OAC, S3 Express One Zone, Well-Architected 6대 기둥",
    }

    def make_q(qno, did, is_multi, title, stem, choices, ans_indices, kw, expl):
        ans_text = " / ".join(f"{LETTERS[i]}) {choices[i]}" for i in ans_indices)
        return {
            "question_id": next_qid + qno - 1,
            "round_id": 4,
            "round_title": r4["round_title"],
            "exam_year": 2026,
            "agency": r4["agency"],
            "question_no": qno,
            "domain_id": did,
            "domain_name": dom_map[did]["domain_name"],
            "qtype_id": 2 if is_multi else 1,
            "qtype": "복수 선택 (2개)" if is_multi else "단일 선택",
            "source": r4["source_type"],
            "source_qid": f"clf26-{qno:02d}",
            "title": title,
            "question_text": stem,
            "choices": choices,
            "answer_index": ans_indices[0] if not is_multi else ans_indices[0],
            "answer_indices": ans_indices,
            "answer_text": ans_text,
            "core_keywords": kw,
            "explanation": expl,
        }

    new_qs = [
        make_q(1, 3, False, "[CLF-C02 #1] Amazon Bedrock 기반 서버리스 생성형 AI 연동",
               "한 기업이 인프라(GPU 서버)를 직접 운영하지 않고 단일 API로 Anthropic Claude, Amazon Nova 등 다양한 파운데이션 모델(FM)을 안전하게 호출하여 생성형 AI 앱을 구축하려 합니다. 가장 적합한 AWS 서비스는?",
               ["Amazon Bedrock", "Amazon EC2 Mac Instances", "AWS Snowcone", "Amazon WorkSpaces"],
               [0], "Amazon Bedrock, Foundation Model, Serverless GenAI",
               "정답: A — Amazon Bedrock은 서버리스 API를 통해 주요 파운데이션 모델(FM)에 접근하고 Guardrails·지식 기반(RAG)·파인튜닝을 관리형으로 제공합니다."),
        make_q(2, 3, False, "[CLF-C02 #2] Bedrock vs SageMaker vs Lex vs Rekognition 구분",
               "개발팀이 사내 문서 저장소를 검색해 답변하는 생성형 AI 챗봇이 아닌, 업로드된 이미지·영상에서 얼굴·텍스트·유해 객체를 탐지하는 컴퓨터 비전 기능을 최소 노력으로 추가하려 합니다. 가장 적합한 AWS 서비스는?",
               ["Amazon Rekognition", "Amazon Bedrock", "Amazon Lex", "Amazon SageMaker JumpStart"],
               [0], "Amazon Rekognition, Amazon Lex, Amazon SageMaker, 서비스 매핑",
               "정답: A — 이미지/영상 분석은 Rekognition, 음성/텍스트 대화형 봇은 Lex, 파운데이션 모델 API는 Bedrock, 커스텀 ML 모델 학습/배포 플랫폼은 SageMaker입니다."),
        make_q(3, 3, False, "[CLF-C02 #3] Amazon Q Business — 기업용 생성형 AI 업무 어시스턴트",
               "경영진이 사내 Confluence, SharePoint, S3 문서에 저장된 정보를 직원 권한(ACL)에 맞춰 자연어로 질의·요약하고 업무 보고서를 작성할 수 있는 완전관리형 생성형 AI 어시스턴트를 찾고 있습니다. 어떤 AWS 서비스를 선택해야 합니까?",
               ["Amazon Q Business", "AWS Artifact", "Amazon Route 53", "AWS CloudHSM"],
               [0], "Amazon Q Business, 기업용 AI 어시스턴트, 권한 기반 검색",
               "정답: A — Amazon Q Business는 40+ 엔터프라이즈 커넥터를 통해 기존 사용자 권한을 유지하면서 사내 데이터 기반 질의응답과 콘텐츠 생성을 수행합니다."),
        make_q(4, 3, False, "[CLF-C02 #4] Amazon Q Developer — 코드 작성·업그레이드·장애 진단",
               "개발팀이 IDE 내에서 코드 자동 완성, 보안 취약점 스캔, Java 버전 업그레이드 변환, AWS 콘솔 오류 진단을 수행하는 AI 도구를 도입하려 합니다. 가장 적합한 서비스는?",
               ["Amazon Q Developer", "AWS Cloud9 SSH", "AWS CodeCommit", "Amazon Athena"],
               [0], "Amazon Q Developer, IDE 코딩 어시스턴트, 코드 변환",
               "정답: A — Amazon Q Developer는 소프트웨어 개발 수명주기 전반(코드 생성·리뷰·버전 업그레이드·AWS 리소스 트러블슈팅)을 지원하는 생성형 AI 개발 도우미입니다."),
        make_q(5, 2, False, "[CLF-C02 #5] 생성형 AI 환경에서의 AWS 공동 책임 모델",
               "Amazon Bedrock을 사용하여 고객 데이터를 처리하는 생성형 AI 애플리케이션에서, '고객 입력 프롬프트의 민감정보 분류 및 출력 응답에 대한 Guardrails 정책 구성'은 누구의 책임입니까?",
               ["고객(Customer)의 책임", "AWS의 전적인 책임", "인터넷 서비스 제공자(ISP)의 책임", "AWS Marketplace 판매자의 책임"],
               [0], "공동 책임 모델, GenAI, Bedrock Guardrails, 데이터 보안",
               "정답: A — AWS는 기반 인프라와 관리형 모델 서빙 환경의 보안을 담당하며, 고객은 입력 데이터·권한·애플리케이션 정책(Guardrails 등)을 책임집니다."),
        make_q(6, 2, False, "[CLF-C02 #6] IAM Identity Center(구 SSO) 중앙 계정 접근 관리",
               "수십 개의 AWS Organizations 멤버 계정과 사내 IdP(Okta/Entra ID)를 연동하여 직원이 장기 액세스 키 없이 단일 로그인(SSO)으로 임시 자격증명을 발급받도록 하려면 어떤 서비스를 사용해야 합니까?",
               ["AWS IAM Identity Center", "IAM 루트 사용자 공용 액세스 키", "Amazon Cognito Unauthenticated Pool", "AWS Shield Standard"],
               [0], "IAM Identity Center, SSO, 임시 자격증명, 멀티어카운트",
               "정답: A — AWS IAM Identity Center는 멀티어카운트 환경에서 외부 IdP 연동 및 임시 자격증명 기반 중앙 집중식 인력 접근 관리를 제공합니다."),
        make_q(7, 2, True, "[CLF-C02 #7] AWS 계정 보안 강화 모범 사례 (2개 선택)",
               "신규 AWS Organizations 환경을 처음 구축할 때 보안팀이 즉시 적용해야 할 모범 사례 2가지는 무엇입니까?",
               ["루트 사용자에 하드웨어 MFA/패스키를 활성화하고 일상 작업에 사용하지 않는다.", "IAM 액세스 키를 소스코드 Git 리포지토리에 커밋해 팀원과 공유한다.", "인력 접근에는 IAM User 대신 IAM Identity Center와 임시 역할을 사용한다.", "모든 S3 버킷의 퍼블릭 액세스 차단을 비활성화한다.", "CloudTrail 로깅을 운영 계정에서만 비활성화한다."],
               [0, 2], "루트 MFA, 패스키, IAM Identity Center, 최소 권한",
               "정답: A, C — 루트 사용자에는 피싱 방지 MFA(패스키/FIDO)를 적용하고 일상 작업을 금지하며, 장기 자격증명 대신 IAM Identity Center 및 IAM Role을 사용합니다."),
        make_q(8, 2, False, "[CLF-C02 #8] Amazon Bedrock Guardrails 유해 콘텐츠·PII 차단",
               "고객 대상 생성형 AI 챗봇이 비속어, 허위(환각) 답변, 또는 주민등록번호/신용카드 번호 같은 개인정보(PII)를 노출하지 않도록 중앙 안전 정책을 강제하려면 어떤 기능을 사용합니까?",
               ["Amazon Bedrock Guardrails", "AWS Snowball Edge", "Amazon Route 53 Resolver", "AWS Budgets"],
               [0], "Bedrock Guardrails, PII 필터링, 환각 완화",
               "정답: A — Amazon Bedrock Guardrails는 주제 거부, 유해 콘텐츠 필터, PII 마스킹/차단, 컨텍스트 기반 근거 확인(Grounding Check)을 제공합니다."),
        make_q(9, 1, False, "[CLF-C02 #9] AWS Well-Architected Framework 6대 기둥 — 지속가능성",
               "탄소 발자국을 줄이고 미사용 리소스를 제거하며 AWS Graviton 프로세서 등 에너지 효율이 높은 하드웨어를 선택하는 원칙을 다루는 AWS Well-Architected Framework 기둥은?",
               ["지속가능성 (Sustainability)", "운영 우수성 (Operational Excellence)", "보안 (Security)", "성능 효율성 (Performance Efficiency)"],
               [0], "Well-Architected, Sustainability, Graviton, 탄소 절감",
               "정답: A — AWS Well-Architected 6대 기둥(운영 우수성·보안·안정성·성능 효율성·비용 최적화·지속가능성) 중 환경 영향 최소화와 에너지 효율은 지속가능성 기둥입니다."),
        make_q(10, 1, False, "[CLF-C02 #10] AWS Well-Architected Tool 활용 목적",
               "아키텍처 설계가 AWS 클라우드 모범 사례를 준수하는지 체크리스트 기반으로 자체 검토하고 고위험 항목(HRI) 개선 계획을 추적하는 무료 AWS 서비스는?",
               ["AWS Well-Architected Tool", "AWS CloudHSM", "Amazon Macie", "AWS Transit Gateway"],
               [0], "Well-Architected Tool, HRI, 모범 사례 점검",
               "정답: A — AWS Well-Architected Tool은 무료로 워크로드 아키텍처를 6대 기둥 기준으로 진단하고 개선 리포트를 제공합니다."),
        make_q(11, 4, False, "[CLF-C02 #11] AWS Cost Optimization Hub 통합 절감 권고",
               "조직 내 여러 계정과 리전에 걸쳐 유휴 리소스 삭제, EC2/RDS 라이트사이징, Graviton 전환, Savings Plans 구매 등의 비용 절감 기회를 한 화면에서 비교·집계해 주는 도구는?",
               ["AWS Cost Optimization Hub", "AWS CloudTrail", "AWS Config", "Amazon Inspector"],
               [0], "Cost Optimization Hub, Compute Optimizer, FinOps, Savings Plans",
               "정답: A — AWS Cost Optimization Hub는 Compute Optimizer와 Billing 권고사항을 조직 전체에서 통합·중복 제거하여 월 예상 절감액 순으로 보여줍니다."),
        make_q(12, 4, False, "[CLF-C02 #12] Savings Plans vs 온디맨드 vs 스팟 인스턴스",
               "특정 인스턴스 패밀리나 리전에 묶이지 않고 EC2·Fargate·Lambda 전반에 걸쳐 1년 또는 3년 동안 일정 시간당 사용량($/hr)을 약정하여 최대 66% 비용을 절감하는 구매 모델은?",
               ["Compute Savings Plans", "On-Demand Instances", "Dedicated Hosts", "EC2 Capacity Blocks"],
               [0], "Compute Savings Plans, Fargate, Lambda, 비용 최적화",
               "정답: A — Compute Savings Plans는 인스턴스 패밀리·OS·리전·테넌시는 물론 Fargate/Lambda까지 유연하게 할인을 적용합니다."),
        make_q(13, 3, False, "[CLF-C02 #13] S3 Express One Zone 초저지연 스토리지 클래스",
               "동일 가용 영역(Single AZ) 내에서 밀리초(1~2ms) 수준의 일관된 초저지연 데이터 접근을 제공하며 대규모 ML 학습 체크포인트와 실시간 분석에 최적화된 S3 스토리지 클래스는?",
               ["S3 Express One Zone", "S3 Glacier Deep Archive", "S3 Standard-IA", "S3 Glacier Flexible Retrieval"],
               [0], "S3 Express One Zone, Directory Bucket, 초저지연",
               "정답: A — S3 Express One Zone은 Directory 버킷을 사용하여 단일 AZ 내 최고 속도의 요청 지연시간과 높은 처리량을 제공합니다."),
        make_q(14, 3, False, "[CLF-C02 #14] Amazon CloudFront OAC 기반 S3 정적 콘텐츠 보호",
               "S3 버킷에 저장된 정적 웹사이트 파일을 퍼블릭으로 열지 않고 오직 지정된 Amazon CloudFront 배포를 통해서만 접근하도록 강제하는 권장 보안 기능은?",
               ["Origin Access Control (OAC)", "S3 Public Read ACL", "VPC Internet Gateway", "IAM Root Key"],
               [0], "CloudFront OAC, S3 정적 보안, SigV4",
               "정답: A — OAC(Origin Access Control)는 기존 OAI를 대체하는 최신 권장 방식으로, 모든 리전과 SSE-KMS 암호화 버킷, POST/PUT 등 HTTP 메서드를 지원합니다."),
        make_q(15, 4, True, "[CLF-C02 #15] AWS Organizations 통합 결제 장점 (2개 선택)",
               "여러 부서의 AWS 계정을 하나의 AWS Organizations에 연결하고 통합 결제(Consolidated Billing)를 활성화할 때 얻는 대표적인 이점 2가지는?",
               ["모든 멤버 계정의 사용량을 합산해 볼륨 할인(Volume Discount) 계층에 더 빨리 도달한다.", "별도 설정 없이 모든 계정의 S3 버킷이 자동으로 인터넷에 공개된다.", "모든 계정의 요금을 단일 청구서로 통합 조회하고 RI/Savings Plans 할인을 공유한다.", "개별 계정의 IAM 권한이 자동으로 삭제된다.", "모든 계정의 월별 데이터 전송량이 무제한 무료가 된다."],
               [0, 2], "AWS Organizations, Consolidated Billing, 볼륨 할인, 단일 청구서",
               "정답: A, C — 통합 결제는 단일 청구서 관리, 전체 사용량 합산 볼륨 할인, RI 및 Savings Plans 할인 공유가 핵심 장점입니다."),
    ]

    all_rounds = base_rounds + [r4]
    all_qs = base_qs + new_qs
    total = len(all_qs)

    by_dom: Counter[int] = Counter()
    dom_single: Counter[int] = Counter()
    dom_multi: Counter[int] = Counter()
    dom_pdf: Counter[int] = Counter()
    dom_mit: Counter[int] = Counter()
    for q in all_qs:
        did = int(q["domain_id"])
        by_dom[did] += 1
        if len(q.get("answer_indices") or []) > 1:
            dom_multi[did] += 1
        else:
            dom_single[did] += 1
        src = str(q.get("source", ""))
        if "PDF" in src:
            dom_pdf[did] += 1
        else:
            dom_mit[did] += 1

    d["rounds"] = all_rounds
    d["questions"] = all_qs
    d["analytics"] = [
        {
            "domain_id": int(dom["domain_id"]),
            "domain_name": dom["domain_name"],
            "official_weight_pct": dom["official_weight_pct"],
            "total_questions": by_dom[int(dom["domain_id"])],
            "share_pct": round(by_dom[int(dom["domain_id"])] * 100.0 / total, 1),
            "single_count": dom_single[int(dom["domain_id"])],
            "multi_count": dom_multi[int(dom["domain_id"])],
            "pdf_count": dom_pdf[int(dom["domain_id"])],
            "mit_count": dom_mit[int(dom["domain_id"])],
        }
        for dom in d["domains"]
    ]
    d["meta"].update(
        {
            "rounds_count": len(all_rounds),
            "questions_count": total,
            "rounds_range": f"공식 샘플 10 + 모의 A/B(130) + 2026~2027 GenAI·최신 15선 (총 {total}문항)",
            "updated_at": "2026-12-25",
        }
    )
    path.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return before, total


def expand_saa_c03() -> tuple[int, int]:
    path = ROOT / "certs/aws/saa-c03/data/saa_c03_rdb_export.json"
    d = json.loads(path.read_text(encoding="utf-8"))
    base_rounds = [r for r in d["rounds"] if int(r["round_id"]) <= 4]
    base_qs = [q for q in d["questions"] if int(q["round_id"]) <= 4]
    before = len(base_qs)
    next_qid = max(int(q["question_id"]) for q in base_qs) + 1
    dom_map = {int(x["domain_id"]): x for x in d["domains"]}

    r5 = {
        "round_id": 5,
        "round_code": "SAA_C03_2026_MODERN",
        "round_title": "2026~2027 최신 아키텍처·GenAI RAG 심화 (15선)",
        "source_name": "AWS SAA-C03 Official Guide (2026)",
        "question_target": 15,
        "description": "Serverless RAG(Bedrock+OpenSearch Serverless), VPC Lattice, S3 Express One Zone, Aurora Zero-ETL, EventBridge Pipes, Route 53 ARC, Air-gapped Backup, Graviton4 FinOps 심화 15문항",
    }

    def make_q(qno, did, is_multi, title, stem, choices, ans_indices, kw, expl):
        dom = dom_map[did]
        keys = ", ".join(LETTERS[i] for i in ans_indices)
        ans_text = f"{keys} — " + " / ".join(f"{LETTERS[i]}) {choices[i]}" for i in ans_indices)
        return {
            "question_id": next_qid + qno - 1,
            "round_id": 5,
            "round_code": r5["round_code"],
            "round_title": r5["round_title"],
            "question_no": qno,
            "domain_id": did,
            "domain_code": dom["domain_code"],
            "domain_name": dom["domain_name"],
            "domain_name_en": dom["domain_name_en"],
            "official_weight_pct": dom["official_weight_pct"],
            "qtype_id": 2 if is_multi else 1,
            "qtype": "MULTI" if is_multi else "SINGLE",
            "qtype_name": "복수 선택 (Multiple Response)" if is_multi else "단일 선택 (Single Choice)",
            "source": r5["source_name"],
            "source_ref_id": f"saa26-{qno:02d}",
            "language": "ko",
            "title": title,
            "question_text": stem,
            "choices": [{"key": LETTERS[i], "text": c} for i, c in enumerate(choices)],
            "answer_index": None if is_multi else ans_indices[0],
            "answer_indices": ans_indices,
            "answer_keys": keys,
            "answer_text": ans_text,
            "keywords": kw,
            "explanation": expl,
        }

    new_qs = [
        make_q(1, 1, True, "[SAA-C03 #1] 프라이빗 VPC 내 서버리스 RAG 아키텍처 (2개 선택)",
               "금융회사가 인터넷 노출 없이 사내 PDF 문서를 기반으로 생성형 AI RAG 시스템을 구축하려 합니다. 벡터 저장소와 Bedrock 호출 트래픽을 모두 AWS 백본망 내부로만 유지하고 운영 오버헤드를 최소화할 조합 2가지는?",
               ["Amazon Bedrock Knowledge Bases에 S3 문서 버킷과 Amazon OpenSearch Serverless 벡터 스토어를 연결한다.", "Bedrock Runtime용 VPC Interface Endpoint(PrivateLink)를 구성해 프라이빗 서브넷에서 호출한다.", "모든 문서를 퍼블릭 S3 버킷에 업로드하고 NAT Gateway를 통해 외부 API를 호출한다.", "EC2 GPU 클러스터를 수동으로 24시간 상시 구동하고 오픈소스 DB를 직접 패치한다.", "IAM 루트 액세스 키를 Lambda 환경변수에 하드코딩한다."],
               [0, 1], ["Amazon Bedrock", "OpenSearch Serverless", "PrivateLink", "Serverless RAG"],
               "정답: A, B — S3 + Bedrock Knowledge Bases + OpenSearch Serverless는 운영 부담이 없는 서버리스 RAG 구성이며, PrivateLink(VPC Interface Endpoint)로 인터넷 노출 없이 안전하게 호출합니다."),
        make_q(2, 1, False, "[SAA-C03 #2] Bedrock Guardrails + KMS CMK 기반 규제 준수",
               "헬스케어 기업이 Amazon Bedrock 호출 시 환자 개인건강정보(PHI) 노출을 차단하고, 고객 관리형 키(CMK)로 모델 커스터마이징 데이터와 호출 로그를 암호화하며 감사 추적을 남겨야 합니다. 가장 적절한 설계는?",
               ["Bedrock Guardrails(PII 마스킹/차단) + SSE-KMS(CMK) 암호화 + Model Invocation Logging(CloudWatch/S3) 활성화", "퍼블릭 ALB 뒤에 자체 HTTP 프록시만 배치하고 암호화 해제", "CloudTrail을 비활성화하고 IAM *:* 관리자 권한 부여", "프롬프트 로그를 이메일로 담당자에게 매시간 전송"],
               [0], ["Bedrock Guardrails", "AWS KMS", "Model Invocation Logging", "HIPAA"],
               "정답: A — Bedrock Guardrails는 실시간 입출력 안전/PII 제어를 제공하고, KMS CMK와 Invocation Logging으로 데이터 보호·감사 요건을 충족합니다."),
        make_q(3, 1, False, "[SAA-C03 #3] Amazon VPC Lattice 제로트러스트 서비스 간 통신",
               "서로 다른 AWS 계정과 중복되지 않는 여러 VPC(EKS, ECS, Lambda 혼재)에 배포된 마이크로서비스들이 복잡한 Transit Gateway/Peering 라우팅이나 사이드카 프록시 없이 mTLS·IAM AuthPolicy 기반 서비스 간 인증과 트래픽 가중치 라우팅을 구현하려면?",
               ["Amazon VPC Lattice 서비스 네트워크 및 IAM Auth Policy 적용", "모든 서비스에 퍼블릭 IPv4와 0.0.0.0/0 보안그룹 허용", "VPC마다 ClassicLink 활성화", "DNS 라운드 로빈만으로 인증 처리"],
               [0], ["VPC Lattice", "Zero Trust", "IAM Auth Policy", "Service-to-Service"],
               "정답: A — VPC Lattice는 L7 수준에서 다중 VPC/계정·이종 컴퓨팅(EKS/ECS/Lambda/EC2) 간 서비스 디스커버리, mTLS, IAM 인증/인가 및 카나리 라우팅을 중앙 관리합니다."),
        make_q(4, 1, False, "[SAA-C03 #4] IAM Access Analyzer 기반 최소 권한 정책 자동 생성",
               "개발팀이 초기 테스트 동안 넓은 권한으로 동작하던 EC2/ECS 작업 역할을 프로덕션 배포 전 실제 호출 이력(CloudTrail)에 근거해 최소 권한 IAM 정책으로 축소하려 합니다. 가장 운영 효율적인 방법은?",
               ["IAM Access Analyzer 정책 생성 기능을 사용해 CloudTrail 최근 활동 기반 최소 권한 정책 초안 생성", "보안팀이 수작업으로 6개월치 모든 CloudTrail JSON을 엑셀로 분류", "AdministratorAccess를 그대로 유지하고 SCP만 제거", "모든 역할을 단일 공유 IAM User 액세스 키로 통합"],
               [0], ["IAM Access Analyzer", "Least Privilege", "CloudTrail", "Policy Generation"],
               "정답: A — IAM Access Analyzer는 최대 90일 CloudTrail 이벤트를 분석해 실제로 사용된 액션만 포함한 최소 권한 IAM 정책을 자동 생성합니다."),
        make_q(5, 1, False, "[SAA-C03 #5] CloudFront Origin Access Control(OAC) + SSE-KMS S3",
               "민감 리포트를 SSE-KMS 고객 관리형 키로 암호화해 S3에 저장하고 CloudFront로 전 세계 권한 사용자에게만 제공해야 합니다. 기존 OAI 대신 권장되는 아키텍처는?",
               ["CloudFront OAC(SigV4) 구성 + S3 버킷 정책 및 KMS 키 정책에 cloudfront.amazonaws.com 서비스 주체 허용", "S3 버킷에 퍼블릭 읽기 권한 부여 후 KMS 암호화 해제", "CloudFront OAI로 SSE-KMS 버킷 직접 연결", "모든 사용자에게 AWS 콘솔 읽기 전용 계정 발급"],
               [0], ["CloudFront OAC", "SSE-KMS", "Amazon S3", "SigV4"],
               "정답: A — OAC는 SigV4 서명을 지원하므로 기존 OAI와 달리 SSE-KMS 암호화 S3 오리진과 원활하게 연동됩니다."),
        make_q(6, 2, False, "[SAA-C03 #6] AWS Backup Logically Air-Gapped Vault 랜섬웨어 복원력",
               "운영 계정 관리자 자격증명이 탈취되어도 백업이 영구 삭제되지 않도록 AWS 소유 KMS 키로 격리된 불변(WORM) 볼트에 백업을 보관하고, 사고 발생 시 별도 클린룸 계정으로 즉시 복구할 수 있는 설계는?",
               ["AWS Backup Logically Air-Gapped Vault 구성 및 AWS RAM을 통한 복구 계정 공유", "동일 계정의 표준 EBS 스냅샷만 주간 보관", "EC2 인스턴스 스토어에 로컬 rsync 백업", "S3 버킷에 버전 관리 없이 단일 복사본 저장"],
               [0], ["AWS Backup", "Logically Air-Gapped Vault", "AWS RAM", "Ransomware"],
               "정답: A — Logically Air-Gapped Vault는 기본 불변성과 AWS 관리 키 격리로 침해 계정에서도 백업을 지킬 수 있으며 RAM 공유로 안전한 복구를 지원합니다."),
        make_q(7, 2, False, "[SAA-C03 #7] Route 53 ARC Zonal Shift / Zonal Autoshift",
               "단일 가용 영역(AZ)에 일시적 네트워크 저하·전원 이상이 발생했을 때, 애플리케이션 재배포 없이 AWS가 또는 운영자가 신속히 문제 AZ에서 정상 AZ로 ALB/NLB 트래픽을 우회하고 회복 시 자동 복귀하도록 구성하려면?",
               ["Amazon Route 53 Application Recovery Controller (ARC) Zonal Shift 및 Zonal Autoshift 활성화", "수동으로 매시간 Route 53 A 레코드 TTL을 86400초로 변경", "모든 리소스를 단일 AZ에 몰아 배치", "S3 정적 리다이렉트로 동적 API 트래픽 전환"],
               [0], ["Route 53 ARC", "Zonal Shift", "Zonal Autoshift", "Multi-AZ"],
               "정답: A — Route 53 ARC의 Zonal Shift/Autoshift는 AZ 장애 징후 감지 시 몇 초 내에 문제 AZ의 트래픽을 건강한 AZ로 자동 우회시켜 가용성을 지킵니다."),
        make_q(8, 2, False, "[SAA-C03 #8] EventBridge Pipes 기반 무서버리스 점대점 통합",
               "SQS 큐에 적재된 주문 이벤트를 필터링하고 Lambda로 경량 변환한 뒤 Step Functions 워크플로우를 실행하려 합니다. 폴링·재시도·배치 처리용 글루(Glue) 코드를 직접 작성하지 않고 구현하려면?",
               ["Amazon EventBridge Pipes (Source: SQS → Filter → Enrichment: Lambda → Target: Step Functions)", "EC2에 상시 Python while True 폴링 데몬 배포", "S3 정적 이벤트로 직접 Step Functions 호출 불가하므로 crontab 사용", "SNS SMS 토픽으로 JSON 페이로드 전체 브로드캐스트"],
               [0], ["EventBridge Pipes", "SQS", "Step Functions", "Decoupling"],
               "정답: A — EventBridge Pipes는 SQS/Kinesis/DynamoDB Streams 등에서 타깃으로 연결하는 포인트-투-포인트 통합을 필터링·강화(Enrichment)와 함께 관리형으로 제공합니다."),
        make_q(9, 2, False, "[SAA-C03 #9] RDS Proxy + Multi-AZ Failover 커넥션 급증 방어",
               "수백 개의 AWS Lambda 동시 실행이 Aurora PostgreSQL에 직접 연결하면서 DB 커넥션 고갈이 발생하고, 장애 조치(Failover) 시 수십 초간 애플리케이션 오류가 이어집니다. 가장 효과적인 해결책은?",
               ["Amazon RDS Proxy를 Lambda와 Aurora 사이에 배치해 커넥션 풀링 및 빠른 Failover 지원", "Lambda 최대 동시성을 1로 제한", "Aurora 인스턴스에 퍼블릭 IP를 부여해 외부 NAT 경유 연결", "매 Lambda 호출마다 새 Read Replica 생성"],
               [0], ["Amazon RDS Proxy", "AWS Lambda", "Aurora", "Connection Pooling"],
               "정답: A — RDS Proxy는 서버리스 연결을 재사용(풀링)해 DB 메모리/커넥션 부하를 줄이고, 장애 조치 시 대기 노드로의 전환 시간을 최대 66%까지 단축합니다."),
        make_q(10, 3, False, "[SAA-C03 #10] S3 Express One Zone 기반 초저지연 ML 학습 스토리지",
               "수백 대의 GPU 노드가 수억 개의 작은 학습 샤드 파일을 반복 읽는 분산 ML 작업에서 S3 Standard 대비 한 자릿수 밀리초(1~2ms) 지연시간과 높은 요청 처리량을 최소 변경으로 달성하려면?",
               ["동일 AZ에 배치된 S3 Express One Zone (Directory Bucket) 사용", "S3 Glacier Flexible Retrieval 사용", "CloudFront 오리진을 NFS로 마운트", "EBS gp2 볼륨에 매일 수동 복사"],
               [0], ["S3 Express One Zone", "Directory Bucket", "ML Training", "Low Latency"],
               "정답: A — S3 Express One Zone은 컴퓨트와 동일 AZ에 데이터를 배치해 기존 S3 API와 호환되면서 한 자릿수 ms 지연시간과 10배 빠른 요청 속도를 제공합니다."),
        make_q(11, 3, False, "[SAA-C03 #11] Aurora Zero-ETL integration with Amazon Redshift",
               "운영 중인 Amazon Aurora MySQL의 트랜잭션 변경 데이터를 별도 Glue/DMS ETL 파이프라인 작성·유지보수 없이 수 초 이내에 Amazon Redshift 데이터 웨어하우스로 거의 실시간 복제해 분석하려면?",
               ["Amazon Aurora Zero-ETL integration with Amazon Redshift 구성", "매일 자정 mysqldump를 크론으로 S3 업로드 후 수동 COPY", "Lambda로 행 단위 INSERT마다 Redshift 직접 동기 호출", "EC2에 자체 Kafka + Debezium 클러스터 수동 운영"],
               [0], ["Aurora Zero-ETL", "Amazon Redshift", "Near Real-Time Analytics"],
               "정답: A — Aurora Zero-ETL 통합은 별도 ETL 파이프라인 코드 없이 변경 데이터를 수 초 내에 Redshift로 자동 복제하여 운영 부담을 제거합니다."),
        make_q(12, 3, False, "[SAA-C03 #12] CloudFront Origin Shield 캐시 적중률 극대화",
               "여러 지역 엣지 캐시가 미스 발생 시 동시에 온프레미스 오리진 서버로 대량 요청을 보내 병목이 발생합니다. 글로벌 오리진 부하를 최소화하고 캐시 히트율을 극대화할 CloudFront 기능은?",
               ["CloudFront Origin Shield 활성화 (단일 중앙 캐시 계층 추가)", "TTL을 0초로 설정", "모든 엣지 로케이션 비활성화", "Lambda@Edge로 모든 요청을 직접 오리진으로 포워딩"],
               [0], ["CloudFront Origin Shield", "Cache Hit Ratio", "Origin Offload"],
               "정답: A — Origin Shield는 지역 엣지 캐시와 오리진 사이에 단일 중앙 집중식 캐싱 계층을 두어 중복 오리진 요청(Request Collapsing)을 크게 줄입니다."),
        make_q(13, 4, True, "[SAA-C03 #13] Amazon EKS FinOps — Karpenter + Graviton4 + Spot (2개 선택)",
               "Amazon EKS 마이크로서비스 클러스터의 컴퓨팅 비용을 최대 60% 절감하면서 트래픽 급증 시 수십 초 내에 Pod 요구 리소스에 맞는 최적 노드를 자동 프로비저닝·통합(Consolidation)하려는 조합 2가지는?",
               ["Karpenter(또는 EKS Auto Mode)를 도입해 Pod 기반 동적 노드 프로비저닝과 유휴 노드 통합(Consolidation)을 적용한다.", "상태 비저장 워크로드를 ARM64(AWS Graviton) 및 Spot 인스턴스 풀로 다중화해 실행한다.", "모든 Pod에 과도한 CPU/메모리 requests를 고정하고 1년 내내 최대치로 유지한다.", "Cluster Autoscaler를 끄고 수동으로 m5.24xlarge 노드를 상시 배치한다.", "로그 출력을 모두 S3 Glacier 대신 고가 EBS io2로 장기 보관한다."],
               [0, 1], ["Amazon EKS", "Karpenter", "Graviton", "Spot Instances", "FinOps"],
               "정답: A, B — Karpenter/EKS Auto Mode의 실시간 빈패킹·통합과 Graviton(arm64) + Spot 조합이 EKS 비용 최적화의 핵심 정석입니다."),
        make_q(14, 4, False, "[SAA-C03 #14] 퍼블릭 IPv4 과금 절감 및 VPC IPAM 설계",
               "수천 대의 내부 배치 EC2·NAT·Fargate 태스크가 불필요하게 할당된 퍼블릭 IPv4 주소로 인해 월별 네트워크 비용이 급증했습니다. 보안과 비용을 동시에 개선하는 최적 설계는?",
               ["프라이빗 서브넷으로 워크로드 이동 + S3/DynamoDB Gateway VPC Endpoint + 필요 시 IPv6/egress-only IGW 전환", "모든 서브넷에 퍼블릭 IPv4 자동 할당 유지", "VPC마다 추가 NAT Gateway 5개씩 분산 배치", "EBS 스냅샷을 삭제해 IPv4 비용 상쇄"],
               [0], ["Public IPv4 Cost", "VPC Gateway Endpoint", "IPv6", "FinOps"],
               "정답: A — 퍼블릭 IPv4 시간당 과금을 줄이려면 불필요한 퍼블릭 IP를 제거하고, S3/DynamoDB는 무료 Gateway VPC Endpoint를 사용하며, 아웃바운드 전용 통신은 IPv6 + Egress-Only IGW를 활용합니다."),
        make_q(15, 4, False, "[SAA-C03 #15] S3 Storage Lens + Intelligent-Tiering 자동 비용 최적화",
               "수백 개 버킷에 수 페타바이트의 객체가 저장되어 있으며 어떤 접두사가 액세스되지 않는지 예측할 수 없습니다. 수동 분석 없이 검색 오버헤드 없는 자동 계층 이동과 조직 전체 스토리지 가시화를 동시에 달성하려면?",
               ["S3 Intelligent-Tiering(모니터링 수수료만, 검색 수수료 없음) + S3 Storage Lens 조직 대시보드 활성화", "모든 객체를 수동으로 S3 Glacier Deep Archive로 즉시 이동", "모든 버킷을 S3 Express One Zone으로 일괄 복사", "CloudTrail 데이터 이벤트를 매일 수작업 집계"],
               [0], ["S3 Intelligent-Tiering", "S3 Storage Lens", "Cost Optimization"],
               "정답: A — 예측 불가능한 액세스 패턴에는 검색 수수료 없는 S3 Intelligent-Tiering이 최적이며, S3 Storage Lens로 계정·버킷·접두사 단위 사용량·비용 지표를 통합 가시화합니다."),
    ]

    all_rounds = base_rounds + [r5]
    all_qs = base_qs + new_qs
    total = len(all_qs)

    by_dom: Counter[int] = Counter()
    dom_single: Counter[int] = Counter()
    dom_multi: Counter[int] = Counter()
    dom_pdf: Counter[int] = Counter()
    dom_other: Counter[int] = Counter()
    single_total = multi_total = 0
    src_counts: Counter[str] = Counter()

    for q in all_qs:
        did = int(q["domain_id"])
        by_dom[did] += 1
        if len(q.get("answer_indices") or []) > 1:
            dom_multi[did] += 1
            multi_total += 1
        else:
            dom_single[did] += 1
            single_total += 1
        src = str(q.get("source", ""))
        src_counts[src] += 1
        if "PDF" in src:
            dom_pdf[did] += 1
        else:
            dom_other[did] += 1

    old_an = {int(a["domain_id"]): a for a in d["analytics"]}
    d["rounds"] = all_rounds
    d["questions"] = all_qs
    d["analytics"] = [
        {
            "domain_id": int(dom["domain_id"]),
            "domain_code": dom["domain_code"],
            "domain_name": dom["domain_name"],
            "domain_name_en": dom["domain_name_en"],
            "official_weight_pct": dom["official_weight_pct"],
            "total_questions": by_dom[int(dom["domain_id"])],
            "bank_share_pct": round(by_dom[int(dom["domain_id"])] * 100.0 / total, 1),
            "single_count": dom_single[int(dom["domain_id"])],
            "multi_count": dom_multi[int(dom["domain_id"])],
            "official_pdf_count": dom_pdf[int(dom["domain_id"])],
            "mit_count": dom_other[int(dom["domain_id"])],
            "top_keywords": old_an.get(int(dom["domain_id"]), {}).get("top_keywords", ""),
        }
        for dom in d["domains"]
    ]
    d["meta"].update(
        {
            "rounds_count": len(all_rounds),
            "questions_count": total,
            "single_count": single_total,
            "multi_count": multi_total,
            "sources_breakdown": dict(src_counts),
            "updated_at": "2026-12-25",
        }
    )
    path.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return before, total


def main() -> None:
    c_before, c_after = expand_clf_c02()
    s_before, s_after = expand_saa_c03()
    print(f"CLF-C02: {c_before} -> {c_after} (+{c_after - c_before})")
    print(f"SAA-C03: {s_before} -> {s_after} (+{s_after - s_before})")


if __name__ == "__main__":
    main()
