#!/usr/bin/env python3
"""
Idempotently expand 2026-2027 updated-syllabus questions for:
  1. isec-written (KCA 2027.1.1~): 150 -> 170 Qs (Round 6: 20 Qs)
  2. isec (KCA 2027.1.1~): 160 + 15 pred -> 160 + 20 pred = 180 Qs
  3. itpe (Q-Net 2027~2030): 670 + 20 pred -> 670 + 30 pred = 700 topics
  4. bda (K-Data 2027 제14회~): 110 -> 126 Qs (Round 13: Written +10, Practical +6)
  5. sqld (K-Data 50-MCQ era): 110 -> 125 Qs (Round 6: 15 Qs)
  6. adsp (K-Data 제40회~ 50-MCQ): 137 -> 157 Qs (Round 48: 20 Qs)
"""
from __future__ import annotations

import json
import sqlite3
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def expand_isec_written():
    data_dir = ROOT / "certs/isec-written/data"
    jp = data_dir / "isec_written_rdb_export.json"
    dbp = data_dir / "isec_written_exam.db"
    sqlp = data_dir / "schema_and_data.sql"

    raw = json.loads(jp.read_text(encoding="utf-8"))
    base_rounds = [r for r in raw["rounds"] if int(r["round_id"]) <= 5]
    base_qs = [q for q in raw["questions"] if int(q["round_id"]) <= 5]
    domains = raw["domains"]
    dom_map = {d["domain_id"]: d for d in domains}

    r6 = {
        "round_id": 6,
        "round_title": "2027 KCA 개정 출제기준 신설 영역 20선",
        "exam_year": 2027,
        "exam_date": "2027-01-01",
        "agency": "KCA (2027~2029 개정기준)",
        "key_trend": "클라우드 IaaS/PaaS/SaaS·IMDSv2, 컨테이너(Trivy/ScoutSuite), SDN·SASE·ZTNA·XDR, REST API 보안, PQC·딥페이크·블록체인, CSAP·클라우드컴퓨팅법",
    }

    def q(qno, did, title, text, choices, ans_idx, kw, expl, code=""):
        return {
            "round_id": 6,
            "round_title": r6["round_title"],
            "exam_year": 2027,
            "agency": r6["agency"],
            "question_no": qno,
            "domain_id": did,
            "domain_name": dom_map[did]["domain_name"],
            "title": title,
            "question_text": text,
            "code_or_log": code,
            "choices": choices,
            "answer_index": ans_idx,
            "answer_indices": [ans_idx],
            "answer_text": f"{ans_idx + 1}번: {choices[ans_idx]}",
            "explanation": expl,
            "keywords": kw,
            "source": "2027 KCA 개정 출제기준 대비 신규 문항",
        }

    new_qs = [
        q(1, 1, "클라우드 서비스 유형별(IaaS·PaaS·SaaS) 보안 책임 경계 구분",
          "2027 개정 정보보안기사 시스템 보안에서 다루는 클라우드 서비스 유형별 고객(이용자) 보안 관리 책임 범위 중, 고객이 게스트 OS 패치·방화벽·미들웨어를 직접 관리해야 하는 모델은?",
          ["IaaS (Infrastructure as a Service)", "PaaS (Platform as a Service)", "SaaS (Software as a Service)", "FaaS (Serverless Function)"],
          0, "클라우드 책임공유모델, IaaS, PaaS, SaaS",
          "IaaS는 하이퍼바이저·물리 인프라까지는 클라우드 제공자(CSP)가 담당하지만, 게스트 OS 보안 패치·호스트 방화벽·애플리케이션·데이터 관리는 고객 책임입니다."),
        q(2, 1, "클라우드 인스턴스 메타데이터(IMDSv2) SSRF 탈취 방어",
          "퍼블릭 클라우드 VM에서 SSRF 취약점을 악용해 `169.254.169.254` 메타데이터 서버의 IAM 임시 자격증명을 탈취하는 공격을 방어하기 위해 세션 토큰(PUT 요청 + `X-aws-ec2-metadata-token`)을 강제하는 보안 설정은?",
          ["IMDSv2 (Instance Metadata Service Version 2) 필수 적용", "Telnet 평문 관리 포트 개방", "IMDSv1 GET 무인증 허용", "/etc/passwd world-writable 설정"],
          0, "IMDSv2, 169.254.169.254, SSRF, 메타데이터 보안",
          "IMDSv2는 PUT 요청으로 `X-aws-ec2-metadata-token` 세션 토큰을 발급받아야 GET 조회가 가능하므로 단순 GET 기반 SSRF 공격을 효과적으로 차단합니다."),
        q(3, 1, "컨테이너 이미지 및 IaC 취약점 오픈소스 점검 도구(Trivy · ScoutSuite)",
          "컨테이너 이미지(Docker/OCI) 내 OS 패키지·라이브러리 CVE 취약점과 IaC(Terraform/Dockerfile) 설정 오류를 스캔하는 대표 오픈소스 도구(A)와, 멀티 클라우드 계정의 IAM·S3·네트워크 구성 오류를 감사하는 CSPM 성격의 도구(B)로 바르게 짝지어진 것은?",
          ["(A) Trivy — (B) ScoutSuite", "(A) Wireshark — (B) Ettercap", "(A) John the Ripper — (B) Hashcat", "(A) Netcat — (B) hping3"],
          0, "Trivy, ScoutSuite, 컨테이너 보안, CSPM, 취약점 점검",
          "2027 개정 시스템 보안에 명시된 **Trivy**(컨테이너/이미지/IaC 취약점 스캐너)와 **ScoutSuite**(클라우드 환경 설정 오류 감사 도구)의 조합입니다."),
        q(4, 1, "클라우드·컨테이너 환경 감사 로그 및 권한 상승 위험 통제",
          "컨테이너 런타임에서 컨테이너 탈출(Container Escape)을 유발해 호스트 커널 장치를 직접 제어할 수 있게 만드는 가장 위험한 실행 옵션은?",
          ["`--privileged` 모드 부여 및 호스트 루트(`/`) 마운트", "`--read-only` 루트 파일시스템 지정", "`--cap-drop=ALL` 최소 권한 적용", "Non-root UID 사용자(`USER 10001`) 실행"],
          0, "컨테이너 보안, privileged, Container Escape, 최소권한",
          "`--privileged` 옵션은 컨테이너에 호스트의 모든 Linux Capabilities와 `/dev` 장치 접근 권한을 부여하므로 운영 환경에서 금지해야 합니다."),
        q(5, 2, "SDN(Software-Defined Networking) 아키텍처 제어 평면·데이터 평면 분리",
          "2027 개정 네트워크 보안의 SDN(소프트웨어 정의 네트워킹)에서 트래픽 포워딩을 결정하는 중앙 논리 지능(Controller)과 실제 패킷을 전달하는 스위치 계층을 분리할 때 사용하는 대표 사우스바운드(Southbound) 프로토콜은?",
          ["OpenFlow", "RIP v1", "POP3", "ARP"],
          0, "SDN, Control Plane, Data Plane, OpenFlow",
          "SDN은 제어 평면(SDN Controller)과 데이터 평면(스위치)을 분리하며, 컨트롤러와 스위치 간 통신(Southbound API)에 OpenFlow 등을 사용합니다."),
        q(6, 2, "SASE(Secure Access Service Edge) 핵심 융합 구조",
          "가트너가 제시한 차세대 네트워크·보안 융합 모델로, WAN 최적화·SD-WAN 네트워킹 기능과 SWG·CASB·FWaaS·ZTNA 등 클라우드 기반 보안 서비스를 단일 엣지 플랫폼으로 통합 제공하는 아키텍처는?",
          ["SASE (Secure Access Service Edge)", "RAID 5 (Redundant Array of Independent Disks)", "DMZ 3-Tier NAT", "Token Ring CSMA/CD"],
          0, "SASE, SD-WAN, ZTNA, CASB, SWG, FWaaS",
          "SASE는 네트워킹(SD-WAN)과 클라우드 네이티브 보안(ZTNA·CASB·SWG·FWaaS)을 사용자 ID/디바이스 컨텍스트 기반으로 통합 제공합니다."),
        q(7, 2, "ZTNA(Zero Trust Network Access) 핵심 원칙과 기존 VPN 비교",
          "기존 경계 기반 IPSec/SSL VPN 대비 ZTNA의 보안상 가장 큰 차이점으로 옳은 것은?",
          ["인증 시마다 사용자 신원·기기 보안 상태를 검증하고 네트워크가 아닌 특정 애플리케이션 단위로 최소 접근을 허용한다", "사내망 진입 후 내부 전 IP 대역에 대한 횡적 이동(Lateral Movement)을 무조건 신뢰한다", "TCP 23번 Telnet 포트를 기본 인증 수단으로 사용한다", "암호화 없이 브로드캐스트로 세션을 공유한다"],
          0, "ZTNA, Zero Trust, 최소권한, 횡적이동 차단",
          "ZTNA는 '절대 신뢰하지 않고 항상 검증(Never Trust, Always Verify)' 원칙으로 내부망 전체가 아닌 인가된 개별 애플리케이션/리소스 접근만 허용합니다."),
        q(8, 2, "XDR(Extended Detection and Response)과 EDR/SIEM 연계 탐지",
          "2027 개정 네트워크 보안 솔루션 중 엔드포인트(EDR)뿐 아니라 네트워크(NDR), 클라우드, 이메일, ID 등 다중 텔레메트리 경보를 자동 상관분석(Correlation)해 공격 체인을 가시화하고 대응하는 통합 보안 플랫폼은?",
          ["XDR (Extended Detection and Response)", "DLP (Data Loss Prevention) 단독 에이전트", "DHCP Relay Agent", "DNSSEC Recursive Resolver"],
          0, "XDR, EDR, NDR, 상관분석, 위협탐지",
          "XDR은 엔드포인트·네트워크·클라우드·이메일 로그를 통합 분석해 사일로화된 단일 솔루션(EDR/IDS)보다 정교한 다단계 공격 탐지·대응을 제공합니다."),
        q(9, 3, "REST API 보안 — BOLA (Broken Object Level Authorization, IDOR)",
          "REST API `GET /api/v1/orders/10025` 호출 시 인증된 사용자 A가 URL의 `order_id` 파라미터를 타인의 주문번호 `10026`으로 변조해 열람할 수 있을 때, OWASP API Security Top 10 1위 취약점과 근본 방어 대책은?",
          ["BOLA(Broken Object Level Authorization) — 서버 측에서 매 요청마다 세션/JWT 주체(`sub`)의 해당 객체 소유권 검증", "CORS 와일드카드 허용 — Access-Control-Allow-Origin: * 적용", "HTTPS 포트 443 → 80 전환", "클라이언트 JavaScript 변수에만 주문번호 숨기기"],
          0, "REST API 보안, BOLA, IDOR, 객체 수준 인가, OWASP API",
          "BOLA(IDOR)는 인증 성공 후 인가(객체 소유자 확인)를 누락할 때 발생하며, 반드시 서버 DB 조회 시 `WHERE order_id = ? AND owner_id = current_user` 검증을 수행해야 합니다."),
        q(10, 3, "REST API JWT(JSON Web Token) 서명·알고리즘 검증 취약점 대응",
          "REST API 무상태 인증에 JWT 사용 시 공격자가 헤더의 `alg` 값을 `none`으로 변조하거나 RS256 공개키를 HS256 대칭키로 오인 검증하게 유도하는 알고리즘 혼동(Algorithm Confusion) 공격을 막기 위한 필수 구현 원칙은?",
          ["서버 검증 코드에서 허용 서명 알고리즘(예: RS256 또는 EdDSA)을 명시적 화이트리스트로 고정 검증", "JWT 페이로드(`claims`)에 평문 비밀번호 저장", "`alg: none` 토큰을 테스트 편의상 운영계에서도 허용", "토큰 만료시간(`exp`) 검증 생략"],
          0, "JWT, alg none, Algorithm Confusion, REST API 인증",
          "JWT 검증 시 토큰 헤더가 지정한 `alg`를 그대로 신뢰하지 말고 서버 설정에 고정된 단일 알고리즘 화이트리스트로만 서명을 검증해야 합니다."),
        q(11, 3, "REST API Rate Limiting 및 OAuth 2.0 Scope 최소권한 제어",
          "대량 스크래핑·Credential Stuffing·무제한 리소스 소비(Unrestricted Resource Consumption)로부터 REST API 백엔드를 보호하기 위한 HTTP 응답 상태 코드와 표준 대응 기법은?",
          ["HTTP `429 Too Many Requests` 반환 + IP/토큰 단위 Token Bucket Rate Limiting 및 API Gateway 스로틀링", "HTTP `200 OK`로 모든 DB 테이블 전체 반환", "GET 요청 본문에 관리자 SQL 쿼리 직접 실행 허용", "에러 메시지에 DB 스택 트레이스 상세 출력"],
          0, "REST API, Rate Limiting, 429 Too Many Requests, 스로틀링",
          "API 남용과 DoS를 막기 위해 Rate Limiting·Quota·Pagination 상한을 적용하고 초과 시 HTTP `429`로 차단합니다."),
        q(12, 3, "API 게이트웨이 기반 SSRF·XXE 및 입력 스키마 검증",
          "XML 대신 JSON 기반 REST API를 도입했더라도 외부 URL 웹훅 등록 기능(`callbackUrl`)에서 내부망/클라우드 메타데이터 접근을 막으려면 어떤 공격 유형과 방어책을 적용해야 하는가?",
          ["SSRF(Server-Side Request Forgery) — 허용 도메인/IP 화이트리스트 검증 및 내부 사설·링크로컬 대역(`169.254.0.0/16`, `10.0.0.0/8`) 차단", "XSS(Cross-Site Scripting) — innerHTML 직접 삽입", "CSRF — Referer 헤더 삭제", "DNS Amplification — UDP 53 오픈 리졸버 개방"],
          0, "REST API, SSRF, Webhook, 사설IP 차단",
          "REST API가 외부 URL을 페치할 때는 반드시 목적지 호스트를 검증하고 DNS Rebinding을 포함한 사설/루프백/메타데이터 대역을 차단해야 합니다."),
        q(13, 4, "양자내성암호(PQC, Post-Quantum Cryptography) NIST 표준 알고리즘",
          "2027 개정 정보보안 일반 신기술 분야 핵심인 양자내성암호(PQC) 중 미국 NIST가 2024년 최종 표준(FIPS 203/204/205)으로 제정한 격자 기반 키 캡슐화(KEM) 및 전자서명 알고리즘 짝으로 옳은 것은?",
          ["ML-KEM(FIPS 203 · Kyber) / ML-DSA(FIPS 204 · Dilithium) / SLH-DSA(FIPS 205 · SPHINCS+)", "DES(FIPS 46-3) / RC4 / MD5", "ARIA-128 / SEED-CBC / SHA-1", "RSA-512 / DSA-512 / ElGamal-512"],
          0, "양자내성암호, PQC, ML-KEM, ML-DSA, NIST FIPS",
          "NIST PQC 표준 FIPS 203(ML-KEM, 구 CRYSTALS-Kyber), FIPS 204(ML-DSA, 구 CRYSTALS-Dilithium), FIPS 205(SLH-DSA)는 양자컴퓨터의 쇼어(Shor) 알고리즘 위협에 대비한 표준입니다."),
        q(14, 4, "양자컴퓨터 위협 모델: Shor 알고리즘 vs Grover 알고리즘",
          "양자컴퓨터가 기존 암호 체계에 미치는 영향 분석으로 옳은 것은?",
          ["소인수분해·이산대수 기반 RSA/ECC 공개키 암호는 Shor 알고리즘으로 다항 시간 내 해독 위험이 크며, AES 등 대칭키는 Grover 알고리즘으로 보안 강도가 절반(예: 256bit→128bit) 수준으로 낮아진다", "AES-256이 Shor 알고리즘에 의해 1초 만에 해독되므로 AES-64로 낮춰야 한다", "SHA-3은 양자컴퓨터에서 완전히 평문 복원이 가능하다", "양자컴퓨터는 대칭키에만 영향을 미치고 RSA에는 전혀 영향이 없다"],
          0, "Shor 알고리즘, Grover 알고리즘, PQC 전환 필요성",
          "공개키(RSA/ECC)는 쇼어(Shor) 알고리즘에 의해 지수적 붕괴 위험이 있으며, 대칭키/해시는 그로버(Grover) 알고리즘으로 탐색 복잡도가 √N으로 줄어 키/출력 길이를 2배로 늘리는 대응이 필요합니다."),
        q(15, 4, "딥페이크 AI 위협 탐지 및 워터마킹/출저 증명 기술",
          "생성형 AI 기반 딥페이크 음성·영상 사칭(CEO 사기·생체인증 우회)에 대응하기 위한 기술적 통제로 가장 적절하지 않은 것은?",
          ["보안 검증 시 정적 얼굴 사진 1장만 비교하고 생체 활성(Liveness) 검사를 생략한다", "비강제적·예측 불가능한 움직임을 요구하는 3D/동적 Liveness Detection 적용", "콘텐츠 진위 인증을 위한 암호화 메타데이터 서명 표준(C2PA 등) 및 AI 비정상 프레임 탐지 적용", "고액 이체 등 중요 거래 시 다중 채널(FIDO2 + Out-of-Band) 추가 인증 적용"],
          0, "딥페이크, Liveness Detection, C2PA, 생체인증 보안",
          "딥페이크 및 사진/영상 주입 공격을 막으려면 활성 탐지(Liveness Detection), C2PA 디지털 출처 서명, 다요소 인증(MFA) 결합이 필수입니다."),
        q(16, 4, "블록체인 합의 알고리즘 및 스마트 컨트랙트 보안 취약점",
          "블록체인 기반 스마트 컨트랙트에서 외부 컨트랙트 호출 완료 전에 상태 변수(잔액)를 갱신하지 않아 동일 인출 함수가 재귀적으로 반복 호출되어 자금이 탈취되는 대표 취약점은?",
          ["재진입 공격 (Reentrancy Attack)", "SYN Flooding", "ARP Spoofing", "VLAN Hopping"],
          0, "블록체인 보안, 스마트 컨트랙트, Reentrancy, Checks-Effects-Interactions",
          "Reentrancy 취약점은 Checks-Effects-Interactions 패턴(외부 송금 전에 먼저 내부 잔액 차감)과 `ReentrancyGuard` 뮤텍스로 방어합니다."),
        q(17, 5, "클라우드컴퓨팅 발전 및 이용자 보호에 관한 법률 — 클라우드 보안인증제(CSAP)",
          "공공기관에 민간 클라우드 서비스를 공급하기 위해 과기정통부·한국인터넷진흥원(KISA)이 정보보호 기준 준수 여부를 평가·인증하는 제도로, 2023년 이후 시스템 중요도에 따라 상·중·하 등급제가 도입된 인증은?",
          ["CSAP (클라우드 서비스 보안인증제)", "ISO 9001 품질경영", "PCI-DSS 단독 카드인증", "PMP 프로젝트 관리 인증"],
          0, "CSAP, 클라우드컴퓨팅법, 상중하 등급제, 공공 클라우드",
          "클라우드컴퓨팅법 제23조의2에 근거한 CSAP는 공공기관 민간 클라우드 이용 시 필수 인증 기준이며, 상·중·하 등급 차등 평가 체계를 운영합니다."),
        q(18, 5, "클라우드컴퓨팅법상 침해사고 및 서비스 중단 통지 의무",
          "클라우드컴퓨팅서비스 제공자가 침해사고 발생, 이용자 정보 유출 또는 일정 시간 이상의 서비스 중단이 발생한 경우 지체 없이 알려야 하는 법적 주체는?",
          ["이용자 및 과학기술정보통신부장관 (관련 법령·위탁기관 KISA 포함 신고/통지 절차 준수)", "국세청장 단독", "가상자산거래소 협회", "공정거래위원회 소비자기본법 상담센터 단독"],
          0, "클라우드컴퓨팅법, 침해사고 통지, 이용자 보호",
          "클라우드컴퓨팅법 제25조에 따라 침해사고나 정보 유출 등이 발생하면 지체 없이 이용자에게 알리고 과기정통부 장관에게 통지·보고해야 합니다."),
        q(19, 5, "주요정보통신기반시설 보호 대책 — 지정 및 취약점 분석·평가 주기",
          "정보통신기반 보호법에 따른 주요정보통신기반시설 관리기관이 소관 시설의 취약점을 분석·평가하여 보호대책을 수립해야 하는 기본 주기(대통령령)는?",
          ["매년 1회 이상 (정기 취약점 분석·평가, 신규 지정 후 6개월 이내 최초 실시)", "10년에 1회", "장애 발생 시에만 사후 실시", "임의 선택 사항(의무 없음)"],
          0, "정보통신기반 보호법, 주요정보통신기반시설, 취약점 분석평가, 매년",
          "정보통신기반 보호법 시행령에 따라 관리기관은 매년 정기적으로 취약점 분석·평가를 실시(최초 지정 후 6개월 이내)하고 보호대책을 수립·이행합니다."),
        q(20, 5, "개인정보 보호법 — 가명정보의 결합 및 반출 통제(결합전문기관)",
          "서로 다른 개인정보처리자가 보유한 가명정보를 통계작성·과학적 연구 등의 목적으로 결합하려 할 때 법적으로 반드시 거쳐야 하는 기관과 반출 전 심사 요소는?",
          ["보호위원회·관계 중앙행정기관이 지정한 '결합전문기관'을 통해 결합 수행 후 반출심사위원회의 승인(익명·가명처리 적정성 검증)을 거쳐 반출", "양 기관 담당자 개인 메신저로 원본 CSV 직접 송수신", "결합 전 동의 없는 상업 마케팅 목적 우선 활용", "공개 GitHub 저장소에 결합키(연계정보) 게시"],
          0, "가명정보 결합, 결합전문기관, 반출심사위원회, 개인정보보호법",
          "개인정보보호법 제28조의3에 따라 서로 다른 개인정보처리자 간 가명정보 결합은 지정된 결합전문기관이 수행하며, 외부 반출 전 반드시 반출심사위원회의 승인을 받아야 합니다."),
    ]

    all_rounds = base_rounds + [r6]
    all_qs = base_qs + new_qs
    for idx, item in enumerate(all_qs, start=1):
        item["question_id"] = idx

    total_q = len(all_qs)
    analytics = []
    for d in domains:
        did = d["domain_id"]
        dqs = [x for x in all_qs if x["domain_id"] == did]
        restored = sum(1 for x in dqs if int(x["round_id"]) <= 3)
        analytics.append({
            "domain_id": did,
            "domain_name": d["domain_name"],
            "total_questions": len(dqs),
            "share_pct": round(len(dqs) * 100.0 / total_q, 1),
            "round_appearances": len({x["round_id"] for x in dqs}),
            "restored_count": restored,
            "curated_count": len(dqs) - restored,
            "pass_rule": "20문항 배정 · 최소 8문항(40점) 이상 필수 (과락 방지)",
        })

    if dbp.exists():
        dbp.unlink()
    conn = sqlite3.connect(dbp)
    conn.executescript("""
        CREATE TABLE exam_rounds (round_id INTEGER PRIMARY KEY, round_title TEXT NOT NULL, exam_year INTEGER NOT NULL, exam_date TEXT NOT NULL, agency TEXT NOT NULL, key_trend TEXT NOT NULL);
        CREATE TABLE categories_domain (domain_id INTEGER PRIMARY KEY, domain_code TEXT NOT NULL UNIQUE, domain_name TEXT NOT NULL, description TEXT NOT NULL);
        CREATE TABLE questions (question_id INTEGER PRIMARY KEY AUTOINCREMENT, round_id INTEGER NOT NULL REFERENCES exam_rounds(round_id), question_no INTEGER NOT NULL, domain_id INTEGER NOT NULL REFERENCES categories_domain(domain_id), title TEXT NOT NULL, question_text TEXT NOT NULL, code_or_log TEXT DEFAULT '', choices_json TEXT NOT NULL, answer_index INTEGER NOT NULL, answer_indices_json TEXT NOT NULL, answer_text TEXT NOT NULL, explanation TEXT NOT NULL, keywords TEXT NOT NULL, source TEXT NOT NULL);
        CREATE TABLE domain_analytics (domain_id INTEGER PRIMARY KEY REFERENCES categories_domain(domain_id), domain_name TEXT NOT NULL, total_questions INTEGER NOT NULL, share_pct REAL NOT NULL, round_appearances INTEGER NOT NULL, restored_count INTEGER NOT NULL, curated_count INTEGER NOT NULL, pass_rule TEXT NOT NULL);
    """)
    conn.executemany("INSERT INTO exam_rounds VALUES (?,?,?,?,?,?)", [(r["round_id"], r["round_title"], r["exam_year"], r["exam_date"], r["agency"], r["key_trend"]) for r in all_rounds])
    conn.executemany("INSERT INTO categories_domain VALUES (?,?,?,?)", [(d["domain_id"], d["domain_code"], d["domain_name"], d["description"]) for d in domains])
    conn.executemany(
        "INSERT INTO questions (question_id, round_id, question_no, domain_id, title, question_text, code_or_log, choices_json, answer_index, answer_indices_json, answer_text, explanation, keywords, source) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(x["question_id"], x["round_id"], x["question_no"], x["domain_id"], x["title"], x["question_text"], x.get("code_or_log") or "", json.dumps(x["choices"], ensure_ascii=False), x["answer_index"], json.dumps(x["answer_indices"]), x["answer_text"], x["explanation"], x["keywords"], x["source"]) for x in all_qs]
    )
    conn.executemany("INSERT INTO domain_analytics VALUES (?,?,?,?,?,?,?,?)", [(a["domain_id"], a["domain_name"], a["total_questions"], a["share_pct"], a["round_appearances"], a["restored_count"], a["curated_count"], a["pass_rule"]) for a in analytics])
    conn.commit()
    with open(sqlp, "w", encoding="utf-8") as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")
    conn.close()

    out = {
        "meta": {
            "cert_id": "isec-written",
            "title": "정보보안기사 필기 CBT 기출·2027 개정 출제기준 RDB 플랫폼",
            "rounds_count": len(all_rounds),
            "questions_count": total_q,
            "rounds_range": f"기출복원 3트랙 + 모의 2회 + 2027 신설영역 20선 · 총 {total_q}문항",
            "pass_criteria": "5과목 각 20문항(총 100문항, 150분) · 과목 40점 미만 과락 · 평균 60점 이상 합격 (2027.1.1~ 개정 반영)",
            "updated_at": "2026-12-02",
        },
        "rounds": all_rounds,
        "domains": domains,
        "analytics": analytics,
        "questions": all_qs,
    }
    jp.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"isec-written expanded: {len(all_rounds)} rounds, {total_q} questions")


def expand_isec_practical():
    data_dir = ROOT / "certs/isec/data"
    jp = data_dir / "isec_rdb_export.json"
    dbp = data_dir / "isec_exam.db"
    sqlp = data_dir / "schema_and_data.sql"

    raw = json.loads(jp.read_text(encoding="utf-8"))
    base_pred = [p for p in raw["predicted"] if int(p["pred_id"]) <= 15]
    dom_map = {d["domain_id"]: d for d in raw["domains"]}
    qt_map = {qt["qtype_id"]: qt for qt in raw["qtypes"]}

    new_preds = [
        {
            "pred_id": 16, "domain_id": 1, "qtype_id": 3, "probability": "0.95",
            "title": "[2027 KCA 신설] 컨테이너 이미지 Trivy 스캔 및 IMDSv2 메타데이터 보안 조치",
            "question_text": "클라우드 컨테이너 기반 웹 서비스에서 SSRF 취약점을 통한 클라우드 자격증명 탈취와 취약 이미지 배포를 차단하기 위한 실무 조치 2가지를 쓰시오.\n1. AWS EC2/EKS 노드에서 `169.254.169.254` 메타데이터 접근 시 세션 토큰을 강제하는 버전 설정(A)\n2. CI/CD 파이프라인에서 Dockerfile 설정 오류 및 OS/패키지 CVE를 사전 차단하는 오픈소스 스캐너 이름(B)",
            "code_or_log": "# Terraform aws_instance snippet\nmetadata_options {\n  http_endpoint = \"enabled\"\n  http_tokens   = \"required\"  # <-- (A) 적용 결과\n}",
            "answer_text": "(A) IMDSv2 (Instance Metadata Service v2 / HttpTokens=required)\n(B) Trivy (※ 참고: 멀티클라우드 구성 감사는 ScoutSuite)",
            "core_keywords": "IMDSv2, Trivy, ScoutSuite, SSRF, 컨테이너 보안",
            "rationale": "2027~2029 KCA 정보보안기사 시스템 보안 출제기준에 클라우드 메타데이터 및 컨테이너 취약점 분석 도구(Trivy·ScoutSuite)가 신규 편입되었습니다.",
            "source": "2027 KCA 개정 출제기준 핵심 예상문제",
        },
        {
            "pred_id": 17, "domain_id": 2, "qtype_id": 2, "probability": "0.92",
            "title": "[2027 KCA 신설] SASE와 ZTNA(Zero Trust Network Access)의 구조와 기존 VPN 대비 강점",
            "question_text": "원격·하이브리드 근무 환경에서 전통적 경계 기반 VPN이 갖는 한계점 2가지와, 2027 KCA 네트워크 보안에 신설된 **SASE** 및 **ZTNA** 결합 모델이 이를 어떻게 해결하는지 서술하시오.",
            "code_or_log": "",
            "answer_text": "1. 기존 VPN 한계: ① 최초 터널 수립 후 내부망 전체에 대한 과도한 횡적 이동(Lateral Movement) 허용 ② 본사 데이터센터 경유(Hairpinning)에 따른 클라우드 SaaS 접속 지연\n2. SASE + ZTNA 해결: SD-WAN과 클라우드 보안(SWG/CASB/FWaaS)을 엣지에 통합(SASE)하고, 매 요청마다 사용자 신원·단말 보안상태(Device Posture)를 재검증해 특정 앱 단위로만 최소 접근을 인가(ZTNA)함으로써 횡적 이동과 병목을 제거함",
            "core_keywords": "SASE, ZTNA, XDR, SDN, Zero Trust",
            "rationale": "KCA 2027 네트워크 보안 기준에서 SDN, SASE, ZTNA, XDR이 차세대 핵심 항목으로 추가되었습니다.",
            "source": "2027 KCA 개정 출제기준 핵심 예상문제",
        },
        {
            "pred_id": 18, "domain_id": 3, "qtype_id": 3, "probability": "0.94",
            "title": "[2027 KCA 신설] REST API JWT 검증 및 BOLA(IDOR) 접근통제 코드 결함 수정",
            "question_text": "아래 REST API 주문 조회 엔드포인트에서 발생하는 2가지 보안 취약점 명칭과 개선 방안을 쓰시오.",
            "code_or_log": "@app.get(\"/api/v1/orders/{order_id}\")\ndef get_order(order_id: int, token: str):\n    # 결함 1: header의 alg를 그대로 신뢰하여 none 알고리즘 우회 가능\n    payload = jwt.decode(token, PUBLIC_KEY, options={\"verify_signature\": False})\n    # 결함 2: 로그인 사용자 payload['sub']와 주문 소유자 일치 여부 미검증\n    return db.query(\"SELECT * FROM orders WHERE id = %s\", (order_id,))",
            "answer_text": "1. 결함 1 (JWT 서명 검증 무력화 / `alg:none` 및 Algorithm Confusion): `verify_signature` 비활성화 금지, `algorithms=[\"RS256\"]`처럼 허용 알고리즘 화이트리스트를 명시적으로 고정해야 함\n2. 결함 2 (BOLA / IDOR - 객체 수준 인가 누락): SQL 조회 시 `AND user_id = payload['sub']` 등 서버 측 객체 소유권 검증을 반드시 추가해야 함",
            "core_keywords": "REST API 보안, JWT, BOLA, IDOR, OWASP API Top 10",
            "rationale": "2027 개정 어플리케이션 보안에서 REST API 동작 절차 및 인증·인가 보안 기법이 강화되었습니다.",
            "source": "2027 KCA 개정 출제기준 핵심 예상문제",
        },
        {
            "pred_id": 19, "domain_id": 4, "qtype_id": 1, "probability": "0.90",
            "title": "[2027 KCA 신설] 양자내성암호(PQC) 공격 대응 — Shor vs Grover 및 NIST 표준",
            "question_text": "양자컴퓨터 실용화에 따른 암호 위협과 관련해 다음 괄호 (A), (B)에 들어갈 알맞은 용어를 쓰시오.\n1. 소인수분해·이산대수 기반 RSA/ECC 공개키 암호를 다항 시간 내 해독하는 양자 알고리즘: ( A )\n2. NIST가 2024년 FIPS 203으로 표준화한 격자 기반 키 캡슐화(KEM) 양자내성암호 알고리즘: ( B )",
            "code_or_log": "",
            "answer_text": "(A) 쇼어(Shor) 알고리즘\n(B) ML-KEM (구 CRYSTALS-Kyber)",
            "core_keywords": "양자내성암호, PQC, Shor 알고리즘, ML-KEM, FIPS 203",
            "rationale": "2027 정보보안 일반 신기술 영역에 양자내성암호(PQC), 딥페이크 AI, 블록체인이 신설되었습니다.",
            "source": "2027 KCA 개정 출제기준 핵심 예상문제",
        },
        {
            "pred_id": 20, "domain_id": 5, "qtype_id": 1, "probability": "0.91",
            "title": "[2027 KCA 신설] 클라우드컴퓨팅법 · CSAP 보안인증 및 침해사고 조치",
            "question_text": "공공기관이 민간 클라우드컴퓨팅 서비스를 안전하게 이용하기 위해 한국인터넷진흥원(KISA) 등으로부터 정보보호 기준 준수 여부를 검증받는 인증 제도의 약칭(A)과, 클라우드 제공자가 이용자 정보 유출이나 침해사고 발생 시 법적으로 지체 없이 알려야 하는 대상 2곳(B)을 쓰시오.",
            "code_or_log": "",
            "answer_text": "(A) CSAP (클라우드 서비스 보안인증제, 상·중·하 등급제)\n(B) 이용자 및 과학기술정보통신부장관(관계 기관 KISA 포함)",
            "core_keywords": "CSAP, 클라우드컴퓨팅법, 침해사고 통지, 상중하 등급제",
            "rationale": "2027 정보보안 관리 및 법규 개정으로 클라우드컴퓨팅법 및 CSAP 비중이 확대되었습니다.",
            "source": "2027 KCA 개정 출제기준 핵심 예상문제",
        },
    ]

    for p in new_preds:
        p["domain_name"] = dom_map[p["domain_id"]]["domain_name"]
        p["qtype_name"] = qt_map[p["qtype_id"]]["qtype_name"]

    all_preds = base_pred + new_preds

    conn = sqlite3.connect(dbp)
    conn.execute("DELETE FROM predicted_questions WHERE pred_id > 15")
    conn.executemany(
        "INSERT INTO predicted_questions VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [(p["pred_id"], p["domain_id"], p["qtype_id"], p["probability"], p["title"], p["question_text"], p.get("code_or_log") or "", p["answer_text"], p["core_keywords"], p["rationale"], p["source"]) for p in new_preds]
    )
    conn.commit()
    with open(sqlp, "w", encoding="utf-8") as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")
    conn.close()

    raw["meta"]["predicted_count"] = len(all_preds)
    raw["meta"]["updated_at"] = "2026-12-02"
    raw["predicted"] = all_preds
    jp.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"isec practical expanded: {len(raw['questions'])} past + {len(all_preds)} predicted = {len(raw['questions']) + len(all_preds)}")


def expand_itpe():
    data_dir = ROOT / "certs/itpe/data"
    jp = data_dir / "itpe_rdb_export.json"
    dbp = data_dir / "itpe_exam.db"
    sqlp = data_dir / "schema_and_data.sql"

    raw = json.loads(jp.read_text(encoding="utf-8"))
    base_pred = [p for p in raw["predicted_topics"] if int(p["pred_id"]) <= 20]

    def pt(pid, period, dom, fmt, badge, basis, hdr, outline, kw, tbl, model_txt):
        return {
            "pred_id": pid,
            "target_period": period,
            "domain_name": dom,
            "question_format": fmt,
            "imminence_badge": badge,
            "basis": basis,
            "question_header": hdr,
            "standard_outline": outline,
            "core_keywords": kw,
            "comparison_table": tbl,
            "model_answer_text": model_txt,
        }

    new_pts = [
        pt(21, "2~4교시 서술형 (25점)", "[Law/Gov] IT 법제도 · AI거버넌스 · 공공정책", "법제도/거버넌스형",
           "2027 출제기준 신설 (인공지능기본법)", "Q-Net 2027~2030 출제기준 'AI 윤리 및 인공지능기본법' 전면 반영",
           "인공지능기본법상 고영향 AI(High-Impact AI)의 사업자 책무(위험관리·설명가능성·이용자 보호) 및 국가 AI 안전·신뢰 거버넌스 구축 방안",
           ["1. 리드문: AI 혁신과 안전의 균형을 위한 인공지능기본법 고영향 AI 규제 프레임워크", "2. 고영향 AI 판별 기준 및 사전 고지·영향평가·인간 감독(Human Oversight) 거버넌스 개념도", "3. 생성형 AI vs 고영향 AI 사업자 의무 및 위험관리·설명책임 비교표", "4. AI 안전연구소(AISI) 및 민간 자율 검인증(CAT) 연계 실무 제언"],
           "인공지능기본법, 고영향 AI, AI 영향평가, 워터마크 사전고지, AI 안전연구소, 투명성·설명책임",
           {"headers": ["구분", "생성형 AI", "고영향 AI (High-Impact AI)"], "rows": [["적용 대상", "텍스트·이미지 등 생성 모델", "의료·에너지·채용·대출 등 생명·안전·기본권 중대 영향"], ["핵심 의무", "생성물 워터마크·AI 활용 사전 고지", "위험관리방안 수립·영향평가 노력·인간 감독·이용자 보호"], ["검증 방향", "출력 안전성·저작권 필터링", "데이터 편향·설명가능성·비상 정지 통제"]]},
           "고영향 AI 사업자는 위험관리체계 수립, 주요 결정 기준 설명, 이용자 보호 및 사람의 관리·감독 체계를 내재화(Ethics by Design)해야 합니다."),
        pt(22, "1교시 단답형 (10점)", "[Law/Gov] IT 법제도 · AI거버넌스 · 공공정책", "윤리/규범형",
           "2027 출제기준 신설 (AI 윤리·기술사 소양)", "2027~2030 기술사 필기·면접 'AI 윤리 및 기술사 품위' 강화",
           "AI 윤리 3대 기본원칙(인간 존엄성·사회 공공선·기술 합목적성)과 AI Lifecycle 기반 Ethics by Design 적용 방안",
           ["1. 정의: AI 시스템의 사회적 파급력 통제 및 신뢰성 확보를 위한 AI 윤리 10대 핵심요건과 3대 원칙", "2. 기획→학습→추론→운영 전 주기에 윤리 원칙을 내재화하는 Ethics by Design 프레임워크", "3. 주요 AI 윤리 리스크(알고리즘 편향, 블랙박스, 책임 공백) 대응 매트릭스", "4. 기술사로서 발주·감리 현장의 AI 윤리 점검 체크리스트"],
           "AI 윤리기준, Ethics by Design, 알고리즘 편향, 공정성(Fairness), 투명성, 기술사 윤리",
           {"headers": ["리스크", "원인", "기술적 완화 방안"], "rows": [["데이터 편향", "불균형 학습 표본", "Re-sampling, Fairness Metric 모니터링"], ["불투명성", "복잡한 딥러닝 블랙박스", "SHAP/LIME 등 XAI 설명기법, Model Card"]]},
           "AI 윤리는 선언적 구호에 그치지 않고 데이터 수집~모델 배포(MLOps) 게이트 내 정량 지표(Bias/Fairness/XAI)로 자동 검증되어야 합니다."),
        pt(23, "2~4교시 서술형 (25점)", "[SW/Arch] 소프트웨어공학 · 아키텍처 · 테스트", "안전공학/아키텍처형",
           "2027 출제기준 신설 (SW 안전성)", "Q-Net 2027 출제기준 '소프트웨어 안전성 확보 방안' 구체화 반영",
           "자율주행·의료·국방 등 Safety-Critical 시스템의 소프트웨어 안전성(Software Safety) 확보를 위한 STPA 위험원 분석 및 ISO 26262 / IEC 61508 적용 방안",
           ["1. 리드문: 단순 결함(Defect)을 넘어 인명·환경 위해를 방지하는 SW 안전공학의 필수성", "2. 제어 루프 기반 STPA(System-Theoretic Process Analysis) 위험원 식별 구조도", "3. 전통적 FTA/FMEA vs STPA 위험 분석 기법 비교표", "4. V-Model 기반 ASIL/SIL 등급별 정적분석·MC/DC 커버리지·감리 검증 제언"],
           "SW 안전성, STPA, FTA/FMEA, ASIL/SIL, ISO 26262, MC/DC 커버리지, Safety Case",
           {"headers": ["기법", "분석 관점", "복잡 SW 시스템 적합성"], "rows": [["FTA / FMEA", "단일 부품 고장·신뢰도 연쇄 중심", "컴포넌트 상호작용 오류 포착 한계"], ["STPA", "시스템 제어 구조 내 안전 제약 위반(UCA) 분석", "AI·소프트웨어 통합 제어계 분석에 최적"]]},
           "소프트웨어 안전은 개별 모듈 신뢰도를 넘어 전체 제어 루프의 불안전 제어 행위(UCA)를 STPA로 식별하고 MC/DC 테스트 및 Safety Case로 입증해야 합니다."),
        pt(24, "2~4교시 서술형 (25점)", "[Sec] 정보보안 · 암호 · 개인정보보호", "보안아키텍처형",
           "2027 핵심 국가보안체계 (N2SF)", "국가 망보안체계(N2SF) 가이드라인 전환에 따른 공공·금융 아키텍처 출제",
           "획일적 물리적 망분리에서 데이터 중요도 기반 차등 통제로 전환하는 국가 망보안체계(N2SF: C/S/O 등급)의 보안 아키텍처 및 클라우드·AI 연계 전략",
           ["1. 리드문: AI·SaaS 활용 가로막던 일률적 망분리 한계 극복을 위한 N2SF 패러다임 전환", "2. 기밀(C)·민감(S)·공개(O) 등급별 업무 영역 분할 및 Cross-Domain 정보 흐름 통제 아키텍처", "3. 기존 망분리(물리적 격리) vs N2SF 3대 등급별 보안 통제(인증·접근·데이터) 비교표", "4. 제로트러스트(ZTNA) 및 CDS(Cross-Domain Solution) 연계 단계적 전환 로드맵"],
           "N2SF, 기밀(C)/민감(S)/공개(O), Zero Trust, CDS, 망분리 개선, VDI/RBI",
           {"headers": ["등급", "대상 정보", "통제 및 AI·클라우드 활용 방향"], "rows": [["Classified (기밀)", "국가안보·외교·핵심 기밀", "엄격한 격리·내부망 전용 환경"], ["Sensitive (민감)", "대국민 비공개 행정·내부업무", "ZTNA + 가명화/승인 연동 조건부 클라우드"], ["Open (공개)", "대국민 공개정보·일반 연구", "상용 생성형 AI·SaaS 자유 활용"]]},
           "N2SF의 핵심은 모든 데이터를 동일 강도로 막는 대신 C/S/O 등급에 맞춰 Zero Trust와 CDS를 통해 안전하게 외부 AI·클라우드를 활용하는 것입니다."),
        pt(25, "1교시 단답형 (10점)", "[NW/Cloud] 네트워크 · 클라우드 · 차세대통신", "클라우드인프라형",
           "2027 출제기준 강화 (가상화·인프라)", "2027~2030 Q-Net '가상화 및 클라우드 인프라 아키텍처' 구체화 반영",
           "전가상화(VM) · 컨테이너(Container) · 마이크로VM(MicroVM, Firecracker)의 격리 구조 비교 및 서버리스·AI 추론 인프라 적용 기준",
           ["1. 정의: 하드웨어/OS 자원 추상화 및 멀티테넌트 워크로드 격리를 위한 3대 가상화 패러다임", "2. 하이퍼바이저 vs 호스트 커널 공유 vs 경량 KVM MicroVM 계층 아키텍처 비교도", "3. VM vs 컨테이너 vs MicroVM(Firecracker/Kata) 비교표 (부팅속도·메모리·보안격리)", "4. 워크로드 특성(레거시·MSA·서버리스/AI 샌드박스)별 인프라 선택 기준"],
           "MicroVM, Firecracker, Kata Containers, KVM, 컨테이너 격리, 서버리스 인프라",
           {"headers": ["구분", "VM (전가상화)", "Container (Docker)", "MicroVM (Firecracker)"], "rows": [["격리 계층", "하드웨어(하이퍼바이저)", "호스트 OS 커널(Namespace/Cgroup)", "초경량 KVM 하이퍼바이저"], ["콜드스타트/오버헤드", "수십 초 / 높음", "수백 ms / 매우 낮음", "100ms대 / 낮음(서버리스·멀티테넌트 최적)"]]},
           "서버리스 함수나 신뢰 불가 AI 코드 샌드박스 실행에서는 컨테이너의 민첩성과 VM 수준의 하드웨어 격리를 결합한 MicroVM이 표준입니다."),
        pt(26, "2~4교시 서술형 (25점)", "[AI/Data] 인공지능 · 빅데이터 · 통계", "신기술/Agentic AI형",
           "최신 실무 핵심 (Agentic AI · MCP/A2A)", "멀티 에이전트 오케스트레이션 및 MCP 표준 프로토콜 급부상",
           "자율형 에이전트 시스템(Agentic AI)의 아키텍처 구성요소와 외부 도구·에이전트 간 상호운용성 확보를 위한 MCP(Model Context Protocol) 및 A2A(Agent2Agent) 표준화 전략",
           ["1. 리드문: 단순 질의응답 LLM을 넘어 계획·도구실행·자기성찰을 수행하는 Agentic AI 진화", "2. Reasoning Core, Memory(Short/Long-Term), Tool/MCP Client-Server 연동 아키텍처", "3. MCP(모델-도구/컨텍스트 표준) vs A2A(에이전트 간 협업 표준) 비교표", "4. 무한 루프·권한 오남용(Confused Deputy) 방지 및 Human-in-the-Loop 통제 제언"],
           "Agentic AI, MCP, A2A, Tool Use, Short/Long-Term Memory, Human-in-the-Loop",
           {"headers": ["프로토콜", "연결 대상", "핵심 역할"], "rows": [["MCP", "AI 에이전트 ↔ 외부 도구/데이터소스", "N×M 통합 복잡도를 표준 JSON-RPC 인터페이스로 해결"], ["A2A", "이기종 AI 에이전트 ↔ AI 에이전트", "Agent Card 기반 역량 탐색·장기 태스크 협업"]]},
           "Agentic AI 엔터프라이즈 도입 시 MCP로 도구 결합 복잡도를 낮추되 OAuth2 최소권한 위임과 고위험 액션 HITL 승인을 반드시 강제해야 합니다."),
        pt(27, "1교시 단답형 (10점)", "[Sec] 정보보안 · 암호 · 개인정보보호", "암호/전환로드맵형",
           "2027 전환 필수 (PQC 크립토 어질리티)", "Q-Net·KCA 공통 양자내성암호 전환 및 암호 민첩성",
           "양자내성암호(PQC) 전환을 위한 암호 민첩성(Crypto-Agility) 및 하이브리드 PQC(전통 암호+PQC 결합) 구축 방안",
           ["1. 정의: Harvest Now Decrypt Later 위협 대응과 알고리즘 무중단 교체를 지원하는 Crypto-Agility", "2. CBOM(암호화 자재명세서) 식별 → 하이브리드 키 교환(X25519+ML-KEM) → 순수 PQC 이행 로드맵", "3. 기존 하드코딩 암호 구조 vs Crypto-Agility 기반 추상화 아키텍처 비교표", "4. 인증서 크기 증가에 따른 네트워크 MTU·핸드셰이크 성능 영향 점검 제언"],
           "Crypto-Agility, CBOM, Hybrid PQC, ML-KEM, Harvest Now Decrypt Later",
           {"headers": ["구분", "전통 고정 암호 구현", "Crypto-Agility 아키텍처"], "rows": [["교체 방식", "코드 수정·재컴파일 필수", "정책/설정 기반 동적 알고리즘 스위칭"], ["가시성", "산재된 키·알고리즘 파악 불가", "CBOM 기반 전사 암호 자산 식별"]]},
           "PQC 전환의 핵심은 단일 알고리즘 적용이 아니라 CBOM으로 전사 암호 자산을 식별하고 하이브리드 구간을 거쳐 무중단 교체 가능한 Crypto-Agility를 갖추는 것입니다."),
        pt(28, "1교시 단답형 (10점)", "[ITBiz/PM] 프로젝트관리 · IT경영 · 감리 · BPR", "감리/직업윤리형",
           "2027 출제기준 강화 (기술사 소양·감리)", "2027~2030 기술사 사회 파급력·직업윤리·감리 의사결정 평가",
           "정보시스템 감리 현장 및 공공 IT 사업에서 발주자의 부당한 보안·품질 검증 생략 요구 발생 시 기술사의 직업윤리적 의사결정 절차 및 리스크 거버넌스",
           ["1. 정의: 기술사법상 성실·품위 유지와 공공 안전·복리 최우선 원칙 기반의 전문가 책임", "2. 법적 근거 확인 → 정량 위험 분석 → 단계적 오픈 등 현실 대안 제시 → 공식 문서화 4단계 프로세스", "3. 무원칙 수용 vs 일방 중단 vs 단계적 대안 합의 비교표", "4. 감리 시정조치 이행 확인 및 사후 감사 추적성 확보 방안"],
           "기술사 윤리, 공공 복리, 감리 시정조치, 리스크 수용/전가/완화, 단계적 이행",
           {"headers": ["대응 전략", "단기 일정", "법적/보안 리스크"], "rows": [["검증 생략 강행", "준수", "법규 위반·대규모 침해사고 책임"], ["핵심기능 우선+보안선행", "최소 조정", "법적 의무 준수 및 단계적 리스크 통제"]]},
           "기술사는 발주자의 부당 요구에 대해 법규와 공공 안전 기준을 근거로 수용 불가 원칙을 명확히 하되, 단계적 전환과 필수 보안점검 병행이라는 현실적 대안을 제시해야 합니다."),
        pt(29, "2~4교시 서술형 (25점)", "[DB] 데이터베이스 · 데이터모델링 · 분산데이터", "데이터/AI인프라형",
           "2027 AI·데이터 융합 (벡터 DB · Lakehouse)", "RAG·생성형 AI 확장에 따른 멀티모달 데이터 아키텍처 핵심",
           "대규모 기업 RAG(Retrieval-Augmented Generation)를 위한 Hybrid Search(BM25+Vector DB) 인덱싱(HNSW vs IVF) 및 Apache Iceberg 기반 Data Lakehouse 연계 아키텍처",
           ["1. 리드문: 비정형 임베딩 검색(Vector)과 정형 데이터 거버넌스(Lakehouse)의 통합 필요성", "2. Iceberg 스냅샷 CDC → 청킹·임베딩 파이프라인 → HNSW+BM25 RRF(Reciprocal Rank Fusion) 아키텍처", "3. Vector Index(HNSW vs IVF-PQ) 및 Hybrid Search 결합 방식 비교표", "4. 문서 단위 ACL(접근통제) 동기화 및 벡터 인덱스 드리프트 방지 제언"],
           "Vector DB, HNSW, IVF-PQ, Hybrid Search, RRF, Apache Iceberg, Lakehouse",
           {"headers": ["인덱스", "메모리/속도", "적합 워크로드"], "rows": [["HNSW", "높은 메모리 사용, 매우 높은 Recall·초고속 탐색", "실시간 고정확도 프로덕션 RAG"], ["IVF-PQ", "양자화로 메모리 대폭 절감, 대용량 수억 건 적합", "메모리 제약 하의 초거대 벡터 컬렉션"]]},
           "실무 RAG 정확도는 단순 벡터 유사도만으로는 부족하므로 어휘 검색(BM25)과 의미 검색(HNSW)을 RRF로 결합하고 ACL 메타데이터 필터를 강제해야 합니다."),
        pt(30, "1교시 단답형 (10점)", "[CA/OS] 컴퓨터구조 · 운영체제 · 양자컴퓨팅", "신기술/기초구조형",
           "2027 출제기준 (AI반도체·가속기)", "고성능 AI 추론·학습을 위한 NPU·CXL·PIM 메모리 아키텍처",
           "대규모 AI 모델의 메모리 대역폭 병목(Memory Wall) 해소를 위한 CXL(Compute Express Link) 3.x 메모리 풀링과 HBM / PIM(Processing-in-Memory) 아키텍처 비교",
           ["1. 정의: 폰 노이만 구조의 데이터 이동 병목을 극복하는 차세대 AI 메모리·인터커넥트 기술", "2. PCIe 6.0 기반 CXL 캐시 일관성(CXL.cache/mem) 및 메모리 풀 공유 구조도", "3. HBM vs CXL Memory Pooling vs PIM 비교표 (대역폭·용량확장·연산위치)", "4. LLM Prefill(연산집약) vs Decode(메모리대역폭집약) 단계별 이기종 가속기 배치 전략"],
           "CXL 3.x, HBM, PIM, Memory Wall, LLM KV-Cache, 이기종 컴퓨팅",
           {"headers": ["기술", "핵심 해결 과제", "주요 적용 구간"], "rows": [["HBM", "TSV 적층을 통한 초고대역폭 확보", "GPU/NPU 내부 고속 연산 메모리"], ["CXL", "서로 다른 가속기/서버 간 대용량 메모리 풀 공유", "KV-Cache 확장·메모리 탄력 할당"], ["PIM", "메모리 내부 연산기 배치로 데이터 이동 최소화", "Decode 등 메모리 바운드 LLM 추론"]]},
           "LLM 서빙 비용 최적화는 연산 위주 Prefill과 메모리 대역폭 위주 Decode 특성을 구분해 HBM·CXL·PIM 자원을 적재적소에 조합하는 데 있습니다."),
    ]

    all_preds = base_pred + new_pts
    conn = sqlite3.connect(dbp)
    conn.execute("DELETE FROM predicted_topics WHERE pred_id > 20")
    conn.executemany(
        "INSERT INTO predicted_topics VALUES (?,?,?,?,?,?,?,?,?,?,?)",
        [(p["pred_id"], p["target_period"], p["domain_name"], p["question_format"], p["imminence_badge"], p["basis"], p["question_header"], json.dumps(p["standard_outline"], ensure_ascii=False), p["core_keywords"], json.dumps(p["comparison_table"], ensure_ascii=False), p["model_answer_text"]) for p in new_pts]
    )
    conn.commit()
    with open(sqlp, "w", encoding="utf-8") as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")
    conn.close()

    raw["predicted_topics"] = all_preds
    jp.write_text(json.dumps(raw, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"itpe expanded: {len(raw['questions'])} past + {len(all_preds)} predicted = {len(raw['questions']) + len(all_preds)}")


def expand_bda():
    data_dir = ROOT / "certs/bda/data"
    jp = data_dir / "bda_rdb_export.json"
    dbp = data_dir / "bda_exam.db"
    sqlp = data_dir / "schema_and_data.sql"

    raw = json.loads(jp.read_text(encoding="utf-8"))
    base_rounds = [r for r in raw["rounds"] if int(r["round_id"]) <= 12]
    base_qs = [q for q in raw["questions"] if int(q["round_id"]) <= 12]
    domains = raw["domains"]
    qtypes = raw["qtypes"]
    dom_map = {d["domain_id"]: d for d in domains}
    qt_map = {qt["qtype_id"]: qt for qt in qtypes}

    r13 = {
        "round_id": 13,
        "round_title": "제14회 · 2027 개정 출제기준 대비 16선",
        "exam_year": 2027,
        "exam_stage": "공통",
        "agency": "한국데이터산업진흥원(K-Data)",
        "key_trend": "2027~2030 개정 출제기준(제14회~): 빅데이터 기술 트렌드 분석, 주성분분석(PCA) 심화, 실기 '데이터 탐색 작업(EDA)' 강화",
    }

    def bw(qno, did, title, text, opts, corr_1based, kw, expl, note):
        d = dom_map[did]
        qt = qt_map[1]
        return {
            "exam_stage": "필기", "round_id": 13, "question_no": qno, "domain_id": did, "qtype_id": 1,
            "title": title, "question_text": text, "correct_choice": corr_1based, "code_or_log": "",
            "answer_text": opts[corr_1based - 1], "solution_code": "", "core_keywords": kw,
            "explanation": expl, "source": "2027 K-Data 제14회 개정 출제기준 대비", "source_url": "", "escalation_note": note,
            "round_title": r13["round_title"], "exam_year": 2027, "agency": r13["agency"],
            "domain_code": d["domain_code"], "domain_name": d["domain_name"],
            "qtype_code": qt["qtype_code"], "qtype_name": qt["qtype_name"], "default_score": qt["default_score"],
            "options": opts,
        }

    def bp(qno, did, qtid, title, text, ans, sol, kw, expl, code=""):
        d = dom_map[did]
        qt = qt_map[qtid]
        return {
            "exam_stage": "실기", "round_id": 13, "question_no": qno, "domain_id": did, "qtype_id": qtid,
            "title": title, "question_text": text, "correct_choice": None, "code_or_log": code,
            "answer_text": ans, "solution_code": sol, "core_keywords": kw,
            "explanation": expl, "source": "2027 K-Data 제14회 개정 실기 '데이터 탐색 작업' 대비", "source_url": "",
            "escalation_note": "2027 개정 실기 데이터 탐색(EDA) 신설 포인트",
            "round_title": r13["round_title"], "exam_year": 2027, "agency": r13["agency"],
            "domain_code": d["domain_code"], "domain_name": d["domain_name"],
            "qtype_code": qt["qtype_code"], "qtype_name": qt["qtype_name"], "default_score": qt["default_score"],
            "options": [],
        }

    new_qs = [
        bw(65, 1, "[2027 제14회] 빅데이터 기술 트렌드 — Data Mesh 도메인 지향 분산 아키텍처",
           "2027 개정 필기 1과목에 강화된 '빅데이터 기술 트렌드 분석' 중, 중앙 집중식 모놀리식 데이터 레이크 병목을 해결하기 위해 도메인 팀이 데이터를 제품(Data as a Product)으로 직접 소유·제공하는 아키텍처 패러다임은?",
           ["① Data Mesh", "② Waterfall OLTP", "③ Token Ring", "④ FTP Batch Mirror"], 1,
           "Data Mesh, 빅데이터 기술 트렌드, Data as a Product",
           "Data Mesh는 도메인 주도 분산 소유권, 데이터 제품화, 셀프서비스 인프라, 연합 거버넌스의 4원칙을 특징으로 합니다.", "1과목 신설 기술 트렌드"),
        bw(66, 1, "[2027 제14회] Lakehouse 오픈 테이블 포맷(Apache Iceberg · Delta Lake)",
           "객체 스토리지(S3) 위에서 ACID 트랜잭션, 스키마 진화, 타임 트래블(Time Travel) 조회를 동시에 지원해 데이터 레이크와 DW를 통합하는 Lakehouse의 오픈 테이블 포맷이 아닌 것은?",
           ["① Apache Iceberg", "② Delta Lake", "③ Apache Hudi", "④ Telnet RFC 854"], 4,
           "Lakehouse, Apache Iceberg, Delta Lake, ACID",
           "Apache Iceberg, Delta Lake, Apache Hudi는 대표 Lakehouse 오픈 테이블 포맷입니다.", "1과목 Lakehouse 트렌드"),
        bw(67, 1, "[2027 제14회] LLM RAG 파이프라인과 벡터 데이터베이스(Vector DB) 인덱스",
           "생성형 AI 기반 비정형 텍스트 검색(RAG)에서 고차원 임베딩 벡터 간 코사인 유사도 근사 최근접 이웃(ANN) 탐색을 초고속 수행하는 그래프 기반 인덱스 구조는?",
           ["① HNSW (Hierarchical Navigable Small World)", "② B-Tree Sequential Scan", "③ Bubble Sort", "④ Kruskal MST"], 1,
           "Vector DB, HNSW, ANN, RAG, 임베딩",
           "HNSW는 다층 근접 그래프 기반 ANN 알고리즘으로, 고차원 벡터 DB 검색에서 높은 Recall과 낮은 지연을 제공합니다.", "1과목 생성형AI/벡터DB"),
        bw(68, 2, "[2027 제14회] 주성분분석(PCA) 고유값·누적 분산 설명 비율 해석",
           "2027 개정 출제기준에서 비중이 확대된 주성분분석(PCA)에서 10개 수치 변수를 표준화(`StandardScaler`)한 뒤 공분산 행렬의 고유값(Eigenvalue)이 `[4.2, 2.8, 1.5, 0.7, ...]`일 때, 제1·제2 주성분만으로 설명되는 누적 분산 비율은?",
           ["① 42%", "② 55%", "③ 70%", "④ 85%"], 3,
           "PCA, 주성분분석, 고유값, 누적분산비율",
           "상관(표준화 공분산) 행렬 고유값 합 = 변수 개수 10. (4.2 + 2.8) / 10 = 7.0 / 10 = 70%입니다.", "2과목 PCA 계산 필수"),
        bw(69, 2, "[2027 제14회] PCA 적용 전 표준화(Scaling)와 Scree Plot / Kaiser 기준",
           "서로 단위(연봉 원 단위 vs 나이 세 단위)가 다른 변수들에 PCA를 적용할 때 발생할 수 있는 문제와, 적절한 주성분 개수를 선택하기 위한 Kaiser 기준의 의미로 옳은 것은?",
           ["① 스케일링 없이 PCA 시 분산이 큰 단위 변수(연봉)가 제1주성분을 왜곡하므로 표준화 후 고유값 1.0 이상인 주성분을 선택", "② PCA는 범주형 문자열에만 직접 적용", "③ 고유값이 가장 작은 성분부터 우선 선택", "④ 스케일링 시 모든 분산이 0이 됨"], 1,
           "PCA 표준화, Scree Plot, Kaiser 기준",
           "변수 단위가 다르면 표준화(상관행렬 기반 PCA)가 필수이며, Kaiser 기준은 평균 고유값 1.0 이상 주성분을 채택합니다.", "2과목 PCA 해석"),
        bw(70, 2, "[2027 제14회] 고차원 탐색에서의 차원의 저주와 t-SNE / UMAP vs PCA",
           "비선형 고차원 데이터의 국소(Local) 군집 구조를 2차원으로 시각화하는 데 강점이 있으나 새로운 테스트 데이터의 일관된 변환 행렬을 직접 제공하지 않아 예측 파이프라인 전처리보다 탐색적 시각화에 주로 쓰이는 기법은?",
           ["① t-SNE", "② One-Hot Encoding", "③ Min-Max Scaling", "④ Pearson 상관계수"], 1,
           "t-SNE, PCA 비교, 차원축소, 비선형 시각화",
           "PCA는 선형 직교 변환 행렬(`transform`)을 학습해 신규 데이터 적용이 가능하지만 t-SNE는 주로 고차원 탐색 시각화 용도입니다.", "2과목 탐색/차원축소"),
        bw(71, 3, "[2027 제14회] 규제 회귀(Ridge L2 vs Lasso L1 vs ElasticNet) 변수 선택",
           "다중공선성이 존재하는 고차원 회귀 문제에서 불필요한 변수의 회귀계수를 정확히 `0`으로 수축시켜 자동 변수 선택(Feature Selection) 효과를 제공하는 규제는?",
           ["① Lasso (L1 규제)", "② Ridge (L2 규제)", "③ 단순 최소제곱법(OLS)", "④ k-NN (k=1)"], 1,
           "Lasso, L1 규제, Ridge, 다중공선성",
           "L1 규제(Lasso)는 절댓값 페널티 마름모 제약으로 인해 덜 중요한 계수를 정확히 0으로 만들어 희소 모델과 변수 선택 효과를 줍니다.", "3과목 모델링 핵심"),
        bw(72, 3, "[2027 제14회] 시계열 교차검증(TimeSeriesSplit)과 데이터 누수 방지",
           "주가·수요 예측 같은 시계열 모델 평가 시 무작위 K-Fold 교차검증을 사용하면 발생하는 심각한 문제와 올바른 검증 방법은?",
           ["① 미래 시점 데이터가 학습셋에 섞이는 시간 역전 데이터 누수(Look-ahead Leakage) 발생 → TimeSeriesSplit(Expanding/Rolling Window) 적용", "② 정확도가 무조건 0%가 됨 → 셔플 100회 수행", "③ 결측치가 자동 복제됨 → 상수 0 대치", "④ 학습 데이터가 무한 증가함"], 1,
           "TimeSeriesSplit, Data Leakage, 시계열 교차검증",
           "시계열에서는 미래 관측치가 학습에 포함되지 않도록 시간 순서를 보존하는 Expanding/Sliding Window(`TimeSeriesSplit`)를 사용해야 합니다.", "3과목 시계열 검증"),
        bw(73, 4, "[2027 제14회] 불균형 분류 모델 평가 — ROC-AUC vs PR-AUC(Precision-Recall)",
           "양성(사기 거래) 비율이 0.5% 미만인 극심한 클래스 불균형(Imbalanced) 데이터에서 모델 변별력을 평가할 때, 참음성(TN)이 너무 커 낙관적 착시를 일으킬 수 있는 ROC-AUC보다 권장되는 지표는?",
           ["① PR-AUC (Precision-Recall Area Under Curve) 및 F1 / Matthews 상관계수(MCC)", "② 단순 Accuracy(정확도)", "③ R² 결정계수", "④ RMSE"], 1,
           "PR-AUC, ROC-AUC, 불균형 데이터, F1-score",
           "양성 비율이 극히 낮을 때는 TN을 분모/축에 포함하지 않는 Precision-Recall Curve(PR-AUC)가 소수 클래스 탐지 성능을 훨씬 정직하게 반영합니다.", "4과목 평가 지표 심화"),
        bw(74, 4, "[2027 제14회] 설명 가능한 AI(XAI) SHAP vs Permutation Feature Importance",
           "트리 앙상블 모델에서 개별 예측 건마다 각 특성이 예측값을 기본 기대값 대비 얼마나 증가·감소시켰는지 게임이론의 섀플리 값으로 분해 설명하는 XAI 기법은?",
           ["① SHAP (SHapley Additive exPlanations)", "② K-Means Silhouette", "③ Apriori Support", "④ Shapiro-Wilk 검정"], 1,
           "SHAP, XAI, 지역적 설명, Feature Importance",
           "SHAP은 전역(Global) 중요도뿐 아니라 개별 샘플(Local) 수준에서 각 피처의 양/음 기여도 방향까지 정확히 계산합니다.", "4과목 XAI 결과해석"),
        # Practical 6 items (제14회 데이터 탐색 작업 EDA 대비)
        bp(47, 5, 2, "[작업형1·데이터탐색] 그룹별 이상치(IQR) 경계 초과 건수 탐색 및 조건 집계",
           "2027 개정 실기 '데이터 탐색 작업' 대비 문제입니다. 데이터셋에서 `category`별 `price`의 제1사분위(Q1), 제3사분위(Q3), IQR(Q3-Q1)을 구하고, `Q3 + 1.5 * IQR`을 초과하는 이상치 행의 총 개수를 정수로 출력하시오.",
           "그룹별 transform('quantile') 기반 IQR 상한 초과 행 count 출력",
           "import pandas as pd\nq1 = df.groupby('category')['price'].transform('quantile', 0.25)\nq3 = df.groupby('category')['price'].transform('quantile', 0.75)\niqr = q3 - q1\noutliers = df[df['price'] > q3 + 1.5 * iqr]\nprint(len(outliers))",
           "데이터 탐색 작업, IQR, groupby transform, 이상치 탐지",
           "그룹별 통계량을 원 행 길이 그대로 매핑할 때는 `.groupby().transform()`을 쓰면 인덱스 정렬 오류 없이 즉시 필터링할 수 있습니다.",
           "pandas.DataFrame.groupby().transform"),
        bp(48, 5, 2, "[작업형1·데이터탐색] 시계열 날짜 파싱 후 월별 전월 대비 증감률(pct_change) 최대 월 찾기",
           "날짜 문자열 컬럼 `order_date`를 `datetime`으로 변환해 연-월(`YYYY-MM`)별 `sales` 합계를 구하고, 전월 대비 매출 증가율(`pct_change`)이 가장 큰 연-월의 증가율(%)을 소수점 둘째 자리까지 반올림해 출력하시오.",
           "to_datetime + dt.to_period('M') 집계 + pct_change().max()",
           "import pandas as pd\ndf['order_date'] = pd.to_datetime(df['order_date'])\nmonthly = df.groupby(df['order_date'].dt.to_period('M'))['sales'].sum().sort_index()\nmax_pct = (monthly.pct_change() * 100).max()\nprint(round(max_pct, 2))",
           "to_datetime, pct_change, 시계열 EDA, 반올림",
           "`dt.to_period('M')`으로 월별 집계 후 `.sort_index()`로 시간순 정렬해야 `pct_change()`가 정확히 전월 대비로 계산됩니다.",
           "pandas.to_datetime, Series.pct_change"),
        bp(49, 5, 2, "[작업형1·PCA 탐색] sklearn PCA 적용 후 분산 설명률 80% 이상 달성 최소 주성분 수",
           "수치형 피처 DataFrame `X`를 `StandardScaler`로 표준화한 뒤 `PCA`를 적합하여, 누적 분산 설명 비율(`cumsum(explained_variance_ratio_)`)이 0.80 이상이 되는 최소 주성분 개수와 제1주성분 설명 비율(소수 넷째 자리 반올림)을 구하시오.",
           "np.argmax(np.cumsum(pca.explained_variance_ratio_) >= 0.80) + 1",
           "import numpy as np\nfrom sklearn.preprocessing import StandardScaler\nfrom sklearn.decomposition import PCA\nX_scaled = StandardScaler().fit_transform(X)\npca = PCA().fit(X_scaled)\ncum_var = np.cumsum(pca.explained_variance_ratio_)\nn_comp = int(np.argmax(cum_var >= 0.80) + 1)\nprint(n_comp, round(float(pca.explained_variance_ratio_[0]), 4))",
           "PCA, StandardScaler, explained_variance_ratio_, 누적분산",
           "2027 개정 출제기준에 PCA 비중이 강화되었습니다. `PCA()`에 `n_components=None`으로 먼저 적합한 뒤 `np.cumsum()`을 확인하면 최소 차원 수를 바로 구할 수 있습니다.",
           "sklearn.preprocessing.StandardScaler, sklearn.decomposition.PCA"),
        bp(50, 6, 3, "[작업형2·모델링] 수치·범주 혼합 데이터 탐색 후 Pipeline + HistGradientBoosting / RandomForest 제출",
           "학습 데이터에 수치형 결측치와 미지 범주(Unseen Category)가 함께 포함될 때, `ColumnTransformer` + `SimpleImputer` + `OneHotEncoder(handle_unknown='ignore')` 파이프라인으로 데이터 누수 없이 검증 AUC 및 테스트 CSV(`pred` 확률)를 생성하시오.",
           "ColumnTransformer + handle_unknown='ignore' + predict_proba[:, 1] 제출",
           "from sklearn.compose import ColumnTransformer\nfrom sklearn.pipeline import Pipeline\nfrom sklearn.impute import SimpleImputer\nfrom sklearn.preprocessing import OneHotEncoder\nfrom sklearn.ensemble import RandomForestClassifier\nnum_cols = X_train.select_dtypes(exclude='object').columns\ncat_cols = X_train.select_dtypes(include='object').columns\npre = ColumnTransformer([\n    ('num', SimpleImputer(strategy='median'), num_cols),\n    ('cat', Pipeline([('imp', SimpleImputer(strategy='most_frequent')), ('ohe', OneHotEncoder(handle_unknown='ignore'))]), cat_cols)\n])\npipe = Pipeline([('pre', pre), ('clf', RandomForestClassifier(n_estimators=200, random_state=42))])\npipe.fit(X_train, y_train)\nprob = pipe.predict_proba(X_test)[:, 1]\npd.DataFrame({'pred': prob}).to_csv('result.csv', index=False)",
           "ColumnTransformer, handle_unknown, Data Leakage 방지, predict_proba",
           "테스트셋에만 등장하는 범주 오류를 막으려면 `OneHotEncoder(handle_unknown='ignore')`와 `Pipeline` 일체형 전처리가 가장 안전합니다.",
           "sklearn.compose.ColumnTransformer, sklearn.pipeline.Pipeline"),
        bp(51, 7, 4, "[작업형3·통계가설] Shapiro-Wilk 정규성 검정 분기 후 독립표본 t-검정 vs Mann-Whitney U 검정",
           "두 실험군 A, B의 측정값에 대해 각각 `shapiro` 정규성 검정(유의수준 0.05)을 수행한 뒤, 두 집단 모두 정규성을 만족하면 `ttest_ind`, 하나라도 만족하지 않으면 비모수 `mannwhitneyu` 검정의 p-value를 소수점 넷째 자리까지 출력하시오.",
           "shapiro p>=0.05 여부에 따른 ttest_ind / mannwhitneyu 분기",
           "from scipy import stats\npa = stats.shapiro(A).pvalue\npb = stats.shapiro(B).pvalue\nif pa >= 0.05 and pb >= 0.05:\n    res = stats.ttest_ind(A, B)\nelse:\n    res = stats.mannwhitneyu(A, B, alternative='two-sided')\nprint(round(res.pvalue, 4))",
           "shapiro, ttest_ind, mannwhitneyu, 비모수검정",
           "2027 실기 데이터 탐색과 연계해 정규성 만족 여부에 따른 모수/비모수 검정 분기 패턴이 핵심 출제 포인트입니다.",
           "scipy.stats.shapiro, scipy.stats.mannwhitneyu"),
        bp(52, 7, 4, "[작업형3·통계가설] 로지스틱 회귀 오즈비(Odds Ratio) 및 신뢰구간 산출",
           "`statsmodels.api.Logit`으로 이진 분류 모형을 적합한 뒤 특정 독립변수 `age`의 회귀계수로부터 오즈비(`exp(coef)`)와 `age`의 p-value를 소수 넷째 자리까지 출력하시오.",
           "np.exp(model.params['age']) 및 model.pvalues['age'] 산출",
           "import numpy as np\nimport statsmodels.api as sm\nX_const = sm.add_constant(X)\nmodel = sm.Logit(y, X_const).fit(disp=False)\nodds_ratio = np.exp(model.params['age'])\nprint(round(odds_ratio, 4), round(model.pvalues['age'], 4))",
           "Logit, Odds Ratio, np.exp, pvalues",
           "로지스틱 회귀의 계수 β에 자연지수 `np.exp(β)`를 취하면 해당 변수가 1단위 증가할 때 성공(y=1) 오즈가 몇 배 변하는지(Odds Ratio) 얻을 수 있습니다.",
           "statsmodels.api.Logit, numpy.exp"),
    ]

    all_rounds = base_rounds + [r13]
    all_qs = base_qs + new_qs
    for idx, q in enumerate(all_qs, start=1):
        q["question_id"] = idx

    total_q = len(all_qs)
    written_cnt = sum(1 for q in all_qs if q["exam_stage"] == "필기")
    practical_cnt = sum(1 for q in all_qs if q["exam_stage"] == "실기")

    analytics = []
    for d in domains:
        did = d["domain_id"]
        dqs = [q for q in all_qs if q["domain_id"] == did]
        stage_tot = written_cnt if d["exam_stage"] == "필기" else practical_cnt
        analytics.append({
            "domain_id": did,
            "exam_stage": d["exam_stage"],
            "domain_name": d["domain_name"],
            "total_questions": len(dqs),
            "share_pct": round(len(dqs) * 100.0 / stage_tot, 1) if stage_tot else 0.0,
            "round_appearances": len({q["round_id"] for q in dqs}),
            "latest_year": max((q["exam_year"] for q in dqs), default=2026),
            "primary_qtype": dqs[0]["qtype_name"] if dqs else "",
            "repo_source_count": sum(1 for q in dqs if "K-Data" not in q["source"]),
            "kdata_source_count": sum(1 for q in dqs if "K-Data" in q["source"]),
        })

    if dbp.exists():
        dbp.unlink()
    conn = sqlite3.connect(dbp)
    conn.executescript("""
        CREATE TABLE rounds (round_id INTEGER PRIMARY KEY, round_title TEXT NOT NULL, exam_year INTEGER NOT NULL, exam_stage TEXT NOT NULL, agency TEXT NOT NULL, key_trend TEXT NOT NULL);
        CREATE TABLE domains (domain_id INTEGER PRIMARY KEY, exam_stage TEXT NOT NULL CHECK (exam_stage IN ('필기', '실기')), domain_code TEXT NOT NULL UNIQUE, domain_name TEXT NOT NULL, description TEXT NOT NULL);
        CREATE TABLE qtypes (qtype_id INTEGER PRIMARY KEY, qtype_code TEXT NOT NULL UNIQUE, qtype_name TEXT NOT NULL, exam_stage TEXT NOT NULL CHECK (exam_stage IN ('필기', '실기')), default_score REAL NOT NULL);
        CREATE TABLE questions (question_id INTEGER PRIMARY KEY AUTOINCREMENT, exam_stage TEXT NOT NULL CHECK (exam_stage IN ('필기', '실기')), round_id INTEGER NOT NULL REFERENCES rounds(round_id), question_no INTEGER NOT NULL, domain_id INTEGER NOT NULL REFERENCES domains(domain_id), qtype_id INTEGER NOT NULL REFERENCES qtypes(qtype_id), title TEXT NOT NULL, question_text TEXT NOT NULL, options_json TEXT NOT NULL, correct_choice INTEGER, code_or_log TEXT NOT NULL, answer_text TEXT NOT NULL, solution_code TEXT NOT NULL, core_keywords TEXT NOT NULL, explanation TEXT NOT NULL, source TEXT NOT NULL, source_url TEXT NOT NULL, escalation_note TEXT NOT NULL);
        CREATE TABLE analytics (domain_id INTEGER PRIMARY KEY REFERENCES domains(domain_id), exam_stage TEXT NOT NULL, domain_name TEXT NOT NULL, total_questions INTEGER NOT NULL, share_pct REAL NOT NULL, round_appearances INTEGER NOT NULL, latest_year INTEGER NOT NULL, primary_qtype TEXT NOT NULL, repo_source_count INTEGER NOT NULL, kdata_source_count INTEGER NOT NULL);
    """)
    conn.executemany("INSERT INTO rounds VALUES (?,?,?,?,?,?)", [(r["round_id"], r["round_title"], r["exam_year"], r["exam_stage"], r["agency"], r["key_trend"]) for r in all_rounds])
    conn.executemany("INSERT INTO domains VALUES (?,?,?,?,?)", [(d["domain_id"], d["exam_stage"], d["domain_code"], d["domain_name"], d["description"]) for d in domains])
    conn.executemany("INSERT INTO qtypes VALUES (?,?,?,?,?)", [(qt["qtype_id"], qt["qtype_code"], qt["qtype_name"], qt["exam_stage"], qt["default_score"]) for qt in qtypes])
    conn.executemany(
        "INSERT INTO questions (question_id, exam_stage, round_id, question_no, domain_id, qtype_id, title, question_text, options_json, correct_choice, code_or_log, answer_text, solution_code, core_keywords, explanation, source, source_url, escalation_note) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(q["question_id"], q["exam_stage"], q["round_id"], q["question_no"], q["domain_id"], q["qtype_id"], q["title"], q["question_text"], json.dumps(q["options"], ensure_ascii=False), q["correct_choice"], q["code_or_log"], q["answer_text"], q["solution_code"], q["core_keywords"], q["explanation"], q["source"], q["source_url"], q["escalation_note"]) for q in all_qs]
    )
    conn.executemany("INSERT INTO analytics VALUES (?,?,?,?,?,?,?,?,?,?)", [(a["domain_id"], a["exam_stage"], a["domain_name"], a["total_questions"], a["share_pct"], a["round_appearances"], a["latest_year"], a["primary_qtype"], a["repo_source_count"], a["kdata_source_count"]) for a in analytics])
    conn.commit()
    with open(sqlp, "w", encoding="utf-8") as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")
    conn.close()

    out = {
        "meta": {
            "cert_id": "bda",
            "title": "빅데이터분석기사 (BDA) 2027 개정 필기 4과목 · 실기 작업형 통합 RDB",
            "agency": "한국데이터산업진흥원(K-Data)",
            "rounds_count": len(all_rounds),
            "questions_count": total_q,
            "written_count": written_cnt,
            "practical_count": practical_cnt,
            "rounds_range": "공식 예시문제 · 제2회(2021) ~ 제14회 2027 개정 대비",
            "updated_at": "2026-12-02",
        },
        "rounds": all_rounds,
        "domains": domains,
        "qtypes": qtypes,
        "analytics": analytics,
        "questions": all_qs,
    }
    jp.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"bda expanded: {len(all_rounds)} rounds, written={written_cnt}, practical={practical_cnt}, total={total_q}")


def expand_sqld():
    data_dir = ROOT / "certs/sqld/data"
    jp = data_dir / "sqld_rdb_export.json"
    dbp = data_dir / "sqld_exam.db"
    sqlp = data_dir / "schema_and_data.sql"

    raw = json.loads(jp.read_text(encoding="utf-8"))
    base_rounds = [r for r in raw["rounds"] if int(r["round_id"]) <= 5]
    base_qs = [q for q in raw["questions"] if int(q["round_id"]) <= 5]
    subjects = raw["subjects"]
    domains = raw["domains"]
    qtypes = raw["qtypes"]
    subj_map = {s["subject_id"]: s for s in subjects}
    dom_map = {d["domain_id"]: d for d in domains}
    qt_map = {qt["qtype_id"]: qt for qt in qtypes}

    r6 = {
        "round_id": 6,
        "round_title": "2025~2026 최신 출제경향 50객관식 실전 (15선)",
        "exam_year": 2026,
        "exam_date": "2026-11-21",
        "agency": "K-Data · 50문항 객관식 체제",
        "key_trend": "제52회~현행 전 문항 객관식 출제경향 집중: NULL 3값 논리·반정규화·PIVOT/UNPIVOT·OFFSET FETCH·윈도우 프레임(ROWS vs RANGE)·REGEXP",
    }

    circles = ("①", "②", "③", "④")

    def sq(qno, did, title, text, choices, ans_idx, kw, expl, tip, code=""):
        d = dom_map[did]
        sid = d["subject_id"]
        return {
            "round_id": 6, "round_title": r6["round_title"], "exam_year": 2026, "agency": r6["agency"],
            "question_no": qno, "subject_id": sid, "subject_name": subj_map[sid]["subject_name"],
            "domain_id": did, "domain_name": d["domain_name"], "qtype_id": 1, "qtype_name": qt_map[1]["qtype_name"],
            "title": title, "question_text": text, "code_or_log": code, "choices": choices,
            "answer_index": ans_idx, "answer_text": f"{circles[ans_idx]} {choices[ans_idx]}",
            "acceptable_answers": "", "core_keywords": kw, "explanation": expl,
            "source": "SQLD 최신 50문항 객관식 출제기준 (2025~2026)", "study_tip": tip,
        }

    new_qs = [
        sq(111, 1, "식별자 구분: 주식별자 4대 특징(유·최·불·존)과 인조식별자",
           "데이터 모델링의 주식별자 특징 중 '주식별자의 속성 값은 한 번 지정되면 변하지 않아야 한다'는 특징과, 순수 업무 의미는 없으나 조인 성능·단순화를 위해 일련번호(SEQ) 등으로 부여하는 식별자 명칭으로 옳은 것은?",
           ["유일성 — 대체식별자", "불변성 — 인조식별자(Artificial Identifier)", "최소성 — 본질식별자", "존재성 — 외부식별자"], 1,
           "주식별자 특징, 불변성, 인조식별자", "주식별자 4특징은 유일성·최소성·불변성·존재성이며, 관리 편의를 위해 새로 부여하는 일련번호는 인조식별자입니다.", "1과목 10문항 과락(4개 미만) 방지!"),
        sq(112, 1, "식별 관계 vs 비식별 관계 SQL 조인 영향",
           "부모 엔터티의 주식별자를 자식 엔터티의 일반 속성(FK)으로만 상속받는 비식별 관계(Non-Identifying Relationship)의 장점으로 가장 적절한 것은?",
           ["자식 테이블 PK 길이가 계속 비대해지는 것을 막고 결합도를 낮춰 유지보수가 유연함", "항상 부모 없이 자식 데이터를 INSERT 가능(NOT NULL인 경우 제외)", "SQL 조인 조건의 개수가 기하급수적으로 늘어남", "제1정규형을 위반하게 됨"], 0,
           "비식별 관계, 식별 관계, FK, PK 비대화", "식별 관계가 중첩되면 PK 컬럼 수가 계속 증가하므로, 약한 종속이나 계층 깊이가 깊은 경우 비식별 관계로 설계해 결합도를 낮춥니다.", "식별(실선)=자식PK포함 vs 비식별(점선)=자식일반속성"),
        sq(113, 2, "BCNF와 제3정규형(3NF) 구분 사례",
           "어느 릴레이션에서 기본키가 복합키 `(학번, 과목)`이고 `(학번, 과목) → 교수`가 성립하며 동시에 기본키가 아닌 `교수` 속성이 복합키의 일부인 `과목`을 함수적으로 결정(`교수 → 과목`)할 때 위반한 정규형과 해결책은?",
           ["제1정규형 위반 — 원자값 분리", "BCNF(보이스-코드 정규형) 위반 — 결정자(`교수`)가 후보키가 되도록 `(교수, 과목)`과 `(학번, 교수)`로 분해", "제2정규형 위반 — 완전함수종속화", "제5정규형 위반 — 조인종속 제거"], 1,
           "BCNF, 결정자 후보키, 3NF 비교", "3NF까지는 만족하지만 결정자(`교수`)가 후보키가 아닌 경우 BCNF를 위반하므로 결정자를 후보키로 분리해야 합니다.", "정규화 두문자: 도(1)-부(2)-이(3)-결(BCNF)-다(4)-조(5)"),
        sq(114, 2, "슈퍼/서브타입 데이터 모델 변환(All-in-One vs One-to-One vs Plus Type)",
           "공통 속성과 개별 속성 간 데이터량 차이가 크고, 전체 통합 조회가 빈번할 때 슈퍼타입과 서브타입을 하나의 테이블로 합치는 변환 방식(A)과 이에 따른 주의점은?",
           ["Single Type(All-in-One) — 조인은 감소하나 개별 속성 NULL 발생 증가 및 테이블 블록 I/O 증가 가능", "Plus Type — 슈퍼+서브 각각 조인", "One-to-One Type — 개별 테이블 분리로 조인 0회", "Horizontal Partitioning — 행 분할"], 0,
           "슈퍼타입 서브타입, All-in-One, 반정규화", "All-in-One(Single Type)은 조인 제거에 유리하지만 해당 유형에 속하지 않는 컬럼이 NULL로 남아 공간/I/O 효율이 떨어질 수 있습니다.", "트랜잭션 유형(통합 vs 개별조회)이 변환 기준!"),
        sq(115, 3, "COUNT(*) vs COUNT(컬럼) vs NULL 산술·집계 연산",
           "다음 SQL 실행 결과로 올바른 값은? (단, `TAB`에 행 4개 `[NULL, 10, NULL, 20]`이 존재)",
           ["`3`, `2`, `15`", "`4`, `2`, `15`", "`4`, `4`, `7.5`", "`2`, `2`, `NULL`"], 1,
           "COUNT(*), COUNT(col), AVG NULL 제외", "COUNT(*)는 NULL 포함 전체 행 4를 반환, COUNT(VAL)은 NULL 제외한 2를 반환, AVG(VAL)은 `(10+20)/2 = 15`를 반환합니다.", "다중행 집계 함수는 COUNT(*) 빼고 전부 NULL을 무시하고 계산합니다.",
           "SELECT COUNT(*), COUNT(VAL), AVG(VAL) FROM TAB;"),
        sq(116, 3, "NVL2 · COALESCE · NULLIF 함수 실행 결과",
           "아래 SQL의 출력 결과는?",
           ["`0`, `B`", "`100`, `A`", "`NULL`, `B`", "`100`, `C`"], 1,
           "COALESCE, NULLIF, NVL2", "`NULLIF('A','A')`는 두 인자가 같으므로 `NULL`을 반환하고, `COALESCE(NULL, 'B', 'C')`는 첫 NULL이 아닌 `'B'`를 반환합니다. 반면 `COALESCE(NULL, 100, 200)`은 `100`, `NULLIF('A','B')`는 첫 인자 `'A'`를 반환합니다!", "COALESCE: 첫 Non-NULL / NULLIF(a,b): a==b면 NULL, 다르면 a!",
           "SELECT COALESCE(NULL, 100, 200) AS R1,\n       NULLIF('A', 'B') AS R2\nFROM DUAL;"),
        sq(117, 3, "TCL: SAVEPOINT와 DDL 자동 커밋(Auto-Commit) 주의",
           "Oracle 기준 아래 트랜잭션 순서에서 최종 `ROLLBACK;` 실행 후 `T1` 테이블에 남아 있는 행 수는?",
           ["0행", "1행", "2행", "오류 발생 후 테이블 삭제"], 1,
           "TCL, Auto Commit, DDL, CREATE TABLE, ROLLBACK", "`INSERT 10` 직후 `CREATE TABLE T2` 같은 **DDL 문장이 실행되면 그 즉시 묵시적 COMMIT**이 발생하므로 `10`은 영구 확정됩니다. 이후 `INSERT 20`만 `ROLLBACK`으로 취소되어 최종 1행이 남습니다!", "DDL(CREATE/ALTER/DROP/TRUNCATE) 실행 = 즉시 COMMIT!",
           "INSERT INTO T1 VALUES (10);\nCREATE TABLE T2 (ID INT);\nINSERT INTO T1 VALUES (20);\nROLLBACK;"),
        sq(118, 4, "NOT IN vs NOT EXISTS 서브쿼리 내 NULL 함정",
           "서브쿼리 `(SELECT MGR_ID FROM EMP)` 결과 집합에 `NULL`이 1개라도 포함되어 있을 때 아래 두 쿼리의 결과 차이는?",
           ["(1)은 0건 반환, (2)는 NULL이 아닌 매칭 행 정상 반환", "두 쿼리 모두 동일한 행 수를 반환", "(1)이 (2)보다 항상 더 많은 행을 반환", "두 쿼리 모두 구문 오류 발생"], 0,
           "NOT IN, NOT EXISTS, NULL 함정, Unknown", "`NOT IN`은 내부적으로 `!= val1 AND != val2 AND != NULL`을 평가하므로 `NULL` 비교 결과가 UNKNOWN이 되어 단 한 건도 참이 되지 못해 **0건**이 반환됩니다.", "실전 단골 1순위: NOT IN + NULL = 0 rows!"),
        sq(119, 4, "NATURAL JOIN · USING 조인 문법 오류 포인트",
           "ANSI 표준 `NATURAL JOIN` 또는 `JOIN ... USING(DEPTNO)` 사용 시 SELECT 절이나 ON 절에서 자주 발생하는 SQL 오류 원인은?",
           ["조인 기준 컬럼(`DEPTNO`)에 테이블 별칭(`E.DEPTNO`)을 붙이면 식별자 오류 발생", "조인 기준 컬럼이 반드시 2개 이상이어야 함", "항상 RIGHT OUTER JOIN으로만 동작함", "집계 함수와 함께 쓸 수 없음"], 0,
           "NATURAL JOIN, USING, 테이블 별칭 금지", "`NATURAL JOIN`과 `USING` 절에서 공통 조인 컬럼은 하나의 공유 컬럼으로 취급되므로 `E.DEPTNO`처럼 테이블 접두사/별칭을 붙일 수 없습니다.", "NATURAL/USING 조인 컬럼에는 별칭 절대 금지!"),
        sq(120, 4, "집합연산자(UNION / INTERSECT / MINUS)와 ORDER BY 규칙",
           "다음 집합 연산 SQL 중 문법적으로 올바르게 작성된 것은?",
           ["첫 번째 SELECT 절에 `ORDER BY`를 적고 UNION 뒤 두 번째 SELECT에는 생략한 경우", "전체 `UNION ALL`의 맨 마지막 줄에만 `ORDER BY 1`을 지정하고 첫 SELECT 별칭으로 정렬한 경우", "첫 SELECT(컬럼 3개)와 두 번째 SELECT(컬럼 2개)를 UNION한 경우", "두 번째 SELECT의 별칭만을 사용해 맨 마지막에 ORDER BY한 경우"], 1,
           "UNION, UNION ALL, ORDER BY 위치, 컬럼 개수 일치", "집합 연산 시 SELECT 컬럼 수와 대응 데이터 타입이 같아야 하며, `ORDER BY`는 전체 쿼리의 맨 마지막에 1회만(첫 번째 SELECT의 컬럼명/별칭 또는 순번 기준) 기술합니다.", "집합연산 ORDER BY는 맨 끝 + 첫 번째 SELECT 기준!"),
        sq(121, 5, "GROUPING(col) 함수와 ROLLUP 소계·총계 판별",
           "`GROUP BY ROLLUP(DEPTNO, JOB)` 쿼리에서 `GROUPING(DEPTNO)=0`이고 `GROUPING(JOB)=1`인 행이 의미하는 것은?",
           ["부서와 직무별 세부 행", "특정 부서(`DEPTNO`)별 소계(Subtotal) 행", "전체 총계(Grand Total) 행", "모든 값이 NULL인 오류 행"], 1,
           "ROLLUP, GROUPING 함수, 소계 판별", "`GROUPING(col)`은 해당 컬럼이 소계/총계 집계를 위해 NULL로 생성된 경우 `1`, 실제 데이터 그룹이면 `0`을 반환합니다.", "GROUPING=1이면 집계 행(소계/총계)!"),
        sq(122, 5, "윈도우 함수 RANK vs DENSE_RANK vs ROW_NUMBER 및 ROWS vs RANGE",
           "동일 값 `[100, 100, 90]`이 내림차순 정렬될 때 `RANK / DENSE_RANK / ROW_NUMBER` 결과와, 윈도우 프레임 기본값(ORDER BY 명시 시)의 차이로 옳은 것은?",
           ["RANK `(1,1,3)` · DENSE_RANK `(1,1,2)` · ROW_NUMBER `(1,2,3)` / ORDER BY만 쓸 때 기본 프레임은 `RANGE UNBOUNDED PRECEDING AND CURRENT ROW`", "RANK `(1,2,3)` · DENSE_RANK `(1,1,3)` / 기본 프레임 `ROWS`", "세 함수 모두 `(1,1,2)` 반환", "기본 프레임은 항상 전체 테이블 마지막 행까지"], 0,
           "RANK, DENSE_RANK, ROW_NUMBER, RANGE vs ROWS", "`ORDER BY`가 들어간 윈도우 함수는 프레임을 생략하면 `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`가 기본 적용되어 동점 행(peer)을 한꺼번에 누적 합산합니다.", "동점 누적합 차이(ROWS vs RANGE) 매년 출제!"),
        sq(123, 5, "계층형 질의(CONNECT BY · PRIOR 위치 · ORDER SIBLINGS BY)",
           "Oracle 계층형 질의에서 `START WITH MGR IS NULL CONNECT BY PRIOR EMPNO = MGR`일 때 전개 방향과 동일 부모 아래 형제 노드끼리만 급여 내림차순 정렬하는 절은?",
           ["순방향 전개(Top-Down) · `ORDER SIBLINGS BY SAL DESC`", "역방향 전개(Bottom-Up) · `ORDER BY SAL DESC`", "순방향 전개 · `GROUP BY SAL DESC`", "레벨 무작위 전개 · `HAVING SAL DESC`"], 0,
           "CONNECT BY PRIOR, 계층형 질의, ORDER SIBLINGS BY", "`PRIOR 자식참조부모키(EMPNO) = 부모컬럼`? 주의! `PRIOR EMPNO = MGR`은 직전 행의 `EMPNO`가 다음 행의 `MGR`인 부하를 찾는 **순방향(Top-Down)**입니다. 계층 트리를 유지하며 정렬하려면 `ORDER SIBLINGS BY`를 사용합니다.", "PRIOR 내 키 = 다음 MGR → 위에서 아래(순방향)!"),
        sq(124, 6, "2024~2026 신유형: OFFSET / FETCH NEXT WITH TIES Top-N 페이징",
           "2024년 이후 SQLD 2과목에 추가된 ANSI Top-N 구문 `SELECT ENAME, SAL FROM EMP ORDER BY SAL DESC OFFSET 2 ROWS FETCH NEXT 3 ROWS WITH TIES;` 실행 결과 설명으로 옳은 것은?",
           ["상위 2행을 건너뛴 뒤 3번째 행부터 3개 행을 가져오며, 마지막 5번째 행과 SAL이 같은 동점자가 있으면 함께 포함해 반환한다", "무조건 처음 3행만 반환하고 OFFSET은 무시한다", "SAL 오름차순으로 마지막 2행만 삭제한다", "Oracle에서만 지원되고 ANSI SQL 표준이 아니다"], 0,
           "OFFSET, FETCH NEXT, WITH TIES, Top-N", "`OFFSET n ROWS`는 n행 건너뛰기, `FETCH NEXT m ROWS WITH TIES`는 m번째 행과 ORDER BY 기준 값이 같은 동점 행까지 모두 포함해 반환하는 ANSI 표준입니다.", "WITH TIES는 ORDER BY 필수!"),
        sq(125, 6, "2024~2026 신유형: REGEXP_SUBSTR / REGEXP_COUNT 정규표현식 결과",
           "`SELECT REGEXP_SUBSTR('A12-B345-C6', '[0-9]+', 1, 2), REGEXP_COUNT('SQLD_2026_52', '[0-9]') FROM DUAL;` 실행 결과로 옳은 것은?",
           ["`'12'`, `4`", "`'345'`, `6`", "`'345'`, `2`", "`'6'`, `8`"], 1,
           "REGEXP_SUBSTR, REGEXP_COUNT, 정규표현식", "`REGEXP_SUBSTR(..., '[0-9]+', 1, 2)`는 1번째 문자부터 탐색해 **2번째** 숫자 덩어리 `'345'`를 추출하며, `REGEXP_COUNT(..., '[0-9]')`는 개별 숫자 문자(`2,0,2,6,5,2`) 개수 **6**을 반환합니다!", "`+`(덩어리) 유무와 occurrence(몇 번째 매치) 인자 정확히 읽기!"),
    ]

    all_rounds = base_rounds + [r6]
    all_qs = base_qs + new_qs
    for idx, q in enumerate(all_qs, start=1):
        q["question_id"] = idx

    total_q = len(all_qs)
    analytics = []
    for d in domains:
        did = d["domain_id"]
        sid = d["subject_id"]
        dqs = [q for q in all_qs if q["domain_id"] == did]
        analytics.append({
            "domain_id": did,
            "subject_id": sid,
            "subject_name": subj_map[sid]["subject_name"],
            "domain_name": d["domain_name"],
            "total_questions": len(dqs),
            "share_pct": round(len(dqs) * 100.0 / total_q, 1),
            "mcq_count": sum(1 for q in dqs if q["qtype_id"] == 1),
            "short_count": sum(1 for q in dqs if q["qtype_id"] == 2),
            "round_appearances": len({q["round_id"] for q in dqs}),
        })

    if dbp.exists():
        dbp.unlink()
    conn = sqlite3.connect(dbp)
    conn.executescript("""
        CREATE TABLE exam_rounds (round_id INTEGER PRIMARY KEY, round_title TEXT NOT NULL, exam_year INTEGER NOT NULL, exam_date TEXT NOT NULL, agency TEXT NOT NULL, key_trend TEXT NOT NULL);
        CREATE TABLE categories_subject (subject_id INTEGER PRIMARY KEY, subject_code TEXT NOT NULL UNIQUE, subject_name TEXT NOT NULL, weight_pct INTEGER NOT NULL, pass_cut INTEGER NOT NULL, description TEXT NOT NULL);
        CREATE TABLE categories_domain (domain_id INTEGER PRIMARY KEY, domain_code TEXT NOT NULL UNIQUE, domain_name TEXT NOT NULL, subject_id INTEGER NOT NULL REFERENCES categories_subject(subject_id), description TEXT NOT NULL);
        CREATE TABLE categories_qtype (qtype_id INTEGER PRIMARY KEY, qtype_code TEXT NOT NULL UNIQUE, qtype_name TEXT NOT NULL, description TEXT NOT NULL);
        CREATE TABLE questions (question_id INTEGER PRIMARY KEY AUTOINCREMENT, round_id INTEGER NOT NULL REFERENCES exam_rounds(round_id), question_no INTEGER NOT NULL, subject_id INTEGER NOT NULL REFERENCES categories_subject(subject_id), domain_id INTEGER NOT NULL REFERENCES categories_domain(domain_id), qtype_id INTEGER NOT NULL REFERENCES categories_qtype(qtype_id), title TEXT NOT NULL, question_text TEXT NOT NULL, code_or_log TEXT NOT NULL DEFAULT '', choices_json TEXT NOT NULL DEFAULT '[]', answer_index INTEGER NOT NULL DEFAULT -1, answer_text TEXT NOT NULL, acceptable_answers TEXT NOT NULL DEFAULT '', core_keywords TEXT NOT NULL, explanation TEXT NOT NULL, source TEXT NOT NULL, study_tip TEXT NOT NULL);
        CREATE TABLE domain_analytics (domain_id INTEGER PRIMARY KEY REFERENCES categories_domain(domain_id), subject_id INTEGER NOT NULL, subject_name TEXT NOT NULL, domain_name TEXT NOT NULL, total_questions INTEGER NOT NULL, share_pct REAL NOT NULL, mcq_count INTEGER NOT NULL, short_count INTEGER NOT NULL, round_appearances INTEGER NOT NULL);
    """)
    conn.executemany("INSERT INTO exam_rounds VALUES (?,?,?,?,?,?)", [(r["round_id"], r["round_title"], r["exam_year"], r["exam_date"], r["agency"], r["key_trend"]) for r in all_rounds])
    conn.executemany("INSERT INTO categories_subject VALUES (?,?,?,?,?,?)", [(s["subject_id"], s["subject_code"], s["subject_name"], s["weight_pct"], s["pass_cut"], s["description"]) for s in subjects])
    conn.executemany("INSERT INTO categories_domain VALUES (?,?,?,?,?)", [(d["domain_id"], d["domain_code"], d["domain_name"], d["subject_id"], d["description"]) for d in domains])
    conn.executemany("INSERT INTO categories_qtype VALUES (?,?,?,?)", [(qt["qtype_id"], qt["qtype_code"], qt["qtype_name"], qt["description"]) for qt in qtypes])
    conn.executemany(
        "INSERT INTO questions (question_id, round_id, question_no, subject_id, domain_id, qtype_id, title, question_text, code_or_log, choices_json, answer_index, answer_text, acceptable_answers, core_keywords, explanation, source, study_tip) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(q["question_id"], q["round_id"], q["question_no"], q["subject_id"], q["domain_id"], q["qtype_id"], q["title"], q["question_text"], q.get("code_or_log") or "", json.dumps(q["choices"], ensure_ascii=False), q["answer_index"], q["answer_text"], q.get("acceptable_answers") or "", q["core_keywords"], q["explanation"], q["source"], q["study_tip"]) for q in all_qs]
    )
    conn.executemany("INSERT INTO domain_analytics VALUES (?,?,?,?,?,?,?,?,?)", [(a["domain_id"], a["subject_id"], a["subject_name"], a["domain_name"], a["total_questions"], a["share_pct"], a["mcq_count"], a["short_count"], a["round_appearances"]) for a in analytics])
    conn.commit()
    with open(sqlp, "w", encoding="utf-8") as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")
    conn.close()

    out = {
        "meta": {
            "cert_id": "sqld",
            "title": "SQLD (SQL 개발자) 50객관식 개정 통합 RDB & 실전 CBT 플랫폼",
            "rounds_count": len(all_rounds),
            "questions_count": total_q,
            "mcq_count": sum(1 for q in all_qs if q["qtype_id"] == 1),
            "short_count": sum(1 for q in all_qs if q["qtype_id"] == 2),
            "subject1_count": sum(1 for q in all_qs if q["subject_id"] == 1),
            "subject2_count": sum(1 for q in all_qs if q["subject_id"] == 2),
            "updated_at": "2026-12-02",
        },
        "rounds": all_rounds,
        "subjects": subjects,
        "domains": domains,
        "qtypes": qtypes,
        "analytics": analytics,
        "questions": all_qs,
    }
    jp.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"sqld expanded: {len(all_rounds)} rounds, total={total_q} (mcq={out['meta']['mcq_count']})")


def expand_adsp():
    data_dir = ROOT / "certs/adsp/data"
    jp = data_dir / "adsp_rdb_export.json"
    dbp = data_dir / "adsp_exam.db"
    sqlp = data_dir / "schema_and_data.sql"

    raw = json.loads(jp.read_text(encoding="utf-8"))
    base_rounds = [r for r in raw["rounds"] if int(r["round_id"]) != 48]
    base_qs = [q for q in raw["questions"] if int(q["round_id"]) != 48]
    domains = raw["domains"]
    qtypes = raw["qtypes"]
    dom_map = {d["domain_id"]: d for d in domains}
    qt_map = {qt["qtype_id"]: qt for qt in qtypes}

    r48 = {
        "round_id": 48,
        "round_title": "제40~48회 전 문항 객관식 개편 핵심 (20선)",
        "exam_year": 2026,
        "exam_date": "2026-11-01",
        "agency": "Kdata (제40회~ 50객관식)",
        "key_trend": "2024 제40회부터 단답형 폐지 후 전 문항 50객관식 체제 반영: DIKW/가명익명·기획거버넌스·통계/R/ML 평가 실전 20선",
    }

    circles = ("①", "②", "③", "④")

    def aq(qno, did, subtopic, title, text, choices, corr_1based, kw, expl, code=""):
        d = dom_map[did]
        qt = qt_map[1]
        return {
            "round_id": 48, "round_title": r48["round_title"], "exam_year": 2026, "agency": r48["agency"],
            "question_no": qno, "domain_id": did, "domain_name": d["domain_name"],
            "qtype_id": 1, "qtype_name": qt["qtype_name"], "default_score": qt["default_score"],
            "subtopic": subtopic, "title": title, "question_text": text, "code_or_log": code,
            "choices": choices, "correct_choice": corr_1based,
            "answer_text": f"{circles[corr_1based - 1]} {choices[corr_1based - 1]}",
            "core_keywords": kw, "explanation": expl,
            "source": "ADsP 제40~48회 전 문항 객관식 개편 핵심문제",
        }

    new_qs = [
        aq(1, 1, "데이터의 이해", "메타데이터(Metadata)와 데이터 딕셔너리 구분",
           "데이터베이스나 데이터 웨어하우스에서 '데이터에 대한 데이터'로서 데이터 구조·위치·타입·소유자 등을 기술하는 것은?",
           ["메타데이터(Metadata)", "원시 트랜잭션 데이터", "더미 변수(Dummy Variable)", "오차항(Residual)"], 1,
           "메타데이터, 데이터 딕셔너리, 데이터 이해", "메타데이터는 데이터 자체를 설명·관리하기 위해 정의되는 구조화된 데이터입니다."),
        aq(2, 1, "데이터베이스", "OLTP vs OLAP(다차원 분석) 특성 비교",
           "기업의 방대한 과거 이력 데이터를 기반으로 다차원 관점에서 의사결정을 지원하는 분석 시스템(OLAP)의 연산 중, 상위 계층(연도)에서 하위 계층(분기/월)으로 상세 데이터를 내려다보는 연산은?",
           ["드릴 다운(Drill-Down)", "롤 업(Roll-Up)", "피벗(Pivot)", "슬라이싱(Slicing)"], 1,
           "OLAP, 드릴다운, 롤업, 다차원분석", "Drill-Down은 요약에서 상세 수준으로 내려가고, Roll-Up은 상세에서 상위 요약 수준으로 집계합니다."),
        aq(3, 1, "개인정보·비식별화", "가명정보 vs 익명정보 법적 구분 및 k-익명성",
           "추가 정보의 결합 없이는 특정 개인을 알아볼 수 없도록 처리했으나, 결합 시 재식별이 가능해 통계·과학적 연구 등에 동의 없이 활용 가능한 정보는?",
           ["가명정보", "익명정보(절대 재식별 불가)", "민감정보 원본", "고유식별정보 원본"], 1,
           "가명정보, 익명정보, k-익명성, 비식별화", "가명정보는 추가 정보 없이는 특정 개인을 알아볼 수 없게 처리한 정보로 개인정보보호법상 특례가 적용되며, 익명정보는 법 적용 대상에서 제외됩니다."),
        aq(4, 1, "빅데이터 거버넌스", "마이데이터(MyData)와 데이터 결합 생태계",
           "정보주체가 자신의 개인신용정보를 보유 기관으로부터 본인 또는 지정된 제3자에게 전송하도록 요구할 수 있는 법적 권리는?",
           ["개인신용정보 전송요구권 (정보이동권)", "잊혀질 권리", "저작권 신탁권", "특허 우선심사권"], 1,
           "마이데이터, 전송요구권, 정보이동권", "마이데이터 산업의 핵심 기반은 정보주체가 자신의 데이터를 제3자에게 전송 요구할 수 있는 전송요구권입니다."),
        aq(5, 2, "분석 기획", "데이터 분석 과제 4가지 유형 (문제 vs 해결방안)",
           "데이터 분석 대상(문제)은 명확하나 해결 방안(분석 방법론)을 알지 못해 다양한 알고리즘과 시나리오 탐색을 통해 해법을 찾아가는 과제 유형은?",
           ["통찰(Insight)", "최적화(Optimization)", "발견(Discovery)", "솔루션(Solution)"], 1,
           "분석과제 4유형, 통찰, 최적화, 발견, 솔루션", "대상 Known & 방법 Known=최적화, 대상 Known & 방법 Unknown=통찰, 대상 Unknown & 방법 Known=솔루션, 둘 다 Unknown=발견입니다."),
        aq(6, 2, "분석 방법론", "KDD vs CRISP-DM 프로세스 단계 매핑",
           "CRISP-DM 6단계 중 비즈니스 요구사항을 이해한 직후 원천 데이터를 수집하고 기술 통계·시각화로 품질을 파악하는 단계는?",
           ["데이터 이해(Data Understanding)", "모델링(Modeling)", "전개(Deployment)", "평가(Evaluation)"], 1,
           "CRISP-DM 6단계, 데이터 이해, KDD", "CRISP-DM 순서는 업무 이해 → 데이터 이해 → 데이터 준비 → 모델링 → 평가 → 전개입니다."),
        aq(7, 2, "과제 우선순위", "시급성 vs 난이도 기반 분석 과제 포트폴리오 사분면",
           "데이터 분석 과제 평가 시 비즈니스 가치가 높아 시급성(Value)도 크고, 기존 역량으로 난이도(Difficulty)도 낮아 가장 먼저 파일럿·즉시 추진해야 하는 영역은?",
           ["I·III사분면 중 '시급성 높음 · 난이도 낮음(Quick Win / 우선 적용 영역)'", "시급성 낮음 · 난이도 높음 영역", "난이도만 가장 높고 가치 없는 영역", "데이터 수집 불가능 영역"], 1,
           "분석 과제 우선순위, Quick Win, 시급성 난이도", "시급성이 높고 난이도가 낮은 영역이 최우선 실행(Quick Win) 대상입니다."),
        aq(8, 2, "분석 거버넌스", "분석 성숙도 모델 3단계 및 조직 구조(집중형·기능형·분산형)",
           "전사 분석 조직 중 별도의 독립 전담 분석 부서를 두지 않고 각 현업 부서 내에 분석 인력을 배치해 현업 밀착형 과제를 수행하지만, 전사 중복·역량 공유가 어려울 수 있는 구조는?",
           ["분산형 조직 구조", "집중형(CoE) 조직 구조", "기능형 구조", "하이브리드 허브앤스포크"], 0+1,  # wait index 1 -> choice 1! Let's fix carefully: index 1-based is 1!
           "분석 조직 구조, 분산형, 집중형, 기능형", "분산 구조는 현업에 분석가를 배치해 신속한 과제 수행이 가능하나 전사적 표준화·중복 방지가 어렵습니다."),
        aq(9, 3, "R/데이터마트", "R 결측치 처리(complete.cases) 및 reshape2 melt/cast",
           "R 데이터프레임 `df`에서 결측치(NA)가 하나라도 포함된 행을 제거하고 완전한 관측치만 추출하는 함수와 결과 설명으로 옳은 것은?",
           ["`na.omit(df)` 또는 `df[complete.cases(df), ]` — NA 포함 행 전체 제거", "`is.na(df)` — NA 값만 자동 평균 대체", "`summary(df)` — 결측치 자동 삭제", "`melt(df)` — NA를 0으로 치환"], 1,
           "R 결측치, na.omit, complete.cases", "`complete.cases()`는 NA가 없는 행이면 TRUE를 반환하고, `na.omit()`은 NA 포함 행을 제거한 데이터프레임을 반환합니다."),
        aq(10, 3, "기초통계", "표본평균 표본분포(중심극한정리) 및 신뢰구간 폭 변화",
           "모집단이 정규분포가 아니더라도 표본 크기 `n`이 충분히 크면(보통 n ≥ 30) 표본평균 분포가 근사적으로 정규분포를 따른다는 정리(A)와, `n`이 4배 커질 때 신뢰구간 폭의 변화는?",
           ["중심극한정리(CLT) — 폭이 1/2로 감소 (표준오차 σ/√n)", "큰 수의 법칙 — 폭이 4배 증가", "베이즈 정리 — 폭 불변", "체비쇼프 부등식 — 폭이 2배 증가"], 1,
           "중심극한정리, 신뢰구간, 표준오차, 표본크기", "신뢰구간 폭은 `σ / √n`에 비례하므로 n이 4배가 되면 √4=2배로 분모가 커져 폭이 절반(1/2)으로 줄어듭니다."),
        aq(11, 3, "가설검정", "제1종 오류(α) vs 제2종 오류(β) 및 p-value 해석",
           "귀무가설(H₀)이 실제로 참인데 이를 기각하는 오류(A)와, p-value = 0.032일 때 유의수준 α = 0.05에서의 통계적 판정(B)으로 옳은 것은?",
           ["제1종 오류(α) — p < α 이므로 귀무가설 H₀ 기각", "제2종 오류(β) — 귀무가설 H₀ 채택", "제1종 오류(α) — 대립가설 H₁ 기각", "제2종 오류(β) — 표본수 무조건 증가 필요"], 1,
           "제1종 오류, 유의수준, p-value, 가설검정", "p-value(0.032) < 유의수준 α(0.05)이므로 통계적으로 유의미해 귀무가설 H₀를 기각합니다."),
        aq(12, 3, "상관·회귀", "다중선형회귀 수정된 결정계수(Adjusted R²) & 다중공선성 VIF",
           "다중선형회귀에서 유의하지 않은 독립변수를 계속 추가해도 일반 결정계수(R²)가 무조건 증가하는 단점을 보완하는 지표(A)와, 다중공선성 의심 기준 VIF 값(B)은?",
           ["수정된 결정계수(Adjusted R²) — 보통 VIF ≥ 10 이상 시 다중공선성 의심", "F-통계량 — VIF ≤ 1", "더빈-왓슨 통계량 — VIF == 0", "AIC — VIF ≤ 0.5"], 1,
           "Adjusted R2, 다중공선성, VIF, 회귀진단", "Adjusted R²는 자유도를 보정해 불필요한 변수 추가 시 감소할 수 있으며, 분산팽창지수 VIF가 10 이상이면 다중공선성을 진단합니다."),
        aq(13, 3, "상관·회귀", "더빈-왓슨(Durbin-Watson) 통계량과 잔차 자기상관 검증",
           "회귀분석의 오차항 독립성(자기상관 유무)을 검정하는 Durbin-Watson 통계량 값이 `2.0` 부근일 때 의미하는 해석으로 옳은 것은?",
           ["오차항 간 자기상관이 거의 없어 독립성 가정을 만족함 (0에 가까우면 양(+), 4에 가까우면 음(-)의 자기상관)", "양의 자기상관이 극심하여 모형 폐기", "이분산성이 100% 발생함", "다중공선성이 존재함"], 1,
           "더빈왓슨, Durbin-Watson, 자기상관, 잔차가정", "Durbin-Watson 값은 0~4 범위를 가지며 2에 가까울수록 자기상관 없음, 0 부근은 양의 자기상관, 4 부근은 음의 자기상관입니다."),
        aq(14, 3, "시계열", "정상성 조건 및 ARIMA(p, d, q) 차수 의미",
           "비정상 시계열을 정상 시계열로 변환하기 위해 1차 차분(Differencing)을 1회 수행한 자기회귀(p=2)·이동평균(q=1) 모형의 ARIMA 표기와, 계절성이 없는 백색잡음(White Noise)과 다른 정상성 요건은?",
           ["ARIMA(2, 1, 1) — 시간 t에 무관하게 평균·분산 일정 및 공분산이 시차(Lag)에만 의존", "ARIMA(1, 2, 1) — 시간에 따라 평균과 분산이 계속 증가", "ARMA(2, 0) — 차분 횟수 d=2 고정", "ARIMA(0, 0, 0) — 추세 계절성 필수 포함"], 1,
           "ARIMA, 정상성, 차분, 자기공분산", "ARIMA(p, d, q)에서 d는 차분 횟수이며, 약정상성(Weak Stationarity)은 평균·분산 일정 및 공분산의 시차 의존성을 의미합니다."),
        aq(15, 3, "차원축소", "주성분분석(PCA) 목적과 요인분석(Factor Analysis) 차이",
           "다수의 상관된 변수들의 분산을 최대한 보존하는 직교 선형 결합으로 차원을 축소하는 PCA와 달리, 관측 변수들 이면의 잠재 요인(Latent Factor) 구조를 규명하는 데 초점을 둔 기법은?",
           ["요인분석 (Factor Analysis)", "로지스틱 회귀", "Apriori 연관분석", "SVM 커널 트릭"], 1,
           "PCA, 요인분석, 차원축소, 잠재요인", "PCA는 분산 최대화 기반 선형 축소(제1주성분→제2주성분 순서 존재), 요인분석은 관측변수에 내재된 공통 잠재요인 해석에 집중합니다."),
        aq(16, 3, "분류 모델", "로지스틱 회귀 오즈(Odds)와 로짓 변환 범위",
           "성공 확률이 `p = 0.8`일 때 오즈(Odds = p / (1-p))의 값과, 로짓 변환 `ln(p / (1-p))`의 값 범위로 옳은 것은?",
           ["Odds = 4 — 로짓 값은 (-∞, +∞) 전 실수 범위", "Odds = 0.25 — 로짓 값은 [0, 1] 범위", "Odds = 0.8 — 로짓 값은 항상 양수", "Odds = 5 — 로짓 값은 음수 불가"], 1,
           "로지스틱 회귀, 오즈, 로짓변환, 시그모이드", "p=0.8이면 Odds = 0.8 / 0.2 = 4이며, 로그 오즈(로짓)는 (-∞, +∞) 범위를 가집니다."),
        aq(17, 3, "분류 평가", "혼동행렬(Confusion Matrix) 재현율(Recall) · 정밀도(Precision) · F1-score 계산",
           "질병 진단 모델 평가 결과 `TP=80, FN=20, FP=20, TN=80`일 때 정밀도(Precision), 재현율(Recall), F1-score 값으로 모두 올바른 것은?",
           ["Precision = 0.80, Recall = 0.80, F1 = 0.80", "Precision = 0.50, Recall = 0.90, F1 = 0.64", "Precision = 0.90, Recall = 0.50, F1 = 0.64", "Precision = 0.80, Recall = 0.40, F1 = 0.53"], 1,
           "혼동행렬, 정밀도, 재현율, F1-score", "Precision = TP/(TP+FP) = 80/100 = 0.80, Recall = TP/(TP+FN) = 80/100 = 0.80, F1 = 2*(0.8*0.8)/(0.8+0.8) = 0.80입니다."),
        aq(18, 3, "앙상블", "배깅(Bagging · Random Forest) vs 부스팅(Boosting · XGBoost)",
           "붓스트랩 표본으로 여러 결정트리를 **병렬** 학습해 분산(Variance)을 줄이는 배깅(A)과 달리, 이전 모델의 오차(잔차)에 가중치/기울기를 부여해 **순차** 보완하며 편향(Bias)을 줄이는 앙상블 기법(B)은?",
           ["(A) Random Forest — (B) Gradient Boosting / AdaBoost", "(A) XGBoost — (B) K-Means", "(A) K-NN — (B) DBSCAN", "(A) SVM — (B) PCA"], 1,
           "배깅, 부스팅, 랜덤포레스트, XGBoost, 편향-분산", "Bagging은 병렬 학습(분산 감소), Boosting은 순차 잔차 학습(편향 감소, 과적합 규제 필요)이 핵심 차이입니다."),
        aq(19, 3, "군집분석", "K-Means vs DBSCAN vs 계층적 군집(와드 연결법) 비교",
           "K-Means와 달리 군집 개수 `K`를 미리 지정할 필요가 없고, 밀도 기반으로 임의의 비구형(초승달 등) 군집 탐색 및 노이즈(이상치) 분리가 가능한 군집 알고리즘은?",
           ["DBSCAN", "계층적 단일연결법 고정 2군집", "PAM (K-Medoids)", "선형판별분석(LDA)"], 1,
           "DBSCAN, K-Means 비교, 밀도기반군집, 노이즈", "DBSCAN은 `eps`(반경)와 `minPts`(최소 이웃 수)로 밀도 기반 군집을 찾아 비구형 클러스터와 노이즈를 잘 구분합니다."),
        aq(20, 3, "연관분석", "지지도(Support) · 신뢰도(Confidence) · 향상도(Lift) 계산 및 해석",
           "총 거래 100건 중 `{우유}` 포함 50건, `{빵}` 포함 40건, `{우유, 빵}` 동시 포함 30건일 때 지지도 P(우유∩빵), 신뢰도 P(빵|우유), 향상도(Lift) 값은?",
           ["지지도 0.30, 신뢰도 0.60, 향상도 1.50 (양의 상관관계)", "지지도 0.50, 신뢰도 0.40, 향상도 0.80 (음의 상관관계)", "지지도 0.30, 신뢰도 0.75, 향상도 1.00 (독립)", "지지도 0.40, 신뢰도 0.60, 향상도 2.00"], 1,
           "연관분석, 지지도, 신뢰도, 향상도, Lift", "Support = 30/100 = 0.30, Confidence(우유→빵) = 30/50 = 0.60, Lift = Confidence / P(빵) = 0.60 / 0.40 = 1.50 (>1이므로 양의 연관)입니다."),
    ]

    all_rounds = base_rounds + [r48]
    all_qs = base_qs + new_qs
    for idx, q in enumerate(all_qs, start=1):
        q["question_id"] = idx

    total_q = len(all_qs)
    analytics = []
    for d in domains:
        did = d["domain_id"]
        dqs = [q for q in all_qs if q["domain_id"] == did]
        mcq_c = sum(1 for q in dqs if q["qtype_id"] == 1)
        short_c = sum(1 for q in dqs if q["qtype_id"] == 2)
        analytics.append({
            "domain_id": did,
            "domain_name": d["domain_name"],
            "total_questions": len(dqs),
            "share_pct": round(len(dqs) * 100.0 / total_q, 1),
            "mcq_count": mcq_c,
            "short_count": short_c,
            "round_appearances": len({q["round_id"] for q in dqs}),
            "primary_qtype": f"객관식 {mcq_c} / 단답(암기보조) {short_c}",
        })

    if dbp.exists():
        dbp.unlink()
    conn = sqlite3.connect(dbp)
    conn.executescript("""
        CREATE TABLE exam_rounds (round_id INTEGER PRIMARY KEY, round_title TEXT NOT NULL, exam_year INTEGER NOT NULL, exam_date TEXT NOT NULL, agency TEXT NOT NULL, key_trend TEXT NOT NULL);
        CREATE TABLE categories_domain (domain_id INTEGER PRIMARY KEY, domain_code TEXT NOT NULL UNIQUE, domain_name TEXT NOT NULL, description TEXT NOT NULL);
        CREATE TABLE categories_qtype (qtype_id INTEGER PRIMARY KEY, qtype_code TEXT NOT NULL UNIQUE, qtype_name TEXT NOT NULL, default_score INTEGER NOT NULL, description TEXT NOT NULL);
        CREATE TABLE questions (question_id INTEGER PRIMARY KEY AUTOINCREMENT, round_id INTEGER NOT NULL, question_no INTEGER NOT NULL, domain_id INTEGER NOT NULL, qtype_id INTEGER NOT NULL, subtopic TEXT NOT NULL, title TEXT NOT NULL, question_text TEXT NOT NULL, code_or_log TEXT DEFAULT '', choices_json TEXT NOT NULL, correct_choice INTEGER, answer_text TEXT NOT NULL, core_keywords TEXT NOT NULL, explanation TEXT NOT NULL, source TEXT NOT NULL, FOREIGN KEY (round_id) REFERENCES exam_rounds(round_id), FOREIGN KEY (domain_id) REFERENCES categories_domain(domain_id), FOREIGN KEY (qtype_id) REFERENCES categories_qtype(qtype_id), UNIQUE(round_id, question_no));
        CREATE TABLE domain_analytics (domain_id INTEGER PRIMARY KEY, domain_name TEXT NOT NULL, total_questions INTEGER NOT NULL, share_pct REAL NOT NULL, mcq_count INTEGER NOT NULL, short_count INTEGER NOT NULL, round_appearances INTEGER NOT NULL, primary_qtype TEXT NOT NULL, FOREIGN KEY (domain_id) REFERENCES categories_domain(domain_id));
    """)
    conn.executemany("INSERT INTO exam_rounds VALUES (?,?,?,?,?,?)", [(r["round_id"], r["round_title"], r["exam_year"], r["exam_date"], r["agency"], r["key_trend"]) for r in all_rounds])
    conn.executemany("INSERT INTO categories_domain VALUES (?,?,?,?)", [(d["domain_id"], d["domain_code"], d["domain_name"], d["description"]) for d in domains])
    conn.executemany("INSERT INTO categories_qtype VALUES (?,?,?,?,?)", [(qt["qtype_id"], qt["qtype_code"], qt["qtype_name"], qt["default_score"], qt["description"]) for qt in qtypes])
    conn.executemany(
        "INSERT INTO questions (question_id, round_id, question_no, domain_id, qtype_id, subtopic, title, question_text, code_or_log, choices_json, correct_choice, answer_text, core_keywords, explanation, source) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        [(q["question_id"], q["round_id"], q["question_no"], q["domain_id"], q["qtype_id"], q["subtopic"], q["title"], q["question_text"], q.get("code_or_log") or "", json.dumps(q["choices"], ensure_ascii=False), q["correct_choice"], q["answer_text"], q["core_keywords"], q["explanation"], q["source"]) for q in all_qs]
    )
    conn.executemany("INSERT INTO domain_analytics VALUES (?,?,?,?,?,?,?,?)", [(a["domain_id"], a["domain_name"], a["total_questions"], a["share_pct"], a["mcq_count"], a["short_count"], a["round_appearances"], a["primary_qtype"]) for a in analytics])
    conn.commit()
    with open(sqlp, "w", encoding="utf-8") as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")
    conn.close()

    out = {
        "meta": {
            "cert_id": "adsp",
            "title": "ADsP(데이터분석 준전문가) 제40~48회 전 문항 객관식 기출·핵심 RDB 플랫폼",
            "rounds_count": len(all_rounds),
            "questions_count": total_q,
            "rounds_range": "제15~36회 복원 + 출제기준 핵심 + 제40~48회 50객관식 핵심 20선",
            "updated_at": "2026-12-02",
        },
        "rounds": all_rounds,
        "domains": domains,
        "qtypes": qtypes,
        "analytics": analytics,
        "questions": all_qs,
    }
    jp.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"adsp expanded: {len(all_rounds)} rounds, total={total_q}")


def main():
    expand_isec_written()
    expand_isec_practical()
    expand_itpe()
    expand_bda()
    expand_sqld()
    expand_adsp()


if __name__ == "__main__":
    main()
