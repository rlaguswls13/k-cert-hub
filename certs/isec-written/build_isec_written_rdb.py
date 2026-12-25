import os
import json
import sqlite3
import sys

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(PROJECT_DIR, 'data')
os.makedirs(DATA_DIR, exist_ok=True)

sys.path.insert(0, os.path.join(PROJECT_DIR, '..', '..', 'scripts'))
from rdb_build_guard import ensure_no_question_loss  # noqa: E402

DB_PATH = os.path.join(DATA_DIR, 'isec_written_exam.db')
SQL_DUMP_PATH = os.path.join(DATA_DIR, 'schema_and_data.sql')
JSON_EXPORT_PATH = os.path.join(DATA_DIR, 'isec_written_rdb_export.json')

# 1. 시행 회차 및 트랙 메타데이터 (기출복원 3종 100문항 + 출제기준 모의 2종 50문항 = 150문항)
EXAM_ROUNDS = [
    (1, '2022년 제1회 필기 기출복원 (2022-03-13)', 2022, '2022-03-13', 'KISA/KCA', '공식 기출복원 · 시스템/네트워크/애플리케이션/암호/관리법규 전 과목 핵심'),
    (2, '2023~2024 필기 기출복원 선집 (1~5과목)', 2023, '2023-05-28', 'KCA', '기출복원 풀이 선집 · 커널/세마포어/HIDS·NIDS/xferlog/PGP/전자서명·CMVP'),
    (3, '2025년 필기 핵심기출 검증 선집', 2025, '2025-02-22', 'KCA', '최신 CBT 기출 검증 선집 · IPsec SA/트랜스포트·터널/Log4Shell/XSS·CSRF/SFTP·FTPS'),
    (4, '공식 출제기준·요약집 핵심 모의 1회', 2026, '2026-03-01', 'KCA 출제기준', 'Sticky Bit·하드링크·Event ID·DAI·SSRF·JWT·SameSite·AES-GCM·RSA·ECC·ISMS-P·PIA'),
    (5, '최신 개정법규·신기술 실전 모의 2회', 2026, '2026-09-01', 'KCA 출제기준', 'pam_faillock·Credential Guard·ZTA·WPA3 SAE·SOAR·XXE·BOLA·PQC·72h유출·24h신고·N2SF')
]

# 2. 공식 5대 필기 과목 (각 20문항 출제, 과목별 40점 미만 과락 / 전 과목 평균 60점 이상 합격)
CATEGORIES_DOMAIN = [
    (1, 'SYS_SEC', '1과목 시스템 보안', '운영체제·리눅스/UNIX·Windows 계정·권한·로그·메모리 보호기법·가상화 보안'),
    (2, 'NW_SEC', '2과목 네트워크 보안', 'TCP/IP·라우팅·스위치/무선랜·방화벽/IDS/IPS·VPN/IPsec·DDoS·제로트러스트'),
    (3, 'APP_SEC', '3과목 애플리케이션 보안', '웹·DB·API 취약점(SQLi/XSS/CSRF/SSRF/XXE/BOLA)·웹/FTP/메일/DNS 서버 보안'),
    (4, 'CRYPTO_GEN', '4과목 정보보안 일반', '대칭/비대칭/해시/전자서명/PKI/PQC·접근통제 모델·인증(Kerberos)·디지털 포렌식'),
    (5, 'LAW_MGMT', '5과목 정보보안 관리 및 법규', '개인정보보호법(72h)·정보통신망법(24h)·기반보호법·ISMS-P·위험관리·CSAP/N2SF')
]

# 3. 총 150문항 (과목별 정확히 30문항 균형 배분, 4지선다 CBT)
RAW_QUESTIONS = [
    {
        "round_id": 1,
        "question_no": 1,
        "domain_id": 1,
        "title": "버퍼오버플로우 공격을 완화할 수 있는 방법으로 스택과 힙 영역에 쉘코드 등을 실행하지…",
        "question_text": "버퍼오버플로우 공격을 완화할 수 있는 방법으로 스택과 힙 영역에 쉘코드 등을 실행하지 못하도록 하는 메모리 보호기법에 해당하는 것은?",
        "code_or_log": "",
        "choices": [
            "ASLR",
            "DEP/NX bit",
            "Format String",
            "Stack Canary"
        ],
        "answer_index": 1,
        "explanation": "* DEP (Data Execution Prevention) - 마이크로소프트 윈도우 운영체제에 포한된 보안기능이고, 악의적인 코드가 실행되는 것을 방지하기 위해 메모리를 추가로 확인하는 하드웨어 및 소프트웨어 기술 - DEP의 두 가지 모드 > 하드웨어 DEP : 메모리에 명시적으로 실행 코드가 포함되어 있는 경우를 제외하고, 프로세스의 모든 메모리 위치에서 실행할 수 없도록 표시 > 소프트웨어 DEP : CPU가 하드웨어 DEP를 지원하지 않는 경우 사용 * NX-Bit ( NX bit, Never eXecute bit, 실행 방지 비트 ) - 프로세스 명령어나 코드 또는 데이터 저장을 위한 메모리 영역을 따로 분리하는 CPU의 기술 - NX 특성으로 지정된 모든 메모리 구역은 데이터 저장을 위해서만",
        "keywords": "2022 기출복원, 시스템보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 2,
        "domain_id": 1,
        "title": "도구의 기능과 도구명이 짝지어진 것 중 틀린 것은",
        "question_text": "도구의 기능과 도구명이 짝지어진 것 중 틀린 것은?",
        "code_or_log": "",
        "choices": [
            "운영체제별 로그 변조 탐지도구 - Chklastlog",
            "운영체제별 감사로그 관리도구 - Natas",
            "취약점 진단도구 - SATAN",
            "접근통제관련 로깅 도구 – Syslogd"
        ],
        "answer_index": 1,
        "explanation": "정답은 2번('운영체제별 감사로그 관리도구 - Natas')입니다. Natas - 웹해킹 사이트",
        "keywords": "2022 기출복원, 시스템보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 3,
        "domain_id": 1,
        "title": "윈도우(Windows)의 Administrators 그룹에 대한 설명으로 틀린 것은",
        "question_text": "다음 윈도우(Windows)의 Administrators 그룹에 대한 설명으로 틀린 것은?",
        "code_or_log": "",
        "choices": [
            "대표적인 관리자 그룹으로 윈도우 시스템의 모든 권한을 가지고 있다.",
            "사용자 계정을 만들거나 없앨 수 있다.",
            "윈도우가 사용 가능한 모든 자원에 대한 권한을 설정할 수 있다.",
            "해당 컴퓨터 밖의 네트워크에서도 일반 사용자보다 특별한 권한을 행사할 수 있다."
        ],
        "answer_index": 3,
        "explanation": "Administrators 그룹은 해당 로컬 시스템 내부의 모든 자원·계정·정책 관리 권한을 보유하지만, 별도의 도메인/Active Directory 권한이 없는 한 컴퓨터 외부 네트워크의 다른 시스템에서는 일반 사용자와 다를 바 없는 권한을 가집니다.",
        "keywords": "2022 기출복원, 시스템보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 4,
        "domain_id": 1,
        "title": "사용자 PC가 언제 부팅되었는지를 확인하기 위해 입력해야 하는 명령어는",
        "question_text": "사용자 PC가 언제 부팅되었는지를 확인하기 위해 입력해야 하는 명령어는?",
        "code_or_log": "",
        "choices": [
            "net statistics workstation",
            "net computer boot time",
            "net reboot time",
            "net time boot"
        ],
        "answer_index": 0,
        "explanation": "2,3,4번은 존재하지 않는 명령어임. 아마도 문항에 부가적인 설명이 더 있었지 않았을까 함.",
        "keywords": "2022 기출복원, 시스템보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 5,
        "domain_id": 1,
        "title": "리눅스 proc 파일 시스템에서 ASLR(Address Space Layout Ran…",
        "question_text": "리눅스 proc 파일 시스템에서 ASLR(Address Space Layout Randomization) 설정값을 확인할 수 있는 파일은 무엇인가?",
        "code_or_log": "",
        "choices": [
            "/proc/sys/kernel/randomize_va_space",
            "/proc/sys/kernel/watchdog",
            "/proc/sys/kernel/panic",
            "/proc/sys/kernel/random"
        ],
        "answer_index": 0,
        "explanation": "cat /proc/sys/kernel/randomize_va_space 실행하면 출력값은 다음과 같음 0: ASLR이 비활성화되어 있음 (Disabled) 1: ASLR이 활성화되어 있음 (Enabled) 2: ASLR이 라이브러리, 스택, mmap(2)의 실행 파일의 영역에만 적용되어 있음 (Partially Enabled)",
        "keywords": "2022 기출복원, 시스템보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 6,
        "domain_id": 1,
        "title": "무결성(Integrity) 검사를 위한 도구가 아닌 것은",
        "question_text": "다음 중 무결성(Integrity) 검사를 위한 도구가 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "tripwire",
            "Fcheck",
            "Samhain",
            "prstat"
        ],
        "answer_index": 3,
        "explanation": "시스템의 성능 측정: vmstat / prstat 널리 사용되는 무결성 검사 도구 Tripwire: 파일 시스템 및 시스템 구성의 무결성 검사, 변경사항을 감지. AIDE (Advanced Intrusion Detection Environment): 파일 및 시스템 구성의 무결성을 검사하는 오픈 소스 도구로, Tripwire와 유사한 기능을 제공. OSSEC (Open Source Security): 호스트 기반 침입 감지 시스템으로, 파일 시스템 무결성 검사 기능을 포함하여 네트워크와 호스트에서의 다양한 보안 이벤트를 모니터링. Samhain: 호스트 기반 침입 감지 시스템(HIDS) 중 하나. 파일 시스템의 무결성 검사, 로그 파일 모니터링, 시스템 로그",
        "keywords": "2022 기출복원, 시스템보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 7,
        "domain_id": 1,
        "title": "웹 쿠키(Cookies)에 대한 설명 중 올바른 것은",
        "question_text": "웹 쿠키(Cookies)에 대한 설명 중 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "쿠키는 서버가 아닌 클라이언트에 저장된다.",
            "쿠키는 웹 서버에 저장되므로 클라이언트에서 제어할 수 없다.",
            "쿠키는 실행가능한 파일로 바이러스로 동작할 수 있다.",
            "쿠키는 강력한 인증 기능을 제공한다."
        ],
        "answer_index": 0,
        "explanation": "HTTP 쿠키는 웹 서버의 Set-Cookie 헤더에 의해 클라이언트(웹 브라우저)에 저장되는 상태 정보 파일입니다. 서버가 아닌 클라이언트에 저장되므로 변조 위험이 있어 민감정보 직접 저장을 피하고 HttpOnly·Secure 속성을 부여해야 합니다.",
        "keywords": "2022 기출복원, 시스템보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 8,
        "domain_id": 1,
        "title": "Syslog와 같은 시스템 로그를 주기적으로 스캔하여 어떠한 행위가 발생했는지를 분석…",
        "question_text": "Syslog와 같은 시스템 로그를 주기적으로 스캔하여 어떠한 행위가 발생했는지를 분석하는 시스템 로깅 도구는?",
        "code_or_log": "",
        "choices": [
            "Nikto",
            "X-scan",
            "N-stealth",
            "Swatch(Simple WATCHer)"
        ],
        "answer_index": 3,
        "explanation": "시스템 로그를 주기적으로 스캔하여 행위를 분석하는 시스템 로깅 도구로 가장 적합한 옵션은 Swatch(Simple WATCHer)입니다. Nikto는 웹 서버 취약점 스캐너로서, 웹 애플리케이션 취약점을 검사하는 도구입니다. 시스템 로그 분석에 직접적으로 사용되지는 않습니다. X-scan은 네트워크 취약점 스캐너로, 시스템 로그 분석에 사용되지 않는 도구입니다. 주로 네트워크 보안 취약점을 검사하는 데에 사용됩니다. N-stealth은 네트워크 보안 취약점 스캐너로, 시스템 로그 분석에 사용되지 않습니다. 네트워크 환경에서 보안 취약점을 검사하는 도구로 사용됩니다. Swatch는 로그 파일을 모니터링하고 정의된 규칙에 따라 이벤트를 감지하는 간단한 시스템 로깅 도구입니다. 주로 시스템 로그 파일을 실시간으로",
        "keywords": "2022 기출복원, 시스템보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 9,
        "domain_id": 1,
        "title": "트로이목마 프로그램인 루트킷에 대한 설명으로 가장 부적절한 것은",
        "question_text": "다음 중 트로이목마 프로그램인 루트킷에 대한 설명으로 가장 부적절한 것은?",
        "code_or_log": "",
        "choices": [
            "루트킷의 목적은 자신과 다른 소프트웨어를 보이지 않게 숨기고 사용자가 공격자의 소프트웨어를 인지하고 제거할 가능성을 피한다.",
            "윈도우용 루트킷에는 FU-Rootkit, Hxdef100, NTRRootkit 등이 있다.",
            "리눅스용 루트킷에는 Suckit, lrk4, lrk5, adore 등이 있다.",
            "자기 복제를 하여 다른 컴퓨터에 루트킷을 설치함으로써 그 피해가 커질 수 있다."
        ],
        "answer_index": 3,
        "explanation": "루트킷 : 악성코드의 존재나 해킹의 흔적을 감추고자 공격자가 사용, 재침입을 위한 백도어 - 자기 복제는 웜 또는 바이러스에 관한 사항임",
        "keywords": "2022 기출복원, 시스템보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 10,
        "domain_id": 1,
        "title": "소유권 없는 파일을 찾는 명령어 및 옵션이 아닌 것은",
        "question_text": "소유권 없는 파일을 찾는 명령어 및 옵션이 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "find / -ls 2 > /dev/null",
            "find / \\( -nouser –o –nogroup \\) -xdev –exec ls –al{} \\; 2> /dev/null",
            "find / -nouser -print",
            "find / -nogroup –print"
        ],
        "answer_index": 0,
        "explanation": "find 명령에서 숫자 2는 표준에러로 find 명령이 디렉터리를 검색할 때 에러가 발생하여 화면에 불필요한 데이터가 출력된다. 따라서 에러는 /dev/null (휴지통) 에 버리라는 의미이다.",
        "keywords": "2022 기출복원, 시스템보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 11,
        "domain_id": 1,
        "title": "은폐형 바이러스에 대한 설명으로 가장 적합한 것은",
        "question_text": "다음 중 은폐형 바이러스에 대한 설명으로 가장 적합한 것은?",
        "code_or_log": "",
        "choices": [
            "파일이 감염될 경우 그 파일의 내용을 확인할 수 없다.",
            "감염된 파일의 길이가 증가하지 않은 것처럼 보이게 하고, 감염전의 내용을 보여주어 바이러스가 없는 것처럼 백신과 사용자를 속인다.",
            "바이러스 분석가에게 분석을 어렵게 하고 백신 개발을 지연시키도록 여러 단계의 기법을 사용한다.",
            "백신으로 진단이 어렵도록 바이러스 프로그램의 일부 또는 전체를 암호화한다."
        ],
        "answer_index": 1,
        "explanation": "은폐형(Stealth) 바이러스는 인터럽트 벡터나 시스템 호출을 후킹하여 감염 파일의 크기가 증가하지 않은 것처럼 위장하고, 백신이나 사용자가 파일을 열람할 때 감염 이전의 정상 내용을 보여주는 기법입니다.",
        "keywords": "2022 기출복원, 시스템보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 12,
        "domain_id": 2,
        "title": "VPN에 대한 설명으로 가장 옳지 않은 것은",
        "question_text": "다음 중 VPN에 대한 설명으로 가장 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "SSL VPN은 웹브라우저만 있으면 언제 어디서나 사용이 가능하다.",
            "IPsec VPN은 네트워크 계층에서 안전하게 정보를 전송하는 방법이다.",
            "IPsec VPN은 운영방식에 따라 트랜스포트 모드만 지원하고 암호화 여부에 따라 ESP, AH 프로토콜을 사용한다.",
            "기본적으로 SSL VPN과 IPsec VPN은 데이터의 기밀성과 무결성은 동일하며, 단지 데이터의 암호화 구현 방식에 차이가 있다."
        ],
        "answer_index": 2,
        "explanation": "2. IPsec VPN은 운영방식에 따라 트랜스포트 모드만 지원하고 암호화 여부에 따라 ESP, AH 프로토콜을 사용한다. 이 설명이 가장 옳지 않습니다. IPsec VPN은 트랜스포트 모드와 터널 모드 두 가지 모드를 지원할 수 있습니다. 또한 암호화 여부에 따라 ESP (Encapsulating Security Payload)와 AH (Authentication Header) 프로토콜 중 하나를 선택할 수 있습니다. 따라서 IPsec VPN은 트랜스포트 모드와 터널 모드를 모두 지원하며, 암호화 여부에 따라 프로토콜을 선택할 수 있습니다.",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 13,
        "domain_id": 2,
        "title": "스크린드 서브넷 구조에 대한 설명으로 가장 옳지 않은 것은",
        "question_text": "다음 스크린드 서브넷 구조에 대한 설명으로 가장 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "외부 인터넷 환경에서 접속이 되어야 한다.",
            "스크리닝 라우터 사이에 듀얼 홈드 게이트웨이가 위치하는 구조이다.",
            "다른 방화벽에 비해 설치 및 관리가 쉽다.",
            "서비스 속도가 낮다."
        ],
        "answer_index": 2,
        "explanation": "스크린드 서브넷 구조 (Screened Subnet Architecture) 스크리닝 라우터 + 듀얼 홈드 호스트 구조 + 스크리닝 라우터 (3중 방어 체계) 외부 네트워크와 네트워크 사이에 DMZ(Demilitarized Zone)라는 서브넷을 운영하는 방식 외부에서 접속할 수 있어야 하며 보호되어야 할 시스템은 주로 DMZ 네트워크에 배치(메일서버, 웹서버) [외부]-[라우터]-[배스천호스트]-[라우터]-[내부] -장점 : DMZ와 같은 보안층을 가지고 있어 매우 안전 다른 방화벽에 있는 모든 장점을 포함, 융통성 또한 뛰어남 -단점 : 서비스 속도가 낮음 다른 방화벽에 비해 설치/관리가 어렵고 구축비용 높음",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 14,
        "domain_id": 2,
        "title": "Window 계열의 시스템에 대한 포트 스캐닝을 할 수 없는 것은",
        "question_text": "다음 중 Window 계열의 시스템에 대한 포트 스캐닝을 할 수 없는 것은?",
        "code_or_log": "",
        "choices": [
            "TCP SYN Scan",
            "TCP FIN Scan",
            "TCP Connect Scan",
            "UDP Scan"
        ],
        "answer_index": 1,
        "explanation": "TCP FIN, Xmas Tree, NULL scan 이 세가지 scan기법은 Stealth scan이라고 불리기도 하며 UNIX 계열 시스템에 대해서만 사용 할 수 있다. 만약, TCP FIN, Xmas Tree, NULL scan으로 scanning을 하여 결과가 없다면 해당 시스템은 Windows 계열의 시스템이라고 판단할 수 있다. 출천 : 안랩",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 15,
        "domain_id": 2,
        "title": "바이러스 및 공격으로부터 IoT(Internet of Thing) 기기를 보호할 수…",
        "question_text": "바이러스 및 공격으로부터 IoT(Internet of Thing) 기기를 보호할 수 있는 접근제어, 기기 인증, 통신 암호화, 가용성 등과 같은 보안 요구 사항을 알기 쉽게 나타내도록 IoT용 SoA(Service oriented Architecture)는 4계층으로 구성된다. 다음 중 IoT용 SoA 4 계층에 포함되지 않는 것은 어떤 계층인가?",
        "code_or_log": "",
        "choices": [
            "센싱 계층",
            "네트워크 계층",
            "트랜스포트 계층",
            "서비스 계층"
        ],
        "answer_index": 2,
        "explanation": "SoA계층 : 감지, 네트워크, 서비스, 인터페이스 계층",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 16,
        "domain_id": 2,
        "title": "네트워크에서 큰 크기의 파일을 전송할 때, 정상적인 경우에 전송가능한 최대 사이즈로…",
        "question_text": "네트워크에서 큰 크기의 파일을 전송할 때, 정상적인 경우에 전송가능한 최대 사이즈로 조각화 되어 전송되며, 이때 Fragment Number를 붙여 수신측에서 재조합을 하게 된다. Fragmentation Offset을 위조하여 중복하게 하거나 공간을 두어 재조합을 방해하는 공격은 OSI 7계층 중 어느 계층에서 발생하는 것인가?",
        "code_or_log": "",
        "choices": [
            "OSI 2 계층",
            "OSI 3 계층",
            "OSI 4 계층",
            "OSI 5 계층"
        ],
        "answer_index": 1,
        "explanation": "Tear Drop : Fragmentation Offset을 위조하여 중복하게 하거나 공간을 두어 재조합을 방해하는 공격 해당 공격은 3계층(Network Layer)공격 기법으로 PoD(Ping of Death) Smurf Attack Land Attack 등의 공격이 추가로 존재한다",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 17,
        "domain_id": 2,
        "title": "사용자마다 계정 및 패스워드를 설정하고 원격에서 텔넷으로 라우터에 접속할 때, 계정…",
        "question_text": "사용자마다 계정 및 패스워드를 설정하고 원격에서 텔넷으로 라우터에 접속할 때, 계정 및 패스워드를 이용하여 로그인할 수 있도록 설정한 것은 무엇인가?",
        "code_or_log": "",
        "choices": [
            "Router(config)#username XXXX password XXXX Router(config)#line vty 0 4 Router(config-line)#login local",
            "Router#username XXXX password XXXX Router(config)#line vty 0 4 Router(config-line)#login local",
            "Router(config)#line vty 0 Router(config-if)#username XXXX password XXXX Router(config-line)#login local",
            "Router#username XXXX Router(config)#password XXXX Router(config)#line vty 0 4 Router(config-line)#login local"
        ],
        "answer_index": 0,
        "explanation": "Cisco IOS 라우터에서 텔넷/SSH 로컬 사용자 인증 계정을 등록할 때는 전역 설정 모드 `Router(config)#`에서 `username <사용자명> password <비밀번호>`(또는 `secret`) 명령어를 사용합니다.",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 18,
        "domain_id": 2,
        "title": "OSI 7 계층의 데이터 링크 계층과 관련성이 가장 적은 것은",
        "question_text": "다음 중 OSI 7 계층의 데이터 링크 계층과 관련성이 가장 적은 것은?",
        "code_or_log": "",
        "choices": [
            "통신 경로상의 지점간(Link-to-Link)의 오류 없는 데이터 전송",
            "멀티포인트 회선제어 기능",
            "데이터 압축 및 암호화",
            "정지-대기 흐름제어 기법"
        ],
        "answer_index": 2,
        "explanation": "데이터 압축 및 암호와는 표현계층(6계층)에서 함",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 19,
        "domain_id": 2,
        "title": "Snort에서 Rule에 대한 정보제공을 위해 사용되며, 탐지에 영향이 없는 옵션의…",
        "question_text": "Snort에서 Rule에 대한 정보제공을 위해 사용되며, 탐지에 영향이 없는 옵션의 명령어 형식은?",
        "code_or_log": "",
        "choices": [
            "msg",
            "rawbytes",
            "drop",
            "reject"
        ],
        "answer_index": 0,
        "explanation": "msg: 지정한 검사에 일치할 경우 보여줄(로깅) 메시지. 메시지 로깅시 이벤트명을 뜻한다.",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 20,
        "domain_id": 2,
        "title": "자신의 컴퓨터가 인터넷을 통해 목적지를 찾아가면서 구간의 게이트웨이 정보나 걸리는 시…",
        "question_text": "자신의 컴퓨터가 인터넷을 통해 목적지를 찾아가면서 구간의 게이트웨이 정보나 걸리는 시간 등을 표시해 줌으로써 인터넷 경로상의 네트워크 경로를 파악할 수 있게 하는 명령어는?",
        "code_or_log": "",
        "choices": [
            "Tcpdump",
            "Ping",
            "Traceroute(Tracert)",
            "Netstat"
        ],
        "answer_index": 2,
        "explanation": "정답은 3번('Traceroute(Tracert)')입니다. ",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 21,
        "domain_id": 2,
        "title": "세션 하이재킹(Session Hijacking)에 대한 설명으로 가장 옳지 않은 것은",
        "question_text": "다음 중 세션 하이재킹(Session Hijacking)에 대한 설명으로 가장 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "클라이언트와 서버 간의 통신을 관찰할 수 있을 뿐만 아니라 신뢰(trust)를 이용한 세션은 물론 Telent, FTP 등 TCP를 이용한 거의 모든 세션의 탈취가 가능하다.",
            "인증에 대한 문제점을 해결하기 위해 도입된 일회용 패스워드(OTP), Token Based authentication, Kerberos(토큰 기반 인증)을 이용한 세션의 탈취도 가능하다.",
            "서버와 클라이언트가 TCP를 이용해서 통신을 하고 있을 때 RST 패킷을 보내 일시적으로 TCP 세션을 끊고, 시퀀스 넘버를 새로 생성하여 세션을 빼앗고 인증을 회피한다.",
            "실제 DNS 서버보다도 빨리 공격 대상에게 DNS 응답(response) 패킷을 보내 공격 대상이 잘못된 IP 주소로 이름 해석을 하도록 하여 잘못된 웹 접속을 유도하는 공격이다."
        ],
        "answer_index": 3,
        "explanation": "시스템에 접근할 적법한 사용자 아이디와 패스워드를 모를 경우 공격 대상이 이미 시스템에 접속되어 세션이 연결되어 있는 상태를 가로채기 하는 공격으로 아이디와 패스워드를 몰라도 시스템에 접근하여 자원이나 데이터를 사용할 수 있는 공격이다. 4. 실제 DNS 서버보다 빨리 DNS 응답을 보내 공격 대상이 잘못된 IP 주소로 접속하게 하는 공격으로, 이는 세션 하이재킹이 아닌 DNS 스푸핑에 대한 설명이다.",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 22,
        "domain_id": 2,
        "title": "무선랜 보안에 대한 설명으로 가장 옳지 않은 것은",
        "question_text": "무선랜 보안에 대한 설명으로 가장 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "Open System 인증방식은 어떤 무선 단말이라도 AP를 경유하여 인터넷에 접속하도록 허용하는 방식을 의미하여, 실질적인 인증을 하지 않고 무선 단말과 AP간 전달되는 데이터가 평문 형태로 전달된다.",
            "Shared Key(SK) 인증방식은 무선 단말 사용자가 AP에 설정된 키와 동일한 키를 입력하는 경우 AP를 경유하여 인터넷에 접속을 허용한다.",
            "무선 단말과 AP간 전달되는 데이터를 암호화하는 경우 WEP 암호 방식이 이용될 수 있으며, 이 방식은 AES 대칭키 암호 알고리즘을 이용하여 매우 높은 강도의 비밀성을 제공한다.",
            "RSN(Robust Security Network)에서는 WPA-Personal과 WPA-Enterprise 모드가 있는데, WPA-Personal 모드에서는 미리 설정된 비밀키를 이용하는 반면 WPA-Enterprise 모드에서는 RADIUS 서버를 이용한다."
        ],
        "answer_index": 2,
        "explanation": "WEP 암호화 방식은 기본적으로 RC4 암호화 알고리즘을 사용한다. 64 Bit 암호화 키를 사용하는 방식의 40 Bit WEP와, 128 Bit 암호화 키를 사용하는 방식인 104 Bit WEP2 방식이 있다.",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 23,
        "domain_id": 2,
        "title": "클라우드 컴퓨팅 보안에 대한 설명으로 가장 옳지 않은 것은",
        "question_text": "클라우드 컴퓨팅 보안에 대한 설명으로 가장 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "가상화 시스템의 취약점을 상속한다.",
            "정보 위탁에 따른 정보 유출의 가능성이 있다.",
            "집중화로 보안 적용이 용이하다.",
            "자원 공유 및 집중화에 따른 서비스 장애가 발생할 수 있다."
        ],
        "answer_index": 2,
        "explanation": "정답은 3번('집중화로 보안 적용이 용이하다.')입니다. ",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 24,
        "domain_id": 2,
        "title": "RIP(Routing Information Protocol)는 Distance Vec…",
        "question_text": "RIP(Routing Information Protocol)는 Distance Vector 라우팅 알고리즘을 사용하고 매 30초마다 모든 전체 라우팅 테이블을 Active Interface로 전송한다. 원격 네트워크에서 RIP에 의해 사용되는 최적의 경로 결정 방법은 무엇인가?",
        "code_or_log": "",
        "choices": [
            "HoP count",
            "Routed information",
            "TTL(Time To Live)",
            "Link length"
        ],
        "answer_index": 0,
        "explanation": "RIP(Routing Information Protocol)는 거리 벡터(Distance Vector) 기반 IGP 라우팅 프로토콜로, 목적지까지의 거리를 라우터 통과 개수인 Hop Count(최대 15홉, 16홉은 도달 불가)로 측정합니다.",
        "keywords": "2022 기출복원, 네트워크보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 25,
        "domain_id": 3,
        "title": "클라이언트(웹 브라우저)와 서버(웹 서버)간에 개인정보, 금융정보, 패스워드 등의 중…",
        "question_text": "클라이언트(웹 브라우저)와 서버(웹 서버)간에 개인정보, 금융정보, 패스워드 등의 중요정보를 안전하게 전송하기 위해 사용되는 암호 채널은?",
        "code_or_log": "",
        "choices": [
            "S/MIME",
            "PGP",
            "SSH",
            "SSL"
        ],
        "answer_index": 3,
        "explanation": "정답은 4번('SSL')입니다. ",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 26,
        "domain_id": 3,
        "title": "ebXML의 구성요소가 아닌 것은",
        "question_text": "ebXML의 구성요소가 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "비즈니스 프로세스",
            "EDI 문서",
            "핵심컴포넌트",
            "전송, 교환 및 패키징"
        ],
        "answer_index": 1,
        "explanation": "ebxml 구성요소 : 비즈니스 프로세스, 핵심 컴포넌트, 등록저장소, 거래당사자, 전송, 교환 및 패키징",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 27,
        "domain_id": 3,
        "title": "리버스도메인에 대한 설명이 잘못된 것은",
        "question_text": "다음 중 리버스도메인에 대한 설명이 잘못된 것은?",
        "code_or_log": "",
        "choices": [
            "도메인이름을 IP주소로 변환하기 위해 네임서버에 설정하는 특수 도메인이다.",
            "IP주소를 도메인 이름으로 변환하기 위해 네임서버에 설정하는 특수 도메인이다.",
            "“역질의”라고도 한다.",
            "IP주소에 해당하는 숫자와 특수 문자열 in-addr.arpa로 구성되어 있다."
        ],
        "answer_index": 0,
        "explanation": "리버스도메인이란? 리버스도메인은 IP주소를 도메인 이름으로 변환하기 위해 네임서버에 설정하는 특수 도메인입니다. 리버스도메인을 네임서버에 등록해 놓으면 IP주소에 대응하는 도메인 이름(kr, com 등의 최상위 도메인을 포함한 도메인 이름)을 조회할 수 있습니다. 진흥원 202.30.50.51에 해당하는 리버스도메인을 네임서버에 설정하였으며, 이에 따라 누구든지 202.30.50.51에 대해 네임서버에 질의하면 mail.nic.or.kr이라는 도메인 이름을 얻을 수 있습니다. 이와 같이 IP주소를 이용하여 도메인 이름을 조회하는 것을 역질의라고 합니다.",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 28,
        "domain_id": 3,
        "title": "SSL(Secure Socket Layter) 프로토콜에 대한 설명으로 잘못된 것은",
        "question_text": "다음 중 SSL(Secure Socket Layter) 프로토콜에 대한 설명으로 잘못된 것은?",
        "code_or_log": "",
        "choices": [
            "웹 서버와 브라우저간의 안전한 통신을 위해 넷스케이프사에 의해 개발되었다.",
            "세션계층에서 적용되며, 응용계층의 FTP, TELNET, HTTP 등의 프로토콜의 안전성 보장을 위해 사용된다.",
            "SSL 프로토콜은 TCP/IP상의 444/tcp 포트만을 사용하여야 한다.",
            "SSL을 사용하기 위해서는 우리가 흔히 사용하는 URL 표기 방식인 “http://*” 대신에 “https://*”을 사용해야 한다."
        ],
        "answer_index": 2,
        "explanation": "SSL 프로토콜은 443 포트를 사용한다.",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 29,
        "domain_id": 3,
        "title": "디지털 증거의 특성을 설명한 것으로 가장 적절하지 않은 것은",
        "question_text": "디지털 증거의 특성을 설명한 것으로 가장 적절하지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "내용 자체가 변하지 않는 한 어느 매체에 저장되어도 동일하다.",
            "간단한 조작만으로 정보를 변경하거나 삭제할 수 있다.",
            "컴퓨터 디스크에 항상 안전하게 보관할 수 있다.",
            "대량의 정보가 저장 매체에 저장되고 대량으로 유통될 수 있다."
        ],
        "answer_index": 2,
        "explanation": "디지털 증거는 비가시성·변조 용이성·휘발성·대량 복제성을 가지므로 일반 컴퓨터 디스크에 그대로 방치해도 안전하게 보존되지 않습니다. 쓰기 방지(Write Blocker), 해시값 검증, 연계 보관성(Chain of Custody) 절차가 필수입니다.",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 30,
        "domain_id": 3,
        "title": "암호화 구현에 대한 설명으로 잘못된 것은",
        "question_text": "다음 암호화 구현에 대한 설명으로 잘못된 것은?",
        "code_or_log": "",
        "choices": [
            "대칭키 알고리즘 이용시에는 키 길이를 128비트 이상으로 사용하는 것이 안전하다.",
            "비대칭키 알고리즘 이용시에는 키 길이를 2,048비트 이상으로 사용하는 것이 안전하다.",
            "입력된 메시지는 취약한 AES(Advanced Encryption Standard) 대신 안전한 DES(Data Encryption Standard) 알고리즘으로 암호화한다.",
            "해쉬함수 사용시 Salt 값을 사용한다."
        ],
        "answer_index": 2,
        "explanation": "AES(Advanced Encryption Standard)는 DES의 키 길이 취약점을 대체하기 위해 NIST가 제정한 현행 표준 대칭키 블록 암호입니다. 사용이 제한된 취약 구버전 알고리즘은 DES(56비트) 등입니다.",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 31,
        "domain_id": 3,
        "title": "익명 FTP에 대한 보안 대책으로 틀린 것은",
        "question_text": "다음 중 익명 FTP에 대한 보안 대책으로 틀린 것은?",
        "code_or_log": "",
        "choices": [
            "익명의 사용자에게 쓰기권한을 부여하여 자유롭게 파일업로드 및 다운로드 하여 사용할 수 있게 한다.",
            "반드시 사용하지 않을 경우 서비스를 제거한다.",
            "핵심 디렉토리의 권한을 설정하여 접근하지 못하도록 설정한다.",
            "익명의 사용자가 접근하여 파일을 다운로드 할 수 있으므로 개인정보나 중요정보는 보이자 않도록 마스킹 처리한다."
        ],
        "answer_index": 0,
        "explanation": "정답은 1번('익명의 사용자에게 쓰기권한을 부여하여 자유롭게 파일업로드 및 다운로드 하여 사용할 수 있게 한다.')입니다. ",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 32,
        "domain_id": 3,
        "title": "SQL 인젝션(injection) 공격에 대한 설명으로 가장 적절하지 않은 것은",
        "question_text": "SQL 인젝션(injection) 공격에 대한 설명으로 가장 적절하지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "클라이언트의 입력 값을 조작하여 사용자 인증 절차를 우회하는 등의 SQL 문을 생성하여 서버의 DB를 공격하는 기법이다.",
            "준비된 명령문(prepared statement) 등을 이용하는 안전한 코딩 기법을 활용하여 SQL 인젝션 공격을 감소시킬 수 있다.",
            "SQL 인젝션 공격에 대응하는 방법으로는 클라이언트부터 전달된 입력값을 점검없이 SQL문으로 변환하지 않고 DBMS에서 처리될 수 있는 특수문자가 포함되어 있는지 검사하는 방법이 있다.",
            "SQL 인젝션 공격에 대응하는 방법으로 허용되지 않는 입력값에 대한 블랙리스트 방식으로 차단하는 방법을 사용하는 것이 화이트리스트 방식보다 높은 보안성을 제공한다."
        ],
        "answer_index": 3,
        "explanation": "화이트리스트: 특정 아이피 허용, 이외 아이피 차단(높은 보안성 제공, 가용성 안좋음) 블랙리스트: 특정 아이피 차단, 이외 아이피 허용(낮은 보안성 제공, 가용성 좋음)",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 33,
        "domain_id": 3,
        "title": "관리자 페이지 노출 취약점을 제거하기 위한 점검방법으로 가장 적절하지 않은 것은",
        "question_text": "다음 중 관리자 페이지 노출 취약점을 제거하기 위한 점검방법으로 가장 적절하지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "추측하기 쉬운 관리자 페이지 경로(/damin, /manager, /system 등) 접근을 시도하여 관리자 페이지가 노출되는지 확인한다.",
            "추측하기 쉬운 포트(7001, 8080, 8443, 8888 등) 접속을 시도하여 관리자 페이지가 노출되는지 확인한다.",
            "관리자 페이지 로그인 후 식별된 하위 페이지(/admin/main.asp, /admin/menu.html 등) URL을 새 세션에서 직접 입력하여 인증과정 없이 접근 가능한지 확인한다.",
            "관리자 페이지 로그인 후 세션이 발행된 페이지의 리퀘스트를 취득하여 일정 시간이 지난 후에 재전송 시 정상 처리가 되는지 확인한다."
        ],
        "answer_index": 3,
        "explanation": "관리자 페이지 노출 취약점 점검은 추측 가능한 관리자 URL(/admin 등) 노출, 관리 포트(8080/8443 등) 개방, 인증 없이 하위 관리 페이지 직접 접근 가능 여부를 점검하는 것이며, 정상 로그인 세션 기반의 단순 재전송 지연 확인과는 다릅니다.",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 34,
        "domain_id": 3,
        "title": "전자 입찰 시 필요한 보안 요구사항과 거리가 먼 것은",
        "question_text": "전자 입찰 시 필요한 보안 요구사항과 거리가 먼 것은?",
        "code_or_log": "",
        "choices": [
            "비밀성",
            "공평성",
            "무결성",
            "동시성"
        ],
        "answer_index": 3,
        "explanation": "전자입찰 시스템은 입찰 마감 전 입찰가 비밀 보장(기밀성), 위·변조 방지(무결성), 모든 참여자의 공정한 조건 보장(공평성), 부인방지를 핵심 보안 요구사항으로 하며 동시성은 요구사항에 해당하지 않습니다.",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 35,
        "domain_id": 3,
        "title": "FTP 서버의 Bounce Attack에 대해 바르게 설명한 것은",
        "question_text": "다음 중 FTP 서버의 Bounce Attack에 대해 바르게 설명한 것은?",
        "code_or_log": "",
        "choices": [
            "분산 반사 서비스 거부 공격(DRDoS)으로 악용할 수 있다.",
            "접근이 FTP의 PORT command를 악용하여 외부에서 직접 접근 불가능한 내부망 컴퓨터상의 포트에 FTP 서버를 통해 접근할 수 있다.",
            "login id를 입력 후 다음 응답 코드를 줄 때까지의 반응 속도 차이를 이용하여 실제 계정이 존재하는지 여부를 추측할 수 있다.",
            "active, passive 모드를 임의로 변경할 수 있다."
        ],
        "answer_index": 1,
        "explanation": "FTP Bounce Attack은 FTP Active 모드의 PORT 명령 인자에 클라이언트 IP가 아닌 제3의 피해자 IP/포트를 입력해, FTP 서버가 대리 포트 스캔이나 내부 우회 접속을 수행하도록 악용하는 기법입니다.",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 36,
        "domain_id": 3,
        "title": "DNS 서버가 알고 있는 모든 유형의 레코드를 리턴하고 DNS 관련 DoS(서비스 거…",
        "question_text": "DNS 서버가 알고 있는 모든 유형의 레코드를 리턴하고 DNS 관련 DoS(서비스 거부) 공격에 많이 이용되는 질의 유형은?",
        "code_or_log": "",
        "choices": [
            "NS",
            "ANY",
            "A",
            "TXT"
        ],
        "answer_index": 1,
        "explanation": "DNS 서버가 알고 있는 모든 유형의 레코드를 반환하고, DNS 관련 DoS(서비스 거부) 공격에 많이 이용되는 질의 유형은 ANY입니다. 이는 ANY 질의가 모든 유형의 DNS 레코드를 반환하도록 요청하기 때문에, 공격자는 이를 이용해 서버의 자원을 소모시키고, 서비스 거부 상태를 유발할 수 있습니다.",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 37,
        "domain_id": 3,
        "title": "랜섬웨어(Rnasomware)에 대한 설명과 거리가 먼 것은",
        "question_text": "다음 중 랜섬웨어(Rnasomware)에 대한 설명과 거리가 먼 것은?",
        "code_or_log": "",
        "choices": [
            "컴퓨터나 스마트폰에 저장된 파일을 암호화한 뒤 복호화 키를 주는 대가로 돈을 요구하는 악성 프로그램이다.",
            "Browlock인 경우 수사 기관을 사칭한 뒤 허가받지 않은 사이트를 방문한 대가로 벌금을 지불하도록 유도하는 등의 피해가 발생한다.",
            "암호 시스템인 RSA 서명을 위조해 암호화한 통신을 가로채는 악성 프로그램이다.",
            "Cryptolocker인 경우 사용자의 파일에 강력한 암호화 알고리즘을 적용하여, 복호화 키에 대한 비용을 지불하지 않고는 파일 복구가 불가능하게 만드는 등의 피해가 발생한다."
        ],
        "answer_index": 2,
        "explanation": "랜섬웨어는 피해자 파일이나 부트 영역을 암호화·잠금하여 금전을 요구하는 악성코드입니다. RSA 서명을 위조해 암호화 통신을 가로채는 MITM(중간자 공격) 설명은 랜섬웨어와 거리가 멉니다.",
        "keywords": "2022 기출복원, 애플리케이션보안",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 38,
        "domain_id": 4,
        "title": "메시지 인증방식의 해시(HASH) 함수 사용 기법이 아닌 것은",
        "question_text": "다음 중 메시지 인증방식의 해시(HASH) 함수 사용 기법이 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "키 공유 해시함수 사용",
            "암호화된 해시함수 사용",
            "공개키 암호체계에서 송신자 개인키 해시함수 사용",
            "공개키 암호화된 해시함수 사용"
        ],
        "answer_index": 3,
        "explanation": "인증방식 해시 함수 : 대칭키 암호 기반의 메시지 인증",
        "keywords": "2022 기출복원, 정보보안일반",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 39,
        "domain_id": 4,
        "title": "KDC를 이용한 키 분배 방식에 대한 설명 중 옳지 않은 것은",
        "question_text": "KDC를 이용한 키 분배 방식에 대한 설명 중 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "사용자들은 사전에 KDC와 마스터 키를 공유해야 한다.",
            "사용자의 요청이 있는 경우, KDC는 일회용 세션키를 생성한다.",
            "사용자들 간에는 사전에 공유한 비밀정보가 필요하지 않다.",
            "KDC는 일회용 세션키를 사용자의 공개키로 암호화하여 전송한다."
        ],
        "answer_index": 3,
        "explanation": "사용자의 공개키가 아닌 수신자의 공개키로 암호화",
        "keywords": "2022 기출복원, 정보보안일반",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 40,
        "domain_id": 4,
        "title": "해시함수의 조건이 아닌 것은",
        "question_text": "다음 중 해시함수의 조건이 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "압축",
            "일방향",
            "생일공격",
            "충돌회피"
        ],
        "answer_index": 2,
        "explanation": "3번은 해시함수의 문제점을 이야기 하는것이다. 해시함수의 조건 빠른 계산 (Efficiency): 해시 값 계산이 빠르게 이루어져야 한다. 결정론적 특성 (Deterministic): 동일한 입력은 항상 동일한 해시 값을 반환해야 한다. 압축성 (Compression): 임의의 길이 입력을 고정된 길이의 해시 값으로 변환해야 한다. 일방향성 (Preimage Resistance): 해시 값에서 원래 입력을 찾기 어려워야 한다. 제2 역상 저항성 (Second Preimage Resistance): 동일한 해시 값을 가지는 다른 입력을 찾기 어려워야 한다. 충돌 회피 (Collision Resistance): 서로 다른 입력이 같은 해시 값을 가질 확률이 매우 낮아야 한다. 균등한 분포 (Uniform Di",
        "keywords": "2022 기출복원, 정보보안일반",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 41,
        "domain_id": 4,
        "title": "전자상거래에서 이중서명에 대한 설명으로 잘못된 것은",
        "question_text": "다음 중 전자상거래에서 이중서명에 대한 설명으로 잘못된 것은?",
        "code_or_log": "",
        "choices": [
            "카드결제에서 계좌정보나 구매물품 목록의 노출을 방지하는 효과가 있다.",
            "이중서명의 검증은 위변조 여부 확인일 뿐 사용자 인증은 포함되지 않는다.",
            "판매자가 결제정보를 위변조하는 것을 방지한다.",
            "이중서명에 대한 검증은 판매자가 수행한다."
        ],
        "answer_index": 1,
        "explanation": "2. 이중서명의 검증은 위변조 여부 확인일 뿐 사용자 인증은 포함되지 않는다. 이 설명이 잘못되었습니다. 이중서명은 단순히 위변조 여부 확인뿐만 아니라 사용자의 인증과 관련이 있습니다. 이중서명은 일반적으로 두 단계의 서명을 포함합니다. 첫 번째 단계는 데이터의 무결성을 보장하기 위한 서명이며, 두 번째 단계는 사용자 또는 발신자의 인증을 확인하는 서명입니다. 이중서명을 통해 위변조 방지와 함께 메시지의 출처를 검증할 수 있습니다. 나머지 설명은 이중서명에 대한 효과와 기능을 설명하는 데 정확한 내용을 담고 있습니다.",
        "keywords": "2022 기출복원, 정보보안일반",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 42,
        "domain_id": 4,
        "title": "Rabin 암호시스템에서 암호문의 제곱근을 구하여 복호화하면 평문 후보가 몇 개 나오…",
        "question_text": "Rabin 암호시스템에서 암호문의 제곱근을 구하여 복호화하면 평문 후보가 몇 개 나오는가?",
        "code_or_log": "",
        "choices": [
            "1",
            "2",
            "3",
            "4"
        ],
        "answer_index": 3,
        "explanation": "동등확률로 4개의 평문 후보가 나타난다.",
        "keywords": "2022 기출복원, 정보보안일반",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 43,
        "domain_id": 4,
        "title": "ACL(Acces Control List)에 대한 설명으로 옳지 않은 것은",
        "question_text": "다음 중 ACL(Acces Control List)에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "어떤 사용자들이 ACL 타켓에서 어떤 행위를 할 수 있는지 나타낸다.",
            "ACL은 관련된 객체에 대하여 접근 행렬에서 열의 내용을 반영한다.",
            "접근 권한의 취소가 쉽다.",
            "개시자 또는 개시자의 그룹이 다수일 때 편리하다."
        ],
        "answer_index": 3,
        "explanation": "3. 접근 권한의 취소가 쉽다. ACL (Access Control List)은 어떤 사용자나 그룹이 특정 리소스에 대한 접근 권한을 지정하는 목록 또는 규칙 집합입니다. ACL은 일반적으로 접근 권한을 부여하는 데 사용되며, 특정 사용자나 그룹에 대한 특정 권한을 허용하거나 거부합니다. 그러나 ACL을 사용해 접근 권한을 취소하려면 적절한 규칙을 수정하거나 삭제해야 합니다. 이는 다소 복잡한 과정이며, 실수로 잘못된 권한을 취소할 수 있습니다. 따라서 ACL을 사용한 접근 권한 취소가 쉽다고 할 수는 없으며, 주의가 필요한 작업입니다. 올바른 ACL 관리를 위해 적절한 프로세스와 주의가 필요하며, 실수를 방지하기 위해 신중한 수정 및 삭제가 필요합니다. ACL(Access Cont",
        "keywords": "2022 기출복원, 정보보안일반",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 44,
        "domain_id": 4,
        "title": "전자서명의 특징으로 볼 수 없는 것은",
        "question_text": "다음 중 전자서명의 특징으로 볼 수 없는 것은?",
        "code_or_log": "",
        "choices": [
            "위조불가",
            "부인불가",
            "데이터 불법유출 불가",
            "변경불가"
        ],
        "answer_index": 2,
        "explanation": "위조 불가성: 전자서명은 서명자의 고유한 정보와 연결되어 위조가 어렵습니다. 부인 방지: 서명자는 자신이 서명한 문서에 대해 부인할 수 없습니다. 무결성: 서명된 문서는 서명 후 변경될 수 없으며, 변경 시 서명이 무효화됩니다. 인증: 전자서명은 서명자의 신원을 확인하고 서명 사실을 증명합니다.",
        "keywords": "2022 기출복원, 정보보안일반",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 45,
        "domain_id": 4,
        "title": "해시(HASH)된 패스워드를 알아내기 위한 레인보우 테이블 공격을 방어하기 위해 암호…",
        "question_text": "해시(HASH)된 패스워드를 알아내기 위한 레인보우 테이블 공격을 방어하기 위해 암호에 추가된 임의의 값은 무엇인가?",
        "code_or_log": "",
        "choices": [
            "Hash",
            "Salt",
            "Extender",
            "Rebar"
        ],
        "answer_index": 1,
        "explanation": "레인보우 테이블(미리 계산해 둔 해시-평문 대응표) 공격을 방어하기 위해 비밀번호 해싱 시 사용자마다 고유한 임의 문자열을 덧붙여 동일 비밀번호도 서로 다른 해시값이 나오도록 하는 값을 솔트(Salt)라 합니다.",
        "keywords": "2022 기출복원, 정보보안일반",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 46,
        "domain_id": 4,
        "title": "AES-CCM 운영모드의 특징이 아닌 것은",
        "question_text": "다음 중 AES-CCM 운영모드의 특징이 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "암호화 블록의 크기가 128bit 이다.",
            "메시지 인증은 GHASH를 사용한다.",
            "패딩(Padding)이 불필요하다.",
            "인증 암호화 운영모드에 해당된다."
        ],
        "answer_index": 1,
        "explanation": "AES-GCM Mode -> GHASH를 사용 AES-CCM 모드에서는 메시지 인증에 CBC-MAC(Cipher Block Chaining Message Authentication Code)을 사용합니다.",
        "keywords": "2022 기출복원, 정보보안일반",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 47,
        "domain_id": 4,
        "title": "키 분배(Key Distriution) 프로토콜과 관련 없는 것은",
        "question_text": "다음 중 키 분배(Key Distriution) 프로토콜과 관련 없는 것은?",
        "code_or_log": "",
        "choices": [
            "키 분배 센터(KDC, Key Distriution Center)는 비밀키를 만들어서 대칭키 암호화 통신을 원하는 사람들에게 키를 나누어 주는 역할을 한다.",
            "키를 분배 받는 모든 사람은 키 분배 센터(KDC, Key Distriution Center)를 신뢰해야 한다.",
            "같은 키를 소유하는 관련된 사용자들은 관리기관(TA, Trusted Authority)을 제외하고는 정보가 누설되지 않도록 하여 비밀정보를 보호해야 한다.",
            "키 관리기관은 사내 사용자가 담당하는 역할에 근거하여 자원에 대한 접근을 관리한다."
        ],
        "answer_index": 3,
        "explanation": "정답은 4번('키 관리기관은 사내 사용자가 담당하는 역할에 근거하여 자원에 대한 접근을 관리한다.')입니다. 4번은 접근통제에 대한 내용이다.",
        "keywords": "2022 기출복원, 정보보안일반",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 48,
        "domain_id": 5,
        "title": "전기통신사업자와 전기통신사업자의 전기통신역무를 이용하여 정보를 제공하거나 정보의 제공…",
        "question_text": "다음 중 전기통신사업자와 전기통신사업자의 전기통신역무를 이용하여 정보를 제공하거나 정보의 제공을 매개하는 자로서, 정보보호 관리체계 인증을 의무적으로 받아야 할 대상이 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "집적정보통신시설 사업자",
            "정보통신서비스 부문 3개월간 일일평균 이용자수 100만명 이상인 사업자",
            "정보통신서비스 부문 100억원 이상인 사업자",
            "연간 매출액 또는 세입 등이 1,000억원 이상인 사업자"
        ],
        "answer_index": 3,
        "explanation": "1. 「전기통신사업법」제6조제1항에 따른 등록을 한 자로서 서울특별시 및 모든 광역시에서 정보통신망서비스를 제공하는 자 (ISP) 2. 「정보통신망법」제46조에 따른 집적정보통신시설 사업자 (IDC) 3. 연간 매출액 또는 세입이 1,500억원 이상인 자 중에서 다음에 해당되는 경우 「의료법」제3조의4에 따른 상급종합볍원(대형병원) 직전연도 12월 31일 기준으로 재학생 수가 1만명 이상인「고등교육법」제2조에 따른 학교 (대학교) 4. 정보통신서비스 부문 전년도(법인인 경우에는 전 사업연도를 말한다) 매출액이 100억원 이상인 자 5. 전년도 말 기준 직전 3개월간의 일일평균 이용자 수가 100만명 이상인 자",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 49,
        "domain_id": 5,
        "title": "정보보호 교육과 관련한 설명으로 잘못된 것은",
        "question_text": "다음 정보보호 교육과 관련한 설명으로 잘못된 것은?",
        "code_or_log": "",
        "choices": [
            "교육의 시기, 기간, 대상, 내용, 방법 등의 내용이 포함된 연간 정보보호 교육 계획을 수립하면서, 대상에는 정보보호 관리체계 범위 내 임직원을 포함시켜야 하고, 외부용역 인력은 제외해도 무방하다.",
            "교육에는 정보보호 및 정보보호 관리 체계 개요, 보안사고 사례, 내부 규정 및 절차, 법적 책임 등의 내용을 포함하고 일반 임직원, 책임자, IT 및 정보보호 담당자 등 각 직무별 전문성 제고에 적합한 교육내용 및 방법을 정하여야 한다.",
            "연 1회 이상 교육을 시행하고 정보보호 정책 및 절차의 중대한 변경, 조직 내외부 보안사고 발생, 관련 법규 변경 등의 사유가 발생할 경우 추가 교육을 수행해야 한다.",
            "교육 내용에는 구성원들이 무엇을 해야 하며, 어떻게 할 수 있는지에 대한 것을 포함해야 하며, 가장 기본적인 보안 단계의 실행에서부터 좀 더 고급의 전문화된 기술에 이르기까지 다양한 단계로 나누어 구성할 수 있다."
        ],
        "answer_index": 0,
        "explanation": "연간 정보보호 교육 계획 수립 시 조직 내부 임직원뿐 아니라 정보보호 관리체계 범위 내에서 업무를 수행하는 외부 용역·위탁 인력도 반드시 교육 대상에 포함해 연 1회 이상 교육을 시행해야 합니다.",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 50,
        "domain_id": 5,
        "title": "정보보호 대책 구현에 관한 설명으로 올바르지 않은 것은",
        "question_text": "다음 정보보호 대책 구현에 관한 설명으로 올바르지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "효율적인 대책선정을 위해서는 위험분석 결과를 고려하여야 한다.",
            "대책 선정에 있어 고려해야 할 중요한 요소 중 하나는 비용이다.",
            "대부분의 대책들이 복합적인 기능 즉 감지, 억제, 방어, 제한, 교정 등을 수행할 수 있기 때문에 복수의 기능을 만족시키는 대책을 선택하는 것이 비용측면에서 효율적이다.",
            "대책이 사용될 수 있는 영역은 물리적, 기술적 환경에 한정하여야 하며, 관리적 분야 즉 인적, 행정 분야 등에는 적용하지 않는다."
        ],
        "answer_index": 3,
        "explanation": "정보보호 대책은 방화벽·암호화 등 기술적 대책, 출입통제 등 물리적 대책뿐 아니라 정책·조직·교육·절차 등 관리적(인적·행정) 대책까지 모두 균형 있게 구현해야 합니다.",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 51,
        "domain_id": 5,
        "title": "정보보호 조직 구성원의 역할과 책임에 대한 설명으로 틀린 것은",
        "question_text": "정보보호 조직 구성원의 역할과 책임에 대한 설명으로 틀린 것은?",
        "code_or_log": "",
        "choices": [
            "최고 경영자 : 정보보호를 위한 총괄책임이 있다.",
            "데이터 관리자 : 정보자산에 대한 책임을 보유한 현업 관리자이다.",
            "프로세스 관리자 : 해당 정보 시스템에 대한 조직의 정보보호 정책에 따라 적절한 보안을 보증할 책임이 있다.",
            "사용자 : 조직의 정보보호 정책에 따라 수립된 절차를 준수할 책임이 있다."
        ],
        "answer_index": 1,
        "explanation": "최고 경영자 : 정보보호를 위한 총괄책임 정보시스템 정보보호 관리자 : 정책, 표준, 대책, 실무 절차를 설계, 구현, 관리, 조사할 책임이 있음 데이터 관리자 : 데이터의 정확성과 무결성을 유지 프로세스 관리자 : 정보보호 정책에 따라 적절한 보안을 보증할 책임이 있음 기술지원 인력 : 보안대책의 구현에 대해 조언할 책임 사용자 : 수립된 절차를 준수할 책임 정보시스템 감사자 : 독립적인 입장에서 관리자에게 보증할 책임이 있음",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 52,
        "domain_id": 5,
        "title": "개인정보처리자가 내부관리계획을 수립·시행할 때 반드시 포함되어야 하는 사항이 아닌 것은",
        "question_text": "다음 중 개인정보처리자가 내부관리계획을 수립·시행할 때 반드시 포함되어야 하는 사항이 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "개인정보보호책임자 지정에 관한 사항",
            "개인정보취급자 상/벌에 관한 사항",
            "개인정보 암호화 조치에 관한 사항",
            "개인정보처리시스템 접근통제에 관한 사항"
        ],
        "answer_index": 1,
        "explanation": "제4조(내부 관리계획의 수립ㆍ시행 및 점검) ① 개인정보처리자는 개인정보의 분실ㆍ도난ㆍ유출ㆍ위조ㆍ변조 또는 훼손되지 아니하도록 내부 의사결정 절차를 통하여 다음 각 호의 사항을 포함하는 내부 관리계획을 수립ㆍ시행하여야 한다. 다만, 1만명 미만의 정보주체에 관하여 개인정보를 처리하는 소상공인ㆍ개인ㆍ단체의 경우에는 생략할 수 있다. 1. 개인정보 보호 조직의 구성 및 운영에 관한 사항 2. 개인정보 보호책임자의 자격요건 및 지정에 관한 사항 3. 개인정보 보호책임자와 개인정보취급자의 역할 및 책임에 관한 사항 4. 개인정보취급자에 대한 관리ㆍ감독 및 교육에 관한 사항 5. 접근 권한의 관리에 관한 사항 6. 접근 통제에 관한 사항 7. 개인정보의 암호화 조치에 관한 사항 8. 접속기록 보관 및 점검에 관한 사",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 53,
        "domain_id": 5,
        "title": "정보통신기반보호위원회에 대한 설명으로 틀린 것은",
        "question_text": "다음 중 정보통신기반보호위원회에 대한 설명으로 틀린 것은?",
        "code_or_log": "",
        "choices": [
            "주요정보통신기반시설의 보호에 관한 사항을 심의하기 위하여 국무총리 소속하에 정보통신기반보호위원회를 구성한다.",
            "정보통신기반보호위원회 위원장은 국무총리가 되고, 위원회의 위원은 대통령령으로 정하는 중앙행정기관의 차관급 공무원과 위원장이 위촉하는 사람으로 한다.",
            "정보통신기반보호위원회의 효율적인 운영을 위하여 위원회에 공공분야와 민간분야를 각각 담당하는 실무위원회를 둔다.",
            "정보통신기반보호위원회의 위원은 위원장 1인을 포함한 25인 이내의 위원으로 구성한다."
        ],
        "answer_index": 1,
        "explanation": "정보통신기반보호위원회 위원장은 국무조정실장이 되고, 위원회의 위원은 대통령령으로 정하는 중앙행정기관의 차관급 공무원과 위원장이 위촉하는 사람으로 한다.",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 54,
        "domain_id": 5,
        "title": "개인정보 처리자가 정보주체에게 사유를 알리고 열람을 제한하거나 거절할 수 있는 경우로…",
        "question_text": "다음 중 개인정보 처리자가 정보주체에게 사유를 알리고 열람을 제한하거나 거절할 수 있는 경우로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "법률에 따라 열람이 금지되거나 제한되는 경우",
            "다른 사람의 생명, 신체를 해할 우려가 있거나 다른 사람의 재산과 그 밖의 이익을 부당하게 침해할 우려가 있는 경우",
            "공공기관의 개인정보를 처리하지 아니하면 다른 법률에서 정하는 소관 업무를 수행할 수 없는 경우",
            "공공기관의 학력 및 채용에 관한 시험, 자격 심사에 관한 업무를 수행할 때 중대한 지장을 초래하는 경우"
        ],
        "answer_index": 2,
        "explanation": "개인정보 보호법 제35조에 따라 법률상 금지·제한, 타인의 생명·신체·재산 침해 우려, 시험·자격심사 업무 지장 시 열람을 제한·거절할 수 있으나, '개인정보를 처리하지 않으면 소관 업무 수행 불가'는 열람 거절 사유가 아닙니다.",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 55,
        "domain_id": 5,
        "title": "정량적 분석의 장점이 아닌 것은",
        "question_text": "다음 중 정량적 분석의 장점이 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "위험평가 결과가 금전적 가치, 백분율, 확률 등으로 표현되어 이해가 쉽다.",
            "위험관리 성능평가가 용이하다.",
            "정보자산의 가치가 논리적으로 평가되고 화폐로 표현되어 이해가 쉽다.",
            "비용대비 이익을 평가할 필요가 없다."
        ],
        "answer_index": 3,
        "explanation": "정량적 위험분석(ALE = AV × EF × ARO 등)은 손실과 위험을 화폐 단위로 산정하여 보안 대책 도입 시 비용 대비 효과(이익) 분석을 명확하게 수행할 수 있다는 것이 핵심 장점입니다.",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 56,
        "domain_id": 5,
        "title": "재해복구 시스템의 유형과 복구목표 시간(RTO, Recovery Time Object…",
        "question_text": "재해복구 시스템의 유형과 복구목표 시간(RTO, Recovery Time Objective)의 설명이 틀린 것은?",
        "code_or_log": "",
        "choices": [
            "미러 사이트 : 즉시",
            "핫 사이트 : 수시간 이내",
            "웜 사이트 : 수일 ~ 수주",
            "콜드 사이트 : 수일 ~ 수주"
        ],
        "answer_index": 3,
        "explanation": "콜드 사이트 : 수주 ~ 수개월 mirror > Hot > Warm > Cold [HIS]",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 57,
        "domain_id": 5,
        "title": "개인정보보호 관련 법률과 그 소관 부처가 올바르게 짝지어진 것은",
        "question_text": "다음 중 개인정보보호 관련 법률과 그 소관 부처가 올바르게 짝지어진 것은?",
        "code_or_log": "",
        "choices": [
            "개인정보 보호법 - 법무부",
            "위치정보의 보호 및 이용 등에 관한 법률 - 국방부",
            "지방공기업법 - 국토교통부",
            "전자서명법 – 과학기술정보통신부"
        ],
        "answer_index": 3,
        "explanation": "개인정보 보호법 - 개인정보보호위원회 위치정보의 보호 및 이용 등에 관한 법률 - 방송통신위원회 지방공기업법 - 행정안전부",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 58,
        "domain_id": 5,
        "title": "정보보호 관리체계는 정보보호를 스스로, 체계적으로, 지속적으로 하기 위해 3가지 요소…",
        "question_text": "정보보호 관리체계는 정보보호를 스스로, 체계적으로, 지속적으로 하기 위해 3가지 요소가 필요하다. 관련이 적은 것은?",
        "code_or_log": "",
        "choices": [
            "정보보호 조직과 인력",
            "정보보호 사업의 추진과 예산 배정",
            "정보보호 규정에 기반한 전사적인 정보보호 활동",
            "정보보호 운영에 필요한 보안 솔루션"
        ],
        "answer_index": 3,
        "explanation": "정보보호 운영에 필요한 보안 솔루션은 정보보호 관리체계의 구성 요소가 아니라 정보보호 활동을 지원하는 수단일 뿐, 관리체계 자체는 아님",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 1,
        "question_no": 59,
        "domain_id": 5,
        "title": "인터넷에 공개된 서버를 운영하는 경우 적절하지 못한 보안 방법은",
        "question_text": "인터넷에 공개된 서버를 운영하는 경우 적절하지 못한 보안 방법은?",
        "code_or_log": "",
        "choices": [
            "공개서버를 운영하는 경우 이에 대한 보호대책을 수립·이행한다.",
            "공개서버는 내부 네트워크의 서버팜 영역에 설치하고 침입차단 시스템 등 보안시스템을 통해 보호한다.",
            "공개서버에 개인정보 및 중요정보를 게시하거나 저장하여야 할 경우 책임자 승인 등 허가 및 게시절차를 수립·이행한다.",
            "조직의 중요정보가 웹사이트 및 웹서버를 통해 노출되고 있는지 여부를 주기적으로 확인하여 중요정보 노출을 인지한 경우 이를 즉시 차단하는 등의 적절한 조치를 취한다."
        ],
        "answer_index": 1,
        "explanation": "웹·메일 등 불특정 다수에게 공개되는 공개서버(Public Server)는 내부 네트워크 서버팜이 아니라 DMZ(비무장지대) 영역에 배치해 침해 발생 시 내부망 직접 확산을 차단해야 합니다.",
        "keywords": "2022 기출복원, 관리및법규",
        "source": "기출복원 (information_security/README.md 2022-03-13 필기)"
    },
    {
        "round_id": 2,
        "question_no": 1,
        "domain_id": 1,
        "title": "유닉스 커널 상주 위치 및 역할",
        "question_text": "유닉스 계열 시스템의 핵심 부분인 커널(Kernel)에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "유닉스 시스템은 커널, 셸, 파일시스템으로 구성되며 커널은 프로세스·메모리·입출력 관리를 수행한다.",
            "커널은 데몬 프로세스를 실행하고 관리한다.",
            "유닉스 계열 시스템이 부팅될 때 읽혀지는 핵심 부분으로 보조기억장치(디스크)에 상주한다.",
            "커널은 셸(Shell)과 상호 연관되며 시스템 호출을 통해 작업을 수행한다."
        ],
        "answer_index": 2,
        "explanation": "커널은 부팅 시 보조기억장치에서 주기억장치(RAM/메모리)로 적재되어 시스템 종료 시까지 메모리에 상주하며 CPU·메모리·장치 자원을 제어합니다.",
        "keywords": "유닉스 커널, 메모리 상주, 셸, 시스템 호출",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 2,
        "domain_id": 1,
        "title": "유닉스 운영체제 구성 및 OLE 구분",
        "question_text": "다음 중 유닉스(UNIX) 운영체제에 관한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "유닉스 운영체제는 커널, 셸, 파일 시스템으로 구성된다.",
            "파일 시스템에서 시스템 환경 설정 파일은 /etc, 장치 파일은 /dev 디렉터리에 위치한다.",
            "대표적인 셸에는 Bourne shell(sh), C shell(csh), Korn shell(ksh) 등이 있다.",
            "응용 프로그램 간 문서·객체 공유를 위해 Windows의 OLE(Object Linking and Embedding)를 기본 사용한다."
        ],
        "answer_index": 3,
        "explanation": "OLE(Object Linking and Embedding)는 Microsoft Windows 환경에서 응용 프로그램 간 객체 연결·삽입을 지원하는 Windows 고유 기술입니다.",
        "keywords": "유닉스, /etc, /dev, 셸, OLE",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 3,
        "domain_id": 1,
        "title": "아카이브 비트를 유지하는 복사 백업",
        "question_text": "선택한 모든 파일을 백업하지만 백업이 완료된 파일의 Archive bit를 해제(초기화)하지 않으며 정기 스케줄링 백업 일정에 영향을 미치지 않는 백업 방식은?",
        "code_or_log": "",
        "choices": [
            "일반 백업 (Normal / Full Backup)",
            "증분 백업 (Incremental Backup)",
            "복사 백업 (Copy Backup)",
            "차등 백업 (Differential Backup)"
        ],
        "answer_index": 2,
        "explanation": "복사 백업(Copy Backup)은 전체 선택 파일을 백업하되 아카이브 속성(Archive bit)을 지우지 않아 기존의 증분·차등 백업 주기에 영향을 주지 않는 비정규 백업 방식입니다.",
        "keywords": "백업 방식, 복사 백업, Archive bit, 증분 백업, 차등 백업",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 4,
        "domain_id": 1,
        "title": "가상메모리 DAT 캐시 사상 속도 비교",
        "question_text": "가상메모리를 지원하는 시스템에서 동적 주소 변환(DAT) 및 캐시 사상(Mapping) 방식의 검색 속도가 빠른 순서에서 느린 순서로 바르게 나열된 것은?",
        "code_or_log": "",
        "choices": [
            "직접 사상 - 직접/연관 사상 - 연관 사상",
            "직접/연관 사상 - 연관 사상 - 직접 사상",
            "연관 사상 - 직접 사상 - 직접/연관 사상",
            "연관 사상 - 직접/연관 사상 - 직접 사상"
        ],
        "answer_index": 3,
        "explanation": "연관 사상(Associative Mapping)은 병렬 비교 하드웨어로 전체를 동시 탐색해 검색 속도가 가장 빠르고(비용 최대), 집합 연관(직접/연관) 사상이 중간, 직접 사상(Direct Mapping)이 가장 단순하나 탐색·충돌 효율상 상대적으로 느립니다(정보보안기사 기출 기준: 연관 > 직접/연관 > 직접).",
        "keywords": "DAT, 캐시 사상, 연관 사상, 직접 사상, 집합 연관 사상",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 5,
        "domain_id": 1,
        "title": "세마포어(Semaphore) 상호배제 연산 특성",
        "question_text": "운영체제 동기화 기법인 세마포어(Semaphore)에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "여러 개의 프로세스가 동시에 세마포어 값을 임의로 수정하지 못한다.",
            "임계 구역의 상호배제(Mutual Exclusion) 문제를 해결하기 위해 사용된다.",
            "세마포어의 P/V 연산은 처리 도중에 수시로 인터럽트되어 문맥 전환되어야 한다.",
            "네덜란드 컴퓨터과학자 다익스트라(E. W. Dijkstra)가 제안한 동기화 기법이다."
        ],
        "answer_index": 2,
        "explanation": "세마포어의 Wait(P)와 Signal(V) 연산은 원자적(Atomic)으로 실행되어야 하므로 처리 도중에 인터럽트가 허용되어서는 안 됩니다.",
        "keywords": "세마포어, 상호배제, P/V 연산, 다익스트라, 원자성",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 6,
        "domain_id": 1,
        "title": "리눅스 /etc/passwd 파일 필드 수 및 구성",
        "question_text": "리눅스 `/etc/passwd` 파일에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "6번째 필드에서 사용자의 홈 디렉터리 경로를 확인할 수 있다.",
            "7번째 필드에서 사용자의 기본 로그인 셸을 확인할 수 있다.",
            "사용자 계정의 UID(3번째 필드) 값이 0이면 관리자(root) 권한 계정이다.",
            "콜론(:)으로 구분된 총 5개의 필드로 이루어져 있다."
        ],
        "answer_index": 3,
        "explanation": "`/etc/passwd`는 `계정명:암호(x):UID:GID:주석(GECOS):홈디렉터리:로그인셸` 총 **7개**의 필드로 구성됩니다.",
        "keywords": "/etc/passwd, 7개 필드, UID 0, 홈 디렉터리, 로그인 셸",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 7,
        "domain_id": 1,
        "title": "버퍼 오버플로우 방어 기법 vs RTL 공격",
        "question_text": "다음 중 버퍼 오버플로우 공격을 방어·완화하기 위한 보호 기법이 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "Non-Executable Stack (NX / DEP)",
            "ASLR (Address Space Layout Randomization)",
            "RTL (Return-to-libc)",
            "스택 가드 (Stack Guard / Canary)"
        ],
        "answer_index": 2,
        "explanation": "RTL(Return-to-libc)은 스택 실행 금지(NX/DEP) 방어 기법을 우회하여 공유 라이브러리(`libc`) 내 `system()` 등 기존 함수 주소로 리턴해 공격을 성공시키는 **공격 기법**입니다.",
        "keywords": "RTL, Return-to-libc, NX bit, ASLR, Stack Guard, 버퍼 오버플로우",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 8,
        "domain_id": 2,
        "title": "TCP 재전송 타이머(RTO)와 RTT 동적 계산",
        "question_text": "TCP 프로토콜의 주요 타이머에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "재전송 타이머(RTO) 만료 전에 확인응답(ACK)이 도착하면 해당 타이머는 해제된다.",
            "재전송 타임아웃(RTO)을 적절히 계산하기 위해 패킷 왕복시간(RTT)을 측정한다.",
            "영속 타이머(Persistence Timer)는 수신 윈도우 크기 0 알림 손실 시 발생하는 교착상태를 방지한다.",
            "RTO 값은 최초 연결 시 계산된 초기 RTT 값을 기준으로 세션 종료 시까지 항상 고정된다."
        ],
        "answer_index": 3,
        "explanation": "TCP의 RTO(Retransmission Timeout)는 고정값이 아니라 네트워크 혼잡과 지연 변화(Smoothed RTT 및 편차 RTTVAR 측정)에 따라 **동적으로 재계산**되며, 연속 타임아웃 시 Exponential Backoff로 두 배씩 증가합니다.",
        "keywords": "TCP 타이머, RTO, RTT, 영속 타이머, 혼잡 제어",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 9,
        "domain_id": 2,
        "title": "Windows 로컬 DNS 캐시 조회 명령어",
        "question_text": "클라이언트가 DNS 질의를 수행하기 전 로컬 PC에 캐시된 DNS 레코드 목록을 확인할 때 사용하는 Windows 명령어는?",
        "code_or_log": "",
        "choices": [
            "ipconfig /dnsdisplay",
            "ipconfig /displaydns",
            "ipconfig /flushdns",
            "ipconfig /dnsflush"
        ],
        "answer_index": 1,
        "explanation": "`ipconfig /displaydns`는 Windows 로컬 DNS Resolver Cache 내용을 출력하며, `ipconfig /flushdns`는 캐시를 초기화(삭제)하는 명령어입니다.",
        "keywords": "DNS 캐시, ipconfig /displaydns, ipconfig /flushdns, Windows 네트워크",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 10,
        "domain_id": 2,
        "title": "Ping of Death ICMP 단편화 공격",
        "question_text": "최대 IP 패킷 크기(65,535바이트)를 초과하는 비정상적인 크기의 ICMP 패킷을 분할 전송하여 수신 측 시스템의 재조합 부하·오버플로우를 일으켜 서비스를 마비시키는 공격 기법은?",
        "code_or_log": "",
        "choices": [
            "Ping of Death",
            "Land Attack",
            "IP Spoofing",
            "Slowloris"
        ],
        "answer_index": 0,
        "explanation": "Ping of Death는 허용 최대 크기 이상의 거대한 ICMP Echo Request를 조각(Fragment) 내어 전송함으로써, 수신 측 재조합 버퍼 초과나 시스템 다운을 유발하는 고전 DoS 공격입니다.",
        "keywords": "Ping of Death, ICMP, IP 단편화, 65535바이트, DoS",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 11,
        "domain_id": 2,
        "title": "호스트 기반 IDS(HIDS) vs 네트워크 기반 IDS(NIDS)",
        "question_text": "호스트 기반 침입탐지시스템(HIDS)과 네트워크 기반 침입탐지시스템(NIDS)에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "HIDS는 스위치 미러링이나 네트워크 토폴로지 위치에 맞추어 네트워크 경계에 설치한다.",
            "NIDS는 적절한 망 접점 배치를 통해 다수 호스트를 포함하는 넓은 네트워크 대역 감시가 가능하다.",
            "HIDS는 서버에 직접 에이전트로 설치되므로 호스트 CPU·메모리·디스크 자원을 일부 점유한다.",
            "NIDS는 패킷 기반으로 탐지하므로 호스트 내부에서 실행된 세부 프로세스 행위는 직접 파악하기 어렵다."
        ],
        "answer_index": 0,
        "explanation": "HIDS는 개별 서버·단말 내부에 에이전트 형태로 설치되어 OS 로그·시스템 콜·파일 무결성을 감시하므로 네트워크 배선 위치와는 무관합니다.",
        "keywords": "HIDS, NIDS, 침입탐지시스템, SPAN 미러링, 호스트 자원",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 12,
        "domain_id": 2,
        "title": "네트워크 수신 측 디캡슐레이션(Decapsulation) 순서",
        "question_text": "데이터 링크(2계층)부터 응용 계층까지 수신 측 호스트에서 수행되는 프로토콜 데이터 단위(PDU)의 디캡슐레이션(역캡슐화) 순서로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "패킷 - 세그먼트 - 비트 - 프레임",
            "비트 - 패킷 - 세그먼트 - 프레임",
            "프레임 - 패킷 - 세그먼트 - 데이터",
            "프레임 - 패킷 - 세그먼트 - 비트"
        ],
        "answer_index": 2,
        "explanation": "수신 측에서는 물리 계층의 비트를 2계층 프레임(Frame)으로 조립한 뒤 헤더를 제거하며 3계층 패킷(Packet) -> 4계층 세그먼트(Segment) -> 상위 계층 데이터(Data) 순으로 역캡슐화합니다.",
        "keywords": "디캡슐레이션, PDU, 프레임, 패킷, 세그먼트, OSI 7계층",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 13,
        "domain_id": 2,
        "title": "통합보안관제 시스템 ESM 정의",
        "question_text": "방화벽·IDS·IPS·웹방화벽 등 여러 보안 장비에서 생성되는 이기종 보안 로그와 이벤트를 중앙에서 취합하고 연관 분석하여 통합 보안관제를 수행하는 시스템은?",
        "code_or_log": "",
        "choices": [
            "SAM",
            "ESM",
            "IDS",
            "NAC"
        ],
        "answer_index": 1,
        "explanation": "ESM(Enterprise Security Management, 통합보안관리)은 다양한 보안 솔루션의 로그·이벤트를 수집·상관 분석해 종합 보안 관제 및 대응 정책 연동을 수행하며, 이후 SIEM/SOAR로 발전했습니다.",
        "keywords": "ESM, 통합보안관리, SIEM, 보안관제, 상관분석",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 14,
        "domain_id": 3,
        "title": "FTP 전송 로그 xferlog 필드 분석",
        "question_text": "아래 리눅스 FTP 서버 전송 로그(`xferlog`)의 밑줄 친 각 부분 설명으로 옳지 않은 것은?",
        "code_or_log": "Mon Feb 9 20:03:12 2014 [1] 0 211.100.17.1 740 [2] /home/boan/public_html/index.html [3] a U [4] d r boan ftp 0 * c",
        "choices": [
            "[1] 파일 전송이 완료된 날짜와 시간을 의미한다.",
            "[2] 전송된 파일의 크기(740 Bytes)를 의미한다.",
            "[3] 사용자가 전송 작업한 파일 경로와 파일명을 의미한다.",
            "[4] `U`는 파일이 압축(Compress)되어 전송되었음을 의미한다."
        ],
        "answer_index": 3,
        "explanation": "`xferlog`의 특별 동작 플래그에서 `C`가 압축(Compress), `U`는 압축되지 않음(Uncompressed), `T`는 Tar 묶음, `_`는 아무 작업 없음을 뜻합니다. 또한 전송 모드 `a`는 ASCII, `b`는 Binary입니다.",
        "keywords": "xferlog, FTP 로그, Uncompressed, ASCII, Binary",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 15,
        "domain_id": 3,
        "title": "PGP(Pretty Good Privacy) 키 교환 방식",
        "question_text": "이메일 보안 프로토콜 PGP(Pretty Good Privacy)에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "1991년에 필 짐머만(Phil Zimmermann)이 개발하였다.",
            "표준 규격이 IETF RFC 4880 등에 정의되어 있다.",
            "통신 전 반드시 양단 간에 사전 비밀키(대칭키)를 오프라인으로 공유해야 동작한다.",
            "다양한 이메일 클라이언트 및 파일 암·복호화 도구에 연동해 사용할 수 있다."
        ],
        "answer_index": 2,
        "explanation": "PGP는 매 세션마다 일회용 대칭 세션키를 생성해 본문을 암호화하고, 그 세션키를 수신자의 **공개키**(RSA/ElGamal 등)로 암호화해 함께 보내는 하이브리드(전자봉투) 방식이므로 사전에 비밀키를 공유할 필요가 없습니다.",
        "keywords": "PGP, RFC 4880, 필 짐머만, 하이브리드 암호, 공개키",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 16,
        "domain_id": 3,
        "title": "Sendmail /etc/mail/access DISCARD 옵션 동작",
        "question_text": "리눅스 Sendmail 메일 릴레이 제어 파일 `/etc/mail/access`에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "고정 IP나 도메인 단위로 메일 릴레이 허용(RELAY)·거부(REJECT) 여부를 설정할 수 있다.",
            "REJECT: 지정된 대상과의 메일 수신 및 발신(릴레이)을 거부하고 오류 메시지를 반환한다.",
            "DISCARD: 메일을 수신한 뒤 발신자에게 거절 통보 메일을 반드시 회신한 후 폐기한다.",
            "550 message: 사용자 정의 SMTP 오류 코드(550) 및 안내 문구와 함께 메일을 거부한다."
        ],
        "answer_index": 2,
        "explanation": "`/etc/mail/access`에서 `REJECT`는 거부 오류 응답을 보내지만, **`DISCARD`**는 메일을 일단 수락한 뒤 발신자에게 **아무런 거부 통보 없이 조용히 폐기(드롭)**합니다.",
        "keywords": "Sendmail, /etc/mail/access, DISCARD, REJECT, RELAY",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 17,
        "domain_id": 3,
        "title": "FTP Passive Mode 제어 및 PASV 명령",
        "question_text": "FTP 서비스의 수동 모드(Passive Mode)에 대한 설명으로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "데이터 채널에 사용할 서버 포트는 클라이언트가 결정해 서버에 통지한다.",
            "데이터 전송을 위해 서버가 클라이언트의 20번 포트로 먼저 접속을 시도한다.",
            "수동 모드로 전환하기 위해 클라이언트가 `PASV` 명령어를 전송한다.",
            "클라이언트 측 방화벽 차단 문제를 피하기 위해 주로 사용하는 방식은 Active 모드이다."
        ],
        "answer_index": 2,
        "explanation": "Passive 모드에서는 클라이언트가 21번 포트로 `PASV` 명령을 보내면 서버가 자신이 개방한 1024번 이상 임시 포트 번호를 알려주고, 클라이언트가 해당 포트로 데이터 연결을 시작해 클라이언트 방화벽 차단 문제를 회피합니다.",
        "keywords": "FTP, Passive Mode, PASV, 방화벽, 데이터 채널",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 18,
        "domain_id": 3,
        "title": "DNS MX 레코드 기능 및 포트 지정 불가",
        "question_text": "DNS 영역(Zone) 파일의 MX(Mail eXchanger) 레코드에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "MX 레코드는 해당 도메인의 이메일을 수신할 메일 서버 호스트를 지정한다.",
            "SOA 레코드의 Serial 번호는 2차 네임서버가 영역 정보 변경 여부를 비교할 때 사용하는 값이다.",
            "NS 레코드는 해당 도메인을 관리하는 권한 있는 네임서버(Name Server)를 지정한다.",
            "MX 레코드 우선순위(Preference) 필드 뒤에 SMTP 포트 번호를 임의로 지정해 변경할 수 있다."
        ],
        "answer_index": 3,
        "explanation": "MX 레코드는 우선순위 값(작을수록 우선)과 메일 서버 도메인 이름만 지정하며, SMTP 포트 번호(기본 25번)를 DNS MX 레코드에서 임의로 지정·변경할 수 없습니다(포트 지정은 SRV 레코드 기능).",
        "keywords": "DNS, MX 레코드, SOA Serial, NS 레코드, SMTP",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 19,
        "domain_id": 3,
        "title": "ModSecurity(웹 방화벽 모듈) 동작 특성",
        "question_text": "Apache 웹 서버용 오픈소스 웹 애플리케이션 방화벽(WAF) 모듈인 `ModSecurity`에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "인코딩·우회 공격을 탐지하기 전에 URL 경로와 파라미터를 정규화(Normalization)하여 검사한다.",
            "웹 서버 코어나 모듈과 연계하여 HTTP 요청·응답 내용을 정밀 분석·필터링한다.",
            "HTTP GET 메서드로 전달되는 URI 쿼리스트링만 분석 가능하며 POST 본문은 검사할 수 없다.",
            "HTTP 프로토콜 구조를 이해하므로 SQLi·XSS 등 L7 웹 애플리케이션 공격을 정밀 차단할 수 있다."
        ],
        "answer_index": 2,
        "explanation": "ModSecurity는 GET 요청 URI뿐 아니라 **POST·PUT 요청의 HTTP Body(폼 데이터, JSON, XML, 파일 업로드)**와 HTTP 응답 본문까지 전 영역을 검사·차단할 수 있습니다.",
        "keywords": "ModSecurity, WAF, 웹 방화벽, POST 본문 검사, 정규화",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 20,
        "domain_id": 4,
        "title": "커버로스(Kerberos) 대칭키 기반 인증 체계",
        "question_text": "네트워크 인증 프로토콜인 커버로스(Kerberos)에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "MIT의 Athena 프로젝트에서 개발한 티켓 기반 중앙 집중식 인증 시스템이다.",
            "인증 서버(AS)와 티켓 부여 서버(TGS)가 존재하며 티켓을 통해 상호 인증한다.",
            "KDC와 클라이언트·서버 간 암호화 통신은 대칭키 암호 체계를 기반으로 동작한다.",
            "커버로스 초기 인증 과정에서 AS는 사용자의 공개키로 세션키를 암호화해 전송한다."
        ],
        "answer_index": 3,
        "explanation": "표준 Kerberos는 공개키(비대칭키)가 아닌 **대칭키(비밀키)** 암호(사용자의 비밀번호 파생 마스터키, TGS 비밀키, 서비스 비밀키)를 기반으로 티켓(TGT/TGS)과 세션키를 안전하게 분배합니다(PKINIT 확장 제외).",
        "keywords": "Kerberos, KDC, AS, TGS, TGT, 대칭키 인증",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 21,
        "domain_id": 4,
        "title": "RFID 프라이버시 보호 — Active Jamming",
        "question_text": "RFID 태그와 비인가 판독기(Reader) 사이에 사전에 약속된 무의미한 방해 전파 신호를 지속적으로 발생시켜 불법 판독기가 태그 ID를 읽지 못하도록 차단함으로써 프라이버시를 보호하는 기법은?",
        "code_or_log": "",
        "choices": [
            "패러데이 케이지 (Faraday Cage)",
            "액티브 재밍 (Active Jamming)",
            "킬 태그 (Kill Tag)",
            "해시 락 (Hash Lock)"
        ],
        "answer_index": 1,
        "explanation": "Active Jamming은 태그 주변에서 고의적으로 방해 전파를 송출해 불법 리더기의 스캔을 막는 기법입니다. Blocker Tag는 충돌 방지 알고리즘을 교란해 ID 판독을 방해하고, Kill Tag는 태그를 영구 비활성화합니다.",
        "keywords": "RFID 보안, Active Jamming, Blocker Tag, Kill Tag, 프라이버시",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 22,
        "domain_id": 4,
        "title": "이메일 메시지 인증 및 기밀성(전자서명 + 암호화)",
        "question_text": "공개키 기반 이메일 보안에서 송신자가 메시지의 인증·무결성(전자서명)과 기밀성(암호화)을 모두 제공하기 위한 올바른 키 사용 조합은?",
        "code_or_log": "",
        "choices": [
            "수신자의 공개키로 메시지에 서명하고, 수신자의 공개키로 암호화한다.",
            "송신자의 개인키로 메시지에 서명하고, 수신자의 공개키로 암호화한다.",
            "수신자의 개인키로 메시지에 서명하고, 송신자의 공개키로 암호화한다.",
            "송신자의 개인키로 메시지에 서명하고, 송신자의 공개키로 암호화한다."
        ],
        "answer_index": 1,
        "explanation": "전자서명(인증·부인방지·무결성)은 **송신자의 개인키**로 서명하고 송신자의 공개키로 검증하며, 기밀성(암호화)은 **수신자의 공개키**로 암호화해 수신자의 개인키로 복호화합니다.",
        "keywords": "전자서명, 이메일 보안, 송신자 개인키, 수신자 공개키, 기밀성",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 23,
        "domain_id": 4,
        "title": "암호 해독 공격 분류 — 선택평문 공격(CPA)",
        "question_text": "다음 설명에 해당하는 암호 분석(해독) 공격 기법은?\n'공격자가 암호기에 접근할 수 있는 상태이며, 공격자가 임의로 선택한 평문에 대해 대응하는 암호문을 얻을 수 있다.'",
        "code_or_log": "",
        "choices": [
            "선택암호문 공격 (CCA)",
            "암호문 단독 공격 (COA)",
            "선택평문 공격 (CPA)",
            "기지평문 공격 (KPA)"
        ],
        "answer_index": 2,
        "explanation": "공격자가 원하는 **평문을 선택**해 그 암호문을 얻어 키를 추론하는 공격은 선택평문 공격(Chosen-Plaintext Attack, CPA)입니다. 기지평문 공격(KPA)은 이미 짝지어진 일부 평문-암호문 쌍을 단순히 입수한 상태입니다.",
        "keywords": "CPA, 선택평문 공격, CCA, KPA, COA, 암호 분석",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 24,
        "domain_id": 5,
        "title": "정보보호 관리적 예방대책 구분",
        "question_text": "정보보호 예방대책을 관리적 대책, 물리적 대책, 기술적 대책으로 구분할 때 다음 중 관리적 예방대책에 해당하는 것은?",
        "code_or_log": "",
        "choices": [
            "방화벽의 패킷 필터링 규칙 활성화",
            "네트워크 구간 전송 메시지에 대한 TLS 암호화 적용",
            "시스템 장애 복구를 위한 데이터 자동 백업 실행",
            "보안 업무 및 문서 처리 절차·규정의 표준화 및 교육"
        ],
        "answer_index": 3,
        "explanation": "문서 처리 절차 표준화, 보안 정책·지침 수립, 조직 구성, 보안 교육은 관리적 대책에 해당합니다. 패킷 필터링·암호화·시스템 백업은 기술적 대책에 속합니다.",
        "keywords": "관리적 대책, 기술적 대책, 물리적 대책, 보안 통제 분류",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 25,
        "domain_id": 5,
        "title": "암호모듈 안전성 평가 제도(CMVP) 구분",
        "question_text": "암호 알고리즘 및 암호모듈의 안전성 평가·검증에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "대칭키 암호 알고리즘은 128비트 이상의 충분한 키 길이를 사용하여 안전성을 확보한다.",
            "해시 및 암호화 적용 시 충돌 저항성과 계산 복잡도 등 암호학적 안전성 확보가 필요하다.",
            "국가보안기술연구소·KISA 등 공인 기관에서 권고하는 검증된 암호 알고리즘 사용이 안전하다.",
            "암호모듈 자체의 구현 적합성과 안전성 검증 평가는 CC(공통평가기준)에만 전담 정의되어 있다."
        ],
        "answer_index": 3,
        "explanation": "암호모듈의 안전성·무결성 구현 검증은 CC가 아니라 **CMVP(Cryptographic Module Validation Program, 국내 KCMVP)** 표준(FIPS 140-2/3 등)에 의해 전문 평가·검증됩니다.",
        "keywords": "CMVP, KCMVP, CC 인증, 암호모듈 검증, 키 길이",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 2,
        "question_no": 26,
        "domain_id": 5,
        "title": "개인정보 보호법상 열람 요구 처리 기한(10일)",
        "question_text": "개인정보 보호법상 정보주체의 개인정보 열람 등 권리 행사에 관한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "타인의 생명·신체를 해하거나 재산상 이익을 부당하게 침해할 우려가 있는 경우 열람을 제한할 수 있다.",
            "개인정보처리자가 정보주체의 열람 요구에 응답해야 하는 대통령령으로 정하는 법정 기간은 5일이다.",
            "개인정보를 파기·삭제할 때에는 복구 또는 재생되지 않도록 기술적 조치를 하여야 한다.",
            "만 14세 미만 아동의 법정대리인은 개인정보처리자에게 그 아동의 개인정보 열람·정정·삭제를 요구할 수 있다."
        ],
        "answer_index": 1,
        "explanation": "개인정보 보호법 제35조 및 시행령 제41조에 따라 개인정보처리자는 열람 요구를 받은 날부터 **10일 이내**에 정보주체가 해당 개인정보를 열람할 수 있도록 하여야 합니다(정당한 사유 시 연기 통지).",
        "keywords": "개인정보 열람권, 10일 이내, 만 14세 미만, 개인정보 파기",
        "source": "기출복원 (ragdo11.tistory.com/116·118 필기 기출풀이)"
    },
    {
        "round_id": 3,
        "question_no": 1,
        "domain_id": 1,
        "title": "C언어 버퍼 오버플로우 유발 취약 함수 구분",
        "question_text": "다음 중 C언어 시큐어코딩 관점에서 입력 길이 검증 없이 메모리에 복사해 버퍼 오버플로우(Buffer Overflow)를 유발할 수 있는 함수가 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "gets()",
            "strcpy()",
            "strcat()",
            "sizeof()"
        ],
        "answer_index": 3,
        "explanation": "`gets()`, `strcpy()`, `strcat()`, `sprintf()` 등은 경계 길이 검사를 하지 않아 버퍼 오버플로우의 주원인이 됩니다. `sizeof()`는 버퍼 크기를 계산하는 C 연산자입니다(fgets, strncpy, strncat 사용 권고).",
        "keywords": "C 시큐어코딩, 버퍼 오버플로우, gets, strcpy, strcat",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 2,
        "domain_id": 1,
        "title": "Solaris/UNIX 스택 실행 방지 설정(/etc/system)",
        "question_text": "유닉스(Solaris) 시스템에서 스택(Stack) 영역의 실행 권한을 제거해 버퍼 오버플로우 셸코드 실행을 차단하기 위해 설정하는 파일과 옵션 구문은?",
        "code_or_log": "",
        "choices": [
            "/etc/sysconfig: set noexec_user_stack=0",
            "/etc/security/limits.conf: stack soft limit",
            "/etc/system: set noexec_user_stack=1",
            "/etc/profile: ulimit -s unlimited"
        ],
        "answer_index": 2,
        "explanation": "Solaris 환경에서는 `/etc/system` 파일에 `set noexec_user_stack=1` 및 `set noexec_user_stack_log=1`을 설정하여 비실행 스택(Non-Executable Stack)을 강제합니다.",
        "keywords": "/etc/system, noexec_user_stack=1, Non-Executable Stack, BOF 대응",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 3,
        "domain_id": 1,
        "title": "버퍼 오버플로우 보안 대책과 포맷 스트링 구분",
        "question_text": "다음 중 버퍼 오버플로우(Buffer Overflow) 공격 자체에 대한 직접적인 보안 대책과 가장 거리가 먼 것은?",
        "code_or_log": "",
        "choices": [
            "취약 함수 패치 및 최신 운영체제 보안 업데이트 적용",
            "배열 경계 검사를 수행하는 안전한 컴파일러 및 보안 함수 사용",
            "스택·힙 메모리 영역 내 코드 실행 금지(NX Bit / DEP) 적용",
            "printf(buf) 대신 서식 지정자 인자를 명시하는 포맷 스트링(Format String) 검증"
        ],
        "answer_index": 3,
        "explanation": "포맷 스트링 검증(`printf(\"%s\", buf)`)은 포맷 스트링 취약점(CWE-134)을 막기 위한 대책이며, 버퍼 경계 초과 방어(BOF)와는 구분되는 별도 시큐어코딩 영역입니다.",
        "keywords": "버퍼 오버플로우 대책, NX Bit, 포맷 스트링, 시큐어코딩",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 4,
        "domain_id": 2,
        "title": "IPsec 보안 연관(SA) 매개변수 구성요소",
        "question_text": "IPsec VPN을 구축하기 위해 협상·관리되는 보안 연관(SA, Security Association) 데이터베이스(SAD)에서 관리하는 매개변수에 속하지 않는 것은?",
        "code_or_log": "",
        "choices": [
            "AH/ESP 인증·암호화 알고리즘 및 키 정보",
            "라우팅 프로토콜(Routing Protocol) 정보",
            "IPsec 동작 모드(Transport / Tunnel Mode)",
            "재전송 공격 방지용 시퀀스 번호 카운터(Sequence Number Counter)"
        ],
        "answer_index": 1,
        "explanation": "IPsec SA는 SPI(보안 파라미터 인덱스), 목적지 IP, 보안 프로토콜(AH/ESP), 키 수명, 동작 모드(전송/터널), Sequence Number Counter, Anti-Replay Window 등을 포함하며 라우팅 프로토콜과는 무관합니다.",
        "keywords": "IPsec, SA, SAD, SPI, Sequence Number, Tunnel Mode",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 5,
        "domain_id": 2,
        "title": "VPN 터널링 프로토콜 vs RSVP 구분",
        "question_text": "가상사설망(VPN) 구축 시 터널링(Tunneling)에 사용되는 프로토콜이 아닌 것은?",
        "code_or_log": "",
        "choices": [
            "PPTP (Point-to-Point Tunneling Protocol)",
            "L2F / L2TP (Layer 2 Tunneling Protocol)",
            "RSVP (Resource Reservation Protocol)",
            "IPsec (IP Security Protocol)"
        ],
        "answer_index": 2,
        "explanation": "RSVP는 인터넷상에서 QoS(서비스 품질) 보장을 위해 라우터 대역폭 자원을 사전 예약하는 시그널링 프로토콜이며 VPN 터널링 프로토콜이 아닙니다.",
        "keywords": "VPN, 터널링, PPTP, L2F, IPsec, RSVP",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 6,
        "domain_id": 2,
        "title": "IPsec 호스트 종단 간 통신과 동작 모드 구분",
        "question_text": "IPsec 프로토콜에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "OSI 3계층(네트워크 계층)에서 IP 패킷 보안을 제공한다.",
            "무결성 중심의 AH와 기밀성·무결성을 제공하는 ESP 프로토콜을 지원한다.",
            "게이트웨이가 아닌 종단 호스트(Host-to-Host) 간 직접 통신 시 사용하는 기본 모드를 터널 모드라 한다.",
            "IETF에서 표준화한 개방형 VPN 보안 아키텍처이다."
        ],
        "answer_index": 2,
        "explanation": "종단 시스템(Host-to-Host) 간 직접 IPsec 통신 시 원래 IP 헤더를 유지하고 페이로드만 보호하는 방식은 **트랜스포트(전송) 모드**입니다. 게이트웨이 간 연결에서 원본 IP 헤더까지 감싸 새 IP 헤더를 붙이는 방식이 터널 모드입니다.",
        "keywords": "IPsec, 전송 모드, 터널 모드, AH, ESP",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 7,
        "domain_id": 2,
        "title": "IPS(침입차단시스템)와 IDS(침입탐지시스템) 핵심 차이",
        "question_text": "네트워크 침입방지시스템(IPS)과 침입탐지시스템(IDS)에 대한 설명으로 가장 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "IPS는 공격 탐지 후 사후 알림과 로그 기록만 수행하며 실시간 차단 기능은 없다.",
            "IPS는 인라인(In-line) 배치로 트래픽을 분석하여 공격으로 판단되면 즉시 패킷을 차단·드롭한다.",
            "IPS는 외부 네트워크 유입 공격만 감시하고 내부 확산 공격은 탐지할 수 없다.",
            "IPS가 탐지 이벤트를 생성하면 패킷 차단 조치는 반드시 별도 IDS가 대신 수행한다."
        ],
        "answer_index": 1,
        "explanation": "IDS가 수동적 탐지·경고(미러링) 중심인 반면, IPS는 네트워크 경로상 인라인으로 배치되어 시그니처·행위 분석을 통해 악성 트래픽을 실시간으로 즉시 차단(Active Response)합니다.",
        "keywords": "IPS, IDS, 인라인, 실시간 차단, 침입방지시스템",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 8,
        "domain_id": 3,
        "title": "검색엔진 크롤러 접근 제어 파일 robots.txt",
        "question_text": "웹 서버 최상위 루트 디렉터리에 위치하여 검색 엔진 로봇(크롤러)이 웹사이트의 특정 경로에 접근·수집하는 것을 허용하거나 제한하는 표준 배제 파일은?",
        "code_or_log": "",
        "choices": [
            "crawler.txt",
            "access.conf",
            "httpd.conf",
            "robots.txt"
        ],
        "answer_index": 3,
        "explanation": "`robots.txt`는 로봇 배제 표준(REP) 파일로 크롤러 접근 제어를 지시합니다. 다만 악의적인 크롤러는 `robots.txt`를 무시하거나 오히려 민감 경로(`/admin` 등)를 역추적할 수 있으므로 실제 접근 통제는 서버 인증으로 막아야 합니다.",
        "keywords": "robots.txt, 크롤러 제어, 검색엔진, 웹 보안",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 9,
        "domain_id": 3,
        "title": "리눅스 vsftpd 기본 설정 파일 경로",
        "question_text": "리눅스 환경에서 널리 사용되는 보안 FTP 데몬인 `vsftpd`(Very Secure FTP Daemon)의 주 설정 파일 기본 경로로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "/etc/ftp.conf",
            "/etc/vsftpd/vsftpd.conf",
            "/etc/ftpd.conf",
            "/usr/local/vsftpd.conf"
        ],
        "answer_index": 1,
        "explanation": "RHEL/CentOS 계열에서 `vsftpd` 주 설정 파일은 `/etc/vsftpd/vsftpd.conf` (Debian 계열 `/etc/vsftpd.conf`)이며, 여기서 `anonymous_enable=NO`, `chroot_local_user=YES` 등을 설정합니다.",
        "keywords": "vsftpd, /etc/vsftpd/vsftpd.conf, anonymous_enable, chroot",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 10,
        "domain_id": 3,
        "title": "SFTP와 FTPS의 기반 프로토콜 구분",
        "question_text": "암호화된 파일 전송 프로토콜인 SFTP(SSH File Transfer Protocol)에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "전송 구간 전체를 암호화하여 아이디·비밀번호 및 파일 내용의 기밀성을 보장한다.",
            "SSH(Secure Shell) 프로토콜의 하위 서브시스템으로 동작하며 기본 TCP 22번 포트를 사용한다.",
            "기존 FTP 프로토콜 명령 체계 위에 SSL/TLS 계층만 덧붙여 구현한 프로토콜이다.",
            "FTP와 유사한 파일 업로드/다운로드·디렉터리 탐색 인터페이스를 제공한다."
        ],
        "answer_index": 2,
        "explanation": "기존 FTP 프로토콜에 SSL/TLS 암호화 계층을 결합한 방식(TCP 990/21)은 **FTPS**이고, **SFTP**는 FTP와 완전히 별개 프로토콜로 **SSH(TCP 22)** 기반 위에서 안전하게 파일을 전송합니다.",
        "keywords": "SFTP, FTPS, SSH 22, SSL/TLS, 파일 전송 보안",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 11,
        "domain_id": 3,
        "title": "XSS(Cross-Site Scripting) 방어 기법 오류 판별",
        "question_text": "웹 애플리케이션의 XSS(Cross-Site Scripting) 공격을 방어하기 위한 대책으로 가장 적절하지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "사용자 입력·출력값의 HTML 특수문자(`<`, `>`, `&`, `\"`, `'`)를 엔티티 인코딩 처리한다.",
            "CSP(Content Security Policy) 응답 헤더를 적용해 인가되지 않은 인라인·외부 스크립트 실행을 제한한다.",
            "모든 웹 서비스에서 JavaScript 실행 기능 자체를 전역 영구 차단해 웹 동작을 정지시킨다.",
            "입력값 화이트리스트 검증 및 세션 쿠키에 HttpOnly 속성을 설정한다."
        ],
        "answer_index": 2,
        "explanation": "현대 웹 애플리케이션은 JavaScript 기반으로 동작하므로 JS 전면 차단은 비현실적입니다. 출력 시 문맥별 HTML 인코딩/이스케이프, DOM 안전 API(`textContent`), CSP, 쿠키 `HttpOnly` 조합이 표준 방어 대책입니다.",
        "keywords": "XSS 방어, HTML 인코딩, CSP, HttpOnly, 시큐어코딩",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 12,
        "domain_id": 3,
        "title": "Apache Log4j 취약점(Log4Shell) 원인과 조치",
        "question_text": "전 세계적으로 치명적 원격 코드 실행(RCE) 위협을 일으킨 Apache Log4j 취약점(`CVE-2021-44228`, Log4Shell)에 대한 설명으로 옳은 것은?",
        "code_or_log": "",
        "choices": [
            "로그 메시지 문자열 내 `${jndi:ldap://...}` 형태의 JNDI Lookup 기능을 악용해 외부 악성 클래스를 로드·실행할 수 있다.",
            "패치가 완료된 최신 Log4j 2.17 이상에서도 기본 설정으로 동일한 원격 실행 취약점이 발생한다.",
            "서버의 JRE를 삭제하는 것 외에는 설정 변경이나 패치로 해결할 방법이 없다.",
            "JavaScript 프론트엔드 환경에서만 동작하는 브라우저 로깅 라이브러리 취약점이다."
        ],
        "answer_index": 0,
        "explanation": "Log4Shell은 Java 로깅 라이브러리 Log4j2가 로그 기록 시 `${jndi:...}` 표현식을 해석해 외부 LDAP/RMI 서버에서 악성 객체를 조회·실행하는 취약점이며, 2.15/2.17 이상 업그레이드 및 `log4j2.formatMsgNoLookups=true`, JndiLookup 클래스 제거로 조치합니다.",
        "keywords": "Log4j, Log4Shell, CVE-2021-44228, JNDI Lookup, RCE",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 13,
        "domain_id": 4,
        "title": "디지털 저작권 관리 DRM 개념",
        "question_text": "디지털 콘텐츠의 불법 복제와 무단 배포를 방지하고, 정당한 권한을 가진 사용자만 콘텐츠를 이용할 수 있도록 암호화·라이선스·사용권한 제어를 수행하는 기술은?",
        "code_or_log": "",
        "choices": [
            "DRM (Digital Rights Management)",
            "PKI (Public Key Infrastructure)",
            "IPsec",
            "OAuth 2.0"
        ],
        "answer_index": 0,
        "explanation": "DRM은 콘텐츠 패키징(암호화), 라이선스 발급 서버(Clearing House), 사용 규칙(횟수·기간·복사 제한) 통제를 통해 디지털 콘텐츠의 저작권과 사후 유출을 보호합니다(접근·배포 이후 제어).",
        "keywords": "DRM, 디지털 저작권 관리, 라이선스, 콘텐츠 보안",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 14,
        "domain_id": 4,
        "title": "PGP 제공 기능 범위 (권한 관리 제외)",
        "question_text": "다음 중 이메일 보안 표준 PGP(Pretty Good Privacy)가 제공하는 주요 기능과 가장 거리가 먼 것은?",
        "code_or_log": "",
        "choices": [
            "메시지 전자서명 (인증 및 무결성)",
            "역할 기반 기업 통합 접근 권한 관리 (RBAC/IAM)",
            "ZIP 알고리즘 기반 데이터 압축",
            "Radix-64 변환 및 전자봉투 암호화"
        ],
        "answer_index": 1,
        "explanation": "PGP는 인증(전자서명), 기밀성(세션키 암호화), 압축, 이메일 호환성(Radix-64), 단편화/재조립을 제공하지만, 기업 내 시스템 접근권한 관리(RBAC/IAM) 기능은 포함하지 않습니다.",
        "keywords": "PGP, 전자서명, 압축, Radix-64, 이메일 보안",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 3,
        "question_no": 15,
        "domain_id": 4,
        "title": "PGP 전자서명 및 해시 알고리즘 조합",
        "question_text": "PGP(Pretty Good Privacy)에서 메시지의 무결성과 송신자 인증을 위한 전자서명 생성 시 사용하는 대표적인 알고리즘 조합은?",
        "code_or_log": "",
        "choices": [
            "AES / IDEA",
            "DSS / SHA (또는 RSA / SHA)",
            "CAST-128 / CBC",
            "Radix-64 / ZIP"
        ],
        "answer_index": 1,
        "explanation": "PGP는 본문 대칭키 암호화에 IDEA·CAST-128·3DES·AES를 사용하고, 키 교환·전자서명에는 DSS(DSA)/SHA 또는 RSA/SHA 알고리즘을 사용합니다. Radix-64는 바이너리 데이터를 ASCII 텍스트로 인코딩하는 데 쓰입니다.",
        "keywords": "PGP, DSS, RSA, SHA, 전자서명, Radix-64",
        "source": "기출복원 (twodragon.tistory.com/652 2025 필기 검증선집)"
    },
    {
        "round_id": 4,
        "question_no": 1,
        "domain_id": 1,
        "title": "Linux Sticky Bit(1777) 특수 권한 의미",
        "question_text": "`/tmp` 디렉터리에 `drwxrwxrwt` (8진수 `1777`) 권한이 설정되어 있을 때, 일반 사용자 `alice`가 생성한 파일에 대한 설명으로 가장 옳은 것은?",
        "code_or_log": "",
        "choices": [
            "모든 사용자가 `alice`의 파일을 자유롭게 삭제하거나 이름을 바꿀 수 있다.",
            "다른 일반 사용자 `bob`은 `alice`의 파일을 삭제할 수 없고 소유자(`alice`)와 `root`만 삭제할 수 있다.",
            "해당 디렉터리 내 모든 실행 파일은 자동으로 `root` 권한으로 승격 실행된다.",
            "`chmod 0777 /tmp`로 변경하면 Sticky Bit가 자동으로 활성화된다."
        ],
        "answer_index": 1,
        "explanation": "기타 사용자 실행 자리에 `t`가 붙는 Sticky Bit(8진수 1000)는 공용 쓰기 디렉터리에서 각 사용자가 생성한 파일을 파일 소유자와 디렉터리 소유자(root) 외 타인이 임의로 삭제·이동하지 못하도록 보호합니다.",
        "keywords": "Sticky Bit, 1777, drwxrwxrwt, /tmp, 리눅스 권한",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 2,
        "domain_id": 1,
        "title": "리눅스 하드 링크 vs 심볼릭 링크(inode)",
        "question_text": "리눅스 파일시스템의 하드 링크(Hard Link)와 심볼릭 링크(Symbolic Link)에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "하드 링크는 원본 파일과 동일한 아이노드(inode) 번호를 공유한다.",
            "원본 파일을 삭제하더라도 다른 하드 링크 파일이 남아 있으면 데이터 블록은 유지된다.",
            "심볼릭 링크는 원본 파일의 경로를 가리키는 별도 inode를 가지며 디렉터리에도 생성 가능하다.",
            "하드 링크는 서로 다른 파일시스템(파티션) 간에도 자유롭게 생성할 수 있다."
        ],
        "answer_index": 3,
        "explanation": "하드 링크는 동일 파일시스템 내의 inode 번호를 직접 참조하므로 **서로 다른 파일시스템(파티션) 간이나 디렉터리**에는 생성할 수 없습니다. 반면 심볼릭 링크(`ln -s`)는 경로 기반이므로 파일시스템 경계를 넘어 생성 가능합니다.",
        "keywords": "하드 링크, 심볼릭 링크, inode, ln -s, 리눅스 파일시스템",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 3,
        "domain_id": 1,
        "title": "Windows 보안 이벤트 로그 Event ID 분석",
        "question_text": "Windows 보안 감사 로그(`Security.evtx`) 분석 중 계정의 로그온 성공, 로그온 실패, 신규 계정 생성, 감사 로그 삭제를 추적하려 할 때 연결이 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "로그온 성공: 4624 / 로그온 실패: 4625 / 계정 생성: 4720 / 감사 로그 삭제: 1102",
            "로그온 성공: 4625 / 로그온 실패: 4624 / 계정 생성: 1102 / 감사 로그 삭제: 4720",
            "로그온 성공: 4720 / 로그온 실패: 4624 / 계정 생성: 4625 / 감사 로그 삭제: 4732",
            "로그온 성공: 1102 / 로그온 실패: 4625 / 계정 생성: 4624 / 감사 로그 삭제: 4720"
        ],
        "answer_index": 0,
        "explanation": "Windows 침해사고 조사 필수 Event ID: 4624(로그온 성공), 4625(로그온 실패), 4720(사용자 계정 생성), 4732(보안 사용 그룹 멤버 추가), 1102(보안 감사 로그 삭제).",
        "keywords": "Windows Event ID, 4624, 4625, 4720, 1102, Security.evtx",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 4,
        "domain_id": 1,
        "title": "Linux 커널 네트워크 보안 파라미터(/proc/sys)",
        "question_text": "리눅스 커널 런타임 파라미터(`sysctl`) 설정 중 TCP SYN Flooding 방어를 위한 SYN Cookie 활성화 및 불필요한 IP 포워딩 비활성화 설정으로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "net.ipv4.tcp_syncookies = 1, net.ipv4.ip_forward = 0",
            "net.ipv4.tcp_syncookies = 0, net.ipv4.ip_forward = 1",
            "kernel.randomize_va_space = 0, net.ipv4.icmp_echo_ignore_all = 0",
            "net.ipv4.conf.all.accept_redirects = 1, net.ipv4.ip_forward = 1"
        ],
        "answer_index": 0,
        "explanation": "`/etc/sysctl.conf`에서 일반 호스트의 패킷 라우팅 악용을 막기 위해 `net.ipv4.ip_forward = 0`, SYN Flooding 완화용 `net.ipv4.tcp_syncookies = 1`, ICMP Redirect 차단 `accept_redirects = 0` 설정이 권장됩니다.",
        "keywords": "sysctl, tcp_syncookies, ip_forward, SYN Flooding, 커널 보안",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 5,
        "domain_id": 1,
        "title": "가상화 하이퍼바이저 Type 1 vs Type 2 구분",
        "question_text": "클라우드·서버 가상화 환경에서 하이퍼바이저(Hypervisor) 유형과 보안 특성에 대한 설명으로 옳은 것은?",
        "code_or_log": "",
        "choices": [
            "Type 1(Bare-metal) 하이퍼바이저는 별도 호스트 OS 없이 물리 하드웨어 위에서 직접 실행되어 공격 표면이 상대적으로 작다.",
            "Type 2(Hosted) 하이퍼바이저는 VMware ESXi, KVM(하드웨어 직접 구동), Xen 등이 대표적이며 호스트 OS 위에 설치된다.",
            "컨테이너(Docker)는 게스트마다 독립된 운영체제 커널을 복제 실행하므로 하이퍼바이저 VM보다 부팅이 느리다.",
            "VM Escape(게스트 탈출) 취약점은 물리 하드웨어 접근이 불가능해 호스트나 다른 VM에 영향을 줄 수 없다."
        ],
        "answer_index": 0,
        "explanation": "Type 1(ESXi, Xen 등)은 하드웨어 위에서 직접 동작해 호스트 OS 취약점 노출이 적으며, Type 2(VirtualBox, VMware Workstation 등)는 일반 호스트 OS 위에 응용프로그램처럼 동작합니다. 컨테이너는 호스트 커널을 공유해 경량이나 커널 취약점 시 컨테이너 탈옥 위험이 있습니다.",
        "keywords": "하이퍼바이저, Type 1, Type 2, VM Escape, 컨테이너 보안",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 6,
        "domain_id": 2,
        "title": "L2 스위치 ARP Spoofing 방어 — DAI 및 DHCP Snooping",
        "question_text": "내부 LAN 스위치 환경에서 공격자의 악의적인 ARP Spoofing(MITM) 공격과 비인가 사설 DHCP 서버 구동을 원천 차단하기 위해 연동 적용하는 스위치 보안 기능 조합은?",
        "code_or_log": "",
        "choices": [
            "DHCP Snooping 및 DAI(Dynamic ARP Inspection)",
            "STP PortFast 및 HSRP 우선순위 상향",
            "CDP 활성화 및 DTP Auto 협상",
            "RIP v1 브로드캐스트 및 Telnet VTY 허용"
        ],
        "answer_index": 0,
        "explanation": "스위치에서 **DHCP Snooping**으로 신뢰 포트(Trusted Port)의 정상 IP-MAC 바인딩 테이블을 구축하고, 이를 참조하는 **DAI(Dynamic ARP Inspection)**를 활성화하면 위조된 ARP 패킷을 스위치 포트 단에서 즉시 드롭합니다.",
        "keywords": "DAI, Dynamic ARP Inspection, DHCP Snooping, ARP Spoofing, L2 보안",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 7,
        "domain_id": 2,
        "title": "동적 라우팅 프로토콜 OSPF와 BGP 보안 위협",
        "question_text": "라우팅 보안에서 자율시스템(AS) 간 외부 라우팅을 담당하는 BGP가 악의적인 IP 대역 경로 탈취(BGP Hijacking) 공격에 취약한 근본 이유와 이를 검증하기 위한 표준 보안 기술은?",
        "code_or_log": "",
        "choices": [
            "BGP는 AS 간 경로 공고에 신뢰 기반을 두며, 공인 IP 소유권 및 경로 검증을 위해 RPKI(ROA) 기반 경로 오리진 검증을 사용한다.",
            "BGP는 UDP 520번 브로드캐스트로 동작하므로 WEP 암호화로 보호한다.",
            "BGP는 Hop Count 15 이상 차단 규칙이 있어 루프 공격이 원천 불가능하다.",
            "OSPF는 거리 벡터 방식이므로 MD5나 HMAC-SHA256 인증을 지원하지 않는다."
        ],
        "answer_index": 0,
        "explanation": "BGP(TCP 179)는 기본적으로 인접 AS의 경로 광고(Prefix)를 신뢰하는 구조라 오설정·악의적 BGP Hijacking에 노출될 수 있어, RPKI(자원 공개키 기반구조)와 ROA(Route Origin Authorization)로 IP 대역 공고 정당성을 검증합니다.",
        "keywords": "BGP Hijacking, RPKI, ROA, 라우팅 보안, TCP 179",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 8,
        "domain_id": 2,
        "title": "Snort 탐지 룰 옵션 offset · depth · distance 관계",
        "question_text": "Snort 룰 작성 시 페이로드 탐색 위치를 지정하는 옵션에 대한 설명으로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "`offset`과 `depth`는 직전 매칭된 content 위치를 기준으로 상대 오프셋을 지정한다.",
            "`distance`와 `within`은 패킷 페이로드 맨 처음(0바이트)부터의 절대 위치를 지정한다.",
            "`offset:4; depth:10;`은 페이로드 시작에서 4바이트를 건너뛴 위치부터 10바이트 범위 내를 검사한다.",
            "`nocase` 옵션은 정규표현식 pcre에서만 사용 가능하고 content에는 적용할 수 없다."
        ],
        "answer_index": 2,
        "explanation": "Snort에서 `offset`/`depth`는 페이로드 시작(0바이트) 기준 **절대 위치**, `distance`/`within`은 직전 `content` 매칭 종료 지점 기준 **상대 위치**를 의미합니다.",
        "keywords": "Snort 옵션, offset, depth, distance, within, nocase",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 9,
        "domain_id": 2,
        "title": "NAC 물리적 구성 — Inline vs Out-of-Band 비교",
        "question_text": "네트워크 접근제어(NAC) 솔루션의 구성 방식 중 네트워크 트래픽 경유 없이 스위치 미러링/ARP/802.1X 연동을 통해 비인가 단말을 제어하는 방식의 특징으로 옳은 것은?",
        "code_or_log": "",
        "choices": [
            "Out-of-Band 방식은 장비 장애 시에도 전체 네트워크 통신이 즉시 중단되지 않는(가용성 우수) 장점이 있다.",
            "Inline 방식은 패킷이 NAC를 경유하지 않으므로 L2 ARP 차단만 가능하다.",
            "802.1X 기반 NAC는 스위치나 인증서버(RADIUS) 없이도 모든 유선 단말을 자동 격리한다.",
            "Inline 방식은 기존 네트워크 토폴로지 변경이 전혀 불필요하다."
        ],
        "answer_index": 0,
        "explanation": "Out-of-Band(ARP 기반·Agent/802.1X)는 데이터 평면을 직접 가로막지 않아 네트워크 병목과 단일 장애점(SPOF) 위험이 적습니다. Inline 방식은 모든 트래픽을 직접 통과시켜 강력한 차단이 가능하나 장애·성능 영향을 고려한 Bypass 구성이 필요합니다.",
        "keywords": "NAC, Inline, Out-of-Band, 802.1X, RADIUS",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 10,
        "domain_id": 3,
        "title": "SSRF(Server-Side Request Forgery) 공격 원리와 방어",
        "question_text": "웹 서버가 사용자가 전달한 URL 입력을 검증 없이 서버 내부에서 직접 요청(fetch)하도록 구현된 경우, 공격자가 `http://169.254.169.254/latest/meta-data/` 등 내부망·클라우드 메타데이터 자원에 접근하는 취약점은?",
        "code_or_log": "",
        "choices": [
            "CSRF (Cross-Site Request Forgery)",
            "SSRF (Server-Side Request Forgery)",
            "Clickjacking (UI Redressing)",
            "HTTP Parameter Pollution"
        ],
        "answer_index": 1,
        "explanation": "SSRF(서버 측 요청 위조)는 공격자 브라우저가 아닌 **취약한 웹 서버 자신**이 내부망 IP(127.0.0.1, 10.x, 192.168.x)나 클라우드 IMDS 메타데이터 주소를 호출하게 만드는 취약점입니다. 도메인/IP 화이트리스트 검증과 사설 IP 대역 차단, IMDSv2 강제로 방어합니다.",
        "keywords": "SSRF, 서버 측 요청 위조, IMDSv2, 169.254.169.254, 화이트리스트",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 11,
        "domain_id": 3,
        "title": "JWT(JSON Web Token) alg:none 및 서명 검증 취약점",
        "question_text": "세션리스 API 인증에 널리 쓰이는 JWT(JSON Web Token) 구조 및 보안 취약점에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "JWT는 마침표(`.`)로 구분된 Header, Payload, Signature 세 영역으로 구성된다.",
            "Header와 Payload는 Base64Url 인코딩되어 있을 뿐 암호화된 것이 아니므로 민감한 비밀번호 등을 넣으면 안 된다.",
            "서버가 Header의 `alg: none`을 허용하면 서명 검증 없이 토큰 페이로드가 변조될 수 있다.",
            "JWT Signature 검증 시 알고리즘을 고정하지 않아도 클라이언트가 보낸 `alg` 값을 그대로 신뢰하는 것이 안전하다."
        ],
        "answer_index": 3,
        "explanation": "서버는 반드시 허용할 서명 알고리즘(예: RS256 또는 HS256)을 서버 측에서 명시적으로 고정 검증해야 하며, 클라이언트 토큰의 `alg` 헤더를 그대로 믿으면 `alg: none` 우회나 공개키를 대칭키로 악용하는 키 혼동(Algorithm Confusion) 공격에 당합니다.",
        "keywords": "JWT, alg:none, Base64Url, 서명 검증, API 보안",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 12,
        "domain_id": 3,
        "title": "Cookie SameSite 속성별 CSRF 방어 동작",
        "question_text": "웹 브라우저의 쿠키 속성 중 Cross-Site 요청 시 쿠키 자동 전송 여부를 통제해 CSRF 공격을 완화하는 `SameSite` 속성에 대한 설명으로 옳은 것은?",
        "code_or_log": "",
        "choices": [
            "`SameSite=Strict`는 외부 사이트 링크 클릭이나 GET 이동을 포함한 모든 크로스 사이트 요청에서 쿠키를 전송하지 않는다.",
            "`SameSite=Lax`는 POST 폼 전송뿐 아니라 모든 CORS 요청에서도 항상 쿠키를 전송한다.",
            "`SameSite=None`은 HTTP 평문 연결에서도 `Secure` 속성 없이 항상 동작한다.",
            "`SameSite` 속성을 설정하면 XSS 공격으로 인한 `document.cookie` 탈취까지 모두 차단된다."
        ],
        "answer_index": 0,
        "explanation": "`SameSite=Strict`는 모든 타 사이트 발 요청에 쿠키를 차단해 CSRF 방어력이 가장 높고, `Lax`(최신 브라우저 기본값)는 안전한 최상위 네비게이션(링크 클릭 `<a>` GET)만 허용합니다. `SameSite=None`은 반드시 `Secure`와 함께 써야 하며, XSS 쿠키 탈취 방지는 `HttpOnly` 역할입니다.",
        "keywords": "SameSite, CSRF, Strict, Lax, HttpOnly",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 13,
        "domain_id": 4,
        "title": "블록 암호 운영 모드 — ECB · CBC · CTR · GCM",
        "question_text": "대칭키 블록 암호 운영 모드 중 카운터 모드(CTR) 기반 병렬 암호화에 GHASH 기반 인증 태그 생성을 결합해 기밀성과 무결성(인증)을 동시에 제공하는 인증 암호화(AEAD) 모드는?",
        "code_or_log": "",
        "choices": [
            "ECB (Electronic Codebook)",
            "CBC (Cipher Block Chaining)",
            "OFB (Output Feedback)",
            "GCM (Galois/Counter Mode)"
        ],
        "answer_index": 3,
        "explanation": "GCM(AES-GCM)은 CTR 모드 암호화와 유한체(Galois Field) 곱셈 기반 GHASH 인증을 결합한 대표적 AEAD(Authenticated Encryption with Associated Data) 모드로, TLS 1.2/1.3의 표준 스위트에 널리 채택되어 있습니다.",
        "keywords": "블록 암호 운영모드, AES-GCM, AEAD, ECB, CBC, CTR",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 14,
        "domain_id": 4,
        "title": "AES(Rijndael) 라운드 변환 4단계 연산",
        "question_text": "128비트 블록 크기를 사용하는 AES(Advanced Encryption Standard) 암호화 한 라운드에서 수행되는 4가지 기본 연산(마지막 라운드 제외)으로 올바르게 짝지어진 것은?",
        "code_or_log": "",
        "choices": [
            "SubBytes - ShiftRows - MixColumns - AddRoundKey",
            "IP 치환 - 확장 P-box - S-box - 키 XOR",
            "모듈러 2^16 덧셈 - 모듈러 곱셈 - XOR - 회전",
            "압축 치환 - 좌우 분할 - 페이스텔 F함수 - 스왑"
        ],
        "answer_index": 0,
        "explanation": "AES는 페이스텔 구조가 아닌 SPN(Substitution-Permutation Network) 구조로 SubBytes(비선형 치환) -> ShiftRows(행 이동) -> MixColumns(열 혼합) -> AddRoundKey(라운드키 XOR) 4단계를 반복합니다(마지막 라운드는 MixColumns 생략).",
        "keywords": "AES, SPN 구조, SubBytes, ShiftRows, MixColumns, AddRoundKey",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 15,
        "domain_id": 4,
        "title": "RSA 공개키 암호 생성 수식 및 수학적 안전성",
        "question_text": "RSA 공개키 암호 알고리즘에서 두 소수 p=3, q=11을 선택해 n=33, φ(n)=(p-1)(q-1)=20일 때 공개키 지수 e=3에 대응하는 개인키 지수 d (e·d ≡ 1 mod φ(n))의 값은?",
        "code_or_log": "",
        "choices": [
            "3",
            "7",
            "11",
            "17"
        ],
        "answer_index": 1,
        "explanation": "`e × d ≡ 1 (mod 20)`을 만족하는 d를 구하면 `3 × 7 = 21 ≡ 1 (mod 20)`이므로 개인키 지수 `d = 7`입니다. RSA의 안전성은 큰 합성수 `n = p × q`의 소인수분해 난이도에 기반합니다.",
        "keywords": "RSA, 오일러 피 함수, 공개키 암호, 소인수분해, 모듈러 역원",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 16,
        "domain_id": 4,
        "title": "Diffie-Hellman 키 교환과 중간자 공격(MITM)",
        "question_text": "최초의 공개키 키 교환 프로토콜인 디피-헬만(Diffie-Hellman)에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "이산대수 문제의 계산적 어려움에 안전성 기반을 두고 있다.",
            "사전에 비밀키를 공유하지 않은 두 사용자가 공개 채널을 통해 공통 세션키를 합의할 수 있다.",
            "자체적인 송수신자 신원 인증 메커니즘을 포함하지 않아 중간자 공격(MITM)에 취약할 수 있다.",
            "키 교환뿐 아니라 대용량 파일 직접 암·복호화와 전자서명 전용 표준으로 개발되었다."
        ],
        "answer_index": 3,
        "explanation": "디피-헬만(DH)은 이산대수 문제 기반 **비밀 키 합의(Key Agreement)** 전용 프로토콜로, 데이터 직접 암호화나 전자서명을 제공하지 않으며 MITM 방어를 위해 전자서명(RSA/ECDSA) 인증과 결합(DHE/ECDHE)해 사용합니다.",
        "keywords": "Diffie-Hellman, 이산대수, 키 합의, MITM, ECDHE",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 17,
        "domain_id": 4,
        "title": "해시 함수 3대 안전성 요구조건 및 생일 공격",
        "question_text": "암호화 해시 함수의 3대 안전성 요구조건 중 '동일한 해시값을 생성하는 임의의 서로 다른 두 입력 메시지 m1 ≠ m2를 찾는 것이 계산상 불가능해야 하는 성질'과 이를 공략하는 공격 복잡도(출력 길이 n비트)의 연결로 옳은 것은?",
        "code_or_log": "",
        "choices": [
            "역상 저항성 / 2^n",
            "제2역상 저항성 / 2^n",
            "강한 충돌 저항성 / 2^(n/2) (생일 공격)",
            "일방향성 / n^2"
        ],
        "answer_index": 2,
        "explanation": "충돌 저항성(Collision Resistance, 강한 충돌 회피)은 임의의 두 입력 충돌쌍 `(m1, m2)`를 찾는 성질이며, 생일 패러독스(Birthday Attack)에 의해 전수조사 `2^n`이 아닌 제곱근 수준인 약 **`2^(n/2)`** 연산으로 충돌쌍을 찾을 수 있어 해시 출력은 최소 256비트(SHA-256 이상)가 요구됩니다.",
        "keywords": "해시 함수, 충돌 저항성, 역상 저항성, 생일 공격, 2^(n/2)",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 18,
        "domain_id": 4,
        "title": "전자봉투(Digital Envelope) 하이브리드 암호화",
        "question_text": "송신자가 대용량 기밀 문서를 효율적이면서도 안전하게 수신자에게 전송하기 위해 사용하는 '전자봉투(Digital Envelope)' 방식의 정확한 동작 절차는?",
        "code_or_log": "",
        "choices": [
            "원본 문서는 수신자 RSA 공개키로 직접 암호화하고, 대칭키는 송신자 개인키로 암호화한다.",
            "원본 문서는 일회용 대칭 세션키(AES 등)로 암호화하고, 그 세션키는 수신자의 공개키로 암호화해 함께 전송한다.",
            "원본 문서를 해시한 값만 공개키로 암호화하고 원문은 평문 전송한다.",
            "송수신자 모두 동일한 고정 공개키를 세션키로 사용해 스트림 암호화한다."
        ],
        "answer_index": 1,
        "explanation": "전자봉투는 처리 속도가 빠른 **대칭키 암호**로 대용량 평문을 암호화하고, 키 배송 문제를 해결하기 위해 짧은 대칭 세션키만 **수신자의 공개키**로 암호화해 동봉하는 하이브리드 암호 구조입니다.",
        "keywords": "전자봉투, 하이브리드 암호, 세션키, 대칭키, 공개키",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 19,
        "domain_id": 4,
        "title": "디지털 포렌식 5대 기본 원칙 (연계보관성 등)",
        "question_text": "디지털 증거가 법정에서 증거 능력을 인정받기 위해 준수해야 하는 디지털 포렌식 5대 원칙 중 '증거의 수집·이동·보관·분석·법정 제출 전 과정에서 담당자와 시간·변경 이력을 누락 없이 기록·유지해야 하는 원칙'은?",
        "code_or_log": "",
        "choices": [
            "정당성의 원칙",
            "재현의 원칙",
            "신속성의 원칙",
            "연계보관성(Chain of Custody)의 원칙"
        ],
        "answer_index": 3,
        "explanation": "디지털 포렌식 5원칙: ① 정당성(적법 절차 영장) ② 재현성(동일 조건 동일 결과) ③ 신속성(휘발성 데이터 우선 확보) ④ 연계보관성(Chain of Custody — 증거 취급 이력 연속 추적) ⑤ 무결성(해시값·쓰기방지 검증).",
        "keywords": "디지털 포렌식 5원칙, 연계보관성, Chain of Custody, 무결성, 휘발성",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 20,
        "domain_id": 5,
        "title": "ISMS-P 인증 기준 영역 구성 및 유효기간",
        "question_text": "과학기술정보통신부와 개인정보보호위원회가 공동 고시하는 정보보호 및 개인정보보호 관리체계(ISMS-P) 인증 기준 및 제도에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "ISMS 인증 기준(관리체계 수립·운영 16개 + 보호대책 요구사항 64개 = 80개)에 개인정보 처리단계별 요구사항(21개/22개)을 추가해 구성된다.",
            "ISMS-P 인증을 취득한 경우 유효기간은 3년이며, 매년 1회 사후심사를 받아야 한다.",
            "정보통신망법상 정보통신서비스 부문 매출액 100억 원 이상이거나 일평균 이용자 100만 명 이상인 사업자 등은 ISMS 인증 의무 대상에 해당한다.",
            "한 번 ISMS-P 최초 심사에 합격하면 3년간 사후심사나 변경 보고 없이 영구 면제된다."
        ],
        "answer_index": 3,
        "explanation": "ISMS/ISMS-P 인증 유효기간은 **3년**이나, 인증 유지 기간 중 **매년 1회 이상 사후심사**를 통해 관리체계 운영 적정성을 지속 점검받아야 하며 3년 만료 전 갱신심사를 받아야 합니다.",
        "keywords": "ISMS-P, 인증 기준, 유효기간 3년, 사후심사, 의무대상",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 21,
        "domain_id": 5,
        "title": "개인정보 안전성 확보조치 기준 — 접속기록 보관·점검",
        "question_text": "개인정보의 안전성 확보조치 기준상 개인정보처리시스템 접속기록의 보관 기간 및 점검 주기에 관한 내용으로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "일반 개인정보처리시스템은 최소 1년 이상 보관하며, 5만 명 이상의 정보주체·고유식별정보·민감정보 처리 시 최소 2년 이상 보관하고 월 1회 이상 점검한다.",
            "모든 개인정보처리시스템은 규모와 무관하게 6개월만 보관하고 분기별 1회 점검한다.",
            "접속기록은 원가 절감을 위해 개인정보취급자 PC 로컬 폴더에 평문 텍스트로만 보관한다.",
            "다운로드 사유 확인 절차는 1,000만 명 이상 처리 기관에만 적용된다."
        ],
        "answer_index": 0,
        "explanation": "개정 통합된 개인정보 안전성 확보조치 기준(제8조)에 따라 접속기록은 **최소 1년 이상**(5만 명 이상·고유식별·민감정보 처리 시 **2년 이상**) 안전하게 위·변조 방지 보관해야 하며 **월 1회 이상** 점검하고 다운로드 사유를 확인해야 합니다.",
        "keywords": "안전성 확보조치 기준, 접속기록, 1년 이상, 2년 이상, 월 1회 점검",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 22,
        "domain_id": 5,
        "title": "개인정보 비식별 조치 프라이버시 보호 모델",
        "question_text": "개인정보 비식별 조치(익명처리) 과정에서 재식별 및 추론 공격을 막기 위해 적용하는 프라이버시 보호 모델에 대한 연결이 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "k-익명성: 동일한 준식별자 값을 갖는 레코드가 최소 k개 이상 존재하도록 하여 특정인 식별 확률을 1/k 이하로 제한",
            "l-다양성: 동일 동질 집합(Equivalence Class) 내 민감한 속성값이 최소 l개 이상의 서로 다른 값을 갖도록 하여 동질성·배경지식 공격 방어",
            "t-근접성: 동일 동질 집합 내 민감 정보 분포와 전체 데이터 분포 간의 차이가 임계치 t 이하가 되도록 하여 쏠림·유사성 공격 방어",
            "차분 프라이버시: 모든 민감 속성을 무조건 암호화하지 않고 평문 원본 그대로 외부 공개하는 방식"
        ],
        "answer_index": 3,
        "explanation": "차분 프라이버시(Differential Privacy)는 통계 질의 응답에 수학적으로 정량화된 무작위 잡음(Noise)을 추가해 특정 개인 데이터의 포함 여부 자체를 추론할 수 없도록 보호하는 프라이버시 모델입니다.",
        "keywords": "비식별 조치, k-익명성, l-다양성, t-근접성, 차분 프라이버시",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 23,
        "domain_id": 5,
        "title": "공공기관 개인정보 영향평가(PIA) 의무 대상 기준",
        "question_text": "개인정보 보호법 제33조 및 동법 시행령 제35조에 따라 공공기관장이 신규·변경 개인정보파일 구축·운용 시 개인정보 영향평가(PIA)를 의무적으로 수행해야 하는 대상 기준에 해당하지 않는 것은?",
        "code_or_log": "",
        "choices": [
            "민감정보 또는 고유식별정보를 포함하는 개인정보파일로서 5만 명 이상 정보주체 개인정보 처리",
            "다른 개인정보파일과 연계·연동하려는 개인정보파일로서 구축·운용 대상 정보주체 수가 50만 명 이상",
            "구축·운용하거나 변경하려는 단일 개인정보파일로서 정보주체 수가 100만 명 이상",
            "직원 수 10명 미만의 소규모 내부 근태 기록용 100명 이하 개인정보파일"
        ],
        "answer_index": 3,
        "explanation": "공공기관 PIA 의무 대상은 ① 민감/고유식별 5만 명 이상 ② 연계·연동 50만 명 이상 ③ 단일 파일 100만 명 이상입니다.",
        "keywords": "PIA, 개인정보 영향평가, 5만명, 50만명, 100만명, 공공기관",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 24,
        "domain_id": 5,
        "title": "개인정보 복구 불가능한 파기 방법",
        "question_text": "개인정보 보호법 시행령 제16조에 따른 보유기간 경과 또는 처리목적 달성 시 개인정보 파기 방법으로 적절하지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "전자적 파일 형태인 경우 복원이 불가능한 방법으로 영구 삭제(덮어쓰기·로우레벨 포맷 등)",
            "종이 문서 등 기록물·인쇄물인 경우 파쇄 또는 소각",
            "일부 항목만 삭제하기 어려운 전자파일의 경우 개인정보가 완전히 복원되지 않도록 별도 보안 조치 또는 매체 물리 파기",
            "PC 휴지통으로 이동 후 Windows 탐색기에서 숨김 속성만 설정하여 보관"
        ],
        "answer_index": 3,
        "explanation": "휴지통 이동이나 파일 숨김·단순 삭제(포인터 제거)는 데이터 복구 소프트웨어로 손쉽게 원복 가능하므로 적법한 영구 삭제 파기 조치가 아닙니다.",
        "keywords": "개인정보 파기, 영구 삭제, 소각, 파쇄, 제16조",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 4,
        "question_no": 25,
        "domain_id": 5,
        "title": "정량적 위험분석 ALE · SLE 산출",
        "question_text": "자산가치(AV)가 5,000만 원이고, 특정 보안 사고 시 예상 피해 비율(노출계수 EF)이 60%(0.6), 연간 발생률(ARO)이 0.5일 때 연간 예상 손실액(ALE)은 얼마인가?",
        "code_or_log": "",
        "choices": [
            "1,000만 원",
            "1,500만 원",
            "2,500만 원",
            "3,000만 원"
        ],
        "answer_index": 1,
        "explanation": "단일 예상 손실액 `SLE = AV × EF = 5,000만 × 0.6 = 3,000만 원`, 연간 예상 손실액 `ALE = SLE × ARO = 3,000만 × 0.5 = 1,500만 원`입니다.",
        "keywords": "정량적 위험분석, SLE, ALE, EF, ARO, 자산가치",
        "source": "학습은행 (공식 출제기준·필기요약집 기반)"
    },
    {
        "round_id": 5,
        "question_no": 1,
        "domain_id": 1,
        "title": "최신 Linux pam_faillock.so 계정 잠금 관리",
        "question_text": "RHEL 8/9 및 Ubuntu 22.04 이상 최신 리눅스에서 폐지된 `pam_tally2`를 대체해 무차별 대입 로그인 실패 시 계정을 잠그는 모듈과 잠금 해제 명령어로 올바르게 짝지어진 것은?",
        "code_or_log": "",
        "choices": [
            "pam_faillock.so / faillock --user <계정> --reset",
            "pam_pwquality.so / passwd -d <계정>",
            "pam_nologin.so / chage -E 0 <계정>",
            "pam_wheel.so / userdel -r <계정>"
        ],
        "answer_index": 0,
        "explanation": "최신 Linux PAM 표준은 `pam_faillock.so` (`preauth`, `authfail` 단계)이며 `/etc/security/faillock.conf`에서 전역 설정하고 `faillock --user <계정> --reset`으로 잠금을 조회·해제합니다.",
        "keywords": "pam_faillock, faillock --reset, PAM, 계정 잠금, RHEL 9",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 2,
        "domain_id": 1,
        "title": "Windows LSASS 메모리 보호 및 Credential Guard",
        "question_text": "Windows 환경에서 `mimikatz` 등의 도구가 `lsass.exe` 프로세스 메모리에 접근해 NTLM 해시·Kerberos 티켓을 덤프(Pass-the-Hash)하는 것을 방지하기 위한 최신 방어 기술은?",
        "code_or_log": "",
        "choices": [
            "VBS 기반 Credential Guard 및 LSA 보호(RunAsPPL)",
            "SMB v1 프로토콜 강제 활성화",
            "NetBIOS over TCP/IP 브로드캐스트 허용",
            "Guest 계정 Administrators 그룹 편입"
        ],
        "answer_index": 0,
        "explanation": "Windows Defender Credential Guard는 가상화 기반 보안(VBS) 격리 컨테이너에 비밀 자격증명을 보관하며, LSA Protected Process Light(`RunAsPPL=1`)는 비인가 프로세스의 `lsass.exe` 메모리 읽기·주입을 차단합니다.",
        "keywords": "Credential Guard, LSASS, RunAsPPL, Mimikatz 방어, Windows 보안",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 3,
        "domain_id": 1,
        "title": "C언어 포맷 스트링 취약점(%n) 및 시큐어코딩",
        "question_text": "다음 C언어 코드에서 공격자가 `%x %x %n`과 같은 문자열을 입력해 스택 메모리를 읽거나 임의 주소 값을 변조할 수 있는 지점과 올바른 시큐어코딩 수정 코드는?\n`char buf[128]; fgets(buf, sizeof(buf), stdin); printf(buf);`",
        "code_or_log": "",
        "choices": [
            "포맷 스트링 취약점 — `printf(\"%s\", buf);` 또는 `fputs(buf, stdout);`로 수정",
            "정수 오버플로우 — `sizeof(buf)`를 `-1`로 변경",
            "널 포인터 역참조 — `fgets` 대신 `gets(buf)` 사용",
            "SQL 삽입 — `sprintf(buf, \"%s\", buf)` 사용"
        ],
        "answer_index": 0,
        "explanation": "`printf(buf)`처럼 사용자 입력 변수를 첫 번째 포맷 인자로 직접 넘기면 `%x` 메모리 누출 및 `%n` 임의 메모리 쓰기(Format String Bug)가 가능하므로 반드시 `printf(\"%s\", buf)` 형태로 포맷 상수를 분리해야 합니다.",
        "keywords": "포맷 스트링, printf(%s), %x, %n, C 시큐어코딩",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 4,
        "domain_id": 1,
        "title": "Linux systemd/journald 및 auditd 감사 로그",
        "question_text": "최신 리눅스 시스템에서 `systemd` 기반 바이너리 저널 로그를 조회하는 명령어와, 파일 접근·시스템 콜 등 정밀 보안 감사 이벤트를 추적하는 데몬의 연결로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "journalctl / auditd (ausearch)",
            "dmesg / crond",
            "lastlog / xinetd",
            "netstat / cupsd"
        ],
        "answer_index": 0,
        "explanation": "`systemd-journald`는 `journalctl`(예: `journalctl -u sshd -f`)로 로그를 필터링 조회하며, 리눅스 커널 수준의 파일 무결성·명령어 실행 감사 규칙(`/etc/audit/rules.d/`)은 `auditd` 데몬과 `ausearch`로 관리합니다.",
        "keywords": "journalctl, systemd-journald, auditd, ausearch, 리눅스 로그",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 5,
        "domain_id": 2,
        "title": "Zero Trust Architecture(NIST SP 800-207) PDP/PEP",
        "question_text": "NIST SP 800-207 기반 제로트러스트 아키텍처(ZTA)의 핵심 논리 구성요소 중 사용자·단말의 신원·상태·위협 맥락을 평가해 접근 허용 여부를 최종 결정하는 제어 평면(Control Plane) 컴포넌트와, 이를 실제 통신 경로에서 집행하는 데이터 평면 컴포넌트의 연결로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "결정: PDP (Policy Decision Point) / 집행: PEP (Policy Enforcement Point)",
            "결정: PEP (Policy Enforcement Point) / 집행: PDP (Policy Decision Point)",
            "결정: NAT 게이트웨이 / 집행: DHCP 릴레이",
            "결정: DNS 리졸버 / 집행: BGP 라우터"
        ],
        "answer_index": 0,
        "explanation": "제로트러스트는 '절대 신뢰하지 말고 항상 검증하라(Never Trust, Always Verify)'를 원칙으로 하며, 제어 평면의 **PDP(정책엔진 PE + 정책관리자 PA)**가 동적 위험 기반으로 접근을 결정하고 데이터 평면의 **PEP**가 세션을 연결·차단합니다.",
        "keywords": "Zero Trust, ZTA, NIST SP 800-207, PDP, PEP",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 6,
        "domain_id": 2,
        "title": "WPA3 무선랜 보안 SAE 인증 프로토콜",
        "question_text": "WPA2의 PSK 4-Way Handshake 오프라인 사전 공격(KRACK 등) 취약점을 보완하기 위해 WPA3-Personal에 도입된 전방향 비밀성(Forward Secrecy) 기반 키 교환 프로토콜은?",
        "code_or_log": "",
        "choices": [
            "SAE (Simultaneous Authentication of Equals / Dragonfly)",
            "RC4-TKIP (Temporal Key Integrity Protocol)",
            "WEP Shared Key 40-bit",
            "PPTP MS-CHAPv1"
        ],
        "answer_index": 0,
        "explanation": "WPA3는 기존 PSK 대신 **SAE(Simultaneous Authentication of Equals)** 핸드셰이크를 도입하여 오프라인 사전 공격(Dictionary Attack)을 차단하고 전방향 비밀성(Forward Secrecy) 및 관리 프레임 보호(PMF)를 필수 적용합니다.",
        "keywords": "WPA3, SAE, Dragonfly, Forward Secrecy, 무선랜 보안",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 7,
        "domain_id": 2,
        "title": "SIEM과 SOAR 보안관제 자동화 차이",
        "question_text": "현대 보안관제센터(SOC)에서 활용되는 SIEM과 SOAR 솔루션의 역할을 비교 설명한 것으로 가장 옳은 것은?",
        "code_or_log": "",
        "choices": [
            "SIEM은 이기종 로그 수집·상관분석·위협 탐지 및 경보 생성에 초점을 두고, SOAR는 탐지된 경보에 대해 사전 정의된 플레이북(Playbook)으로 위협 정보 조회·IP 차단 등 대응을 오케스트레이션·자동화한다.",
            "SOAR는 로그 저장만 담당하고 SIEM은 방화벽 정책 자동 삭제만 수행한다.",
            "SOAR 도입 시 방화벽과 EDR·백신 등 모든 보안장비를 완전히 철거해야 한다.",
            "SIEM과 SOAR는 둘 다 L2 스위치 VLAN 태그 분할 전용 하드웨어이다."
        ],
        "answer_index": 0,
        "explanation": "SIEM(Security Information and Event Management)이 가시성 확보·로그 상관분석·탐지 중심이라면, SOAR(Security Orchestration, Automation, and Response)는 플레이북 기반으로 위협 인텔리전스 보강과 자동 차단·티켓 발행을 연계해 관제 MTTR을 단축합니다.",
        "keywords": "SIEM, SOAR, Playbook, SOC, 보안관제 자동화",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 8,
        "domain_id": 3,
        "title": "XXE(XML External Entity) Injection 방어 대책",
        "question_text": "웹 서버의 XML 파서가 `<!DOCTYPE ...><!ENTITY xxe SYSTEM \"file:///etc/passwd\">` 구문을 해석해 내부 파일이나 내부 HTTP 자원이 노출되는 XXE 취약점의 가장 근본적인 방어 대책은?",
        "code_or_log": "",
        "choices": [
            "XML 파서 설정에서 DTD(Document Type Definition) 처리 및 외부 엔티티(External Entity) 로딩 기능을 비활성화한다.",
            "XML 루트 태그 이름만 `<html>`로 변경한다.",
            "웹 서버의 `robots.txt`에 `Disallow: /xml`을 추가한다.",
            "JavaScript `document.cookie`에 HttpOnly만 설정한다."
        ],
        "answer_index": 0,
        "explanation": "XXE Injection은 XML 파서 라이브러리 초기화 시 `disallow-doctype-decl=true`, `external-general-entities=false`, `external-parameter-entities=false` 옵션을 설정해 DTD와 외부 개체 해석 자체를 끄는 것이 근본 대응입니다.",
        "keywords": "XXE, XML External Entity, DTD 비활성화, OWASP Top 10",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 9,
        "domain_id": 3,
        "title": "API 보안 — BOLA(IDOR) 취약점 원인과 방어",
        "question_text": "OWASP API Security Top 10에서 1위로 꼽히는 BOLA(Broken Object Level Authorization, 객체 수준 인가 깨짐 / IDOR) 공격을 방어하기 위한 올바른 조치는?",
        "code_or_log": "",
        "choices": [
            "API 엔드포인트(`/api/orders/{order_id}`) 호출 시 매 요청마다 서버 세션·JWT의 현재 로그인 사용자와 대상 객체 소유권·권한 일치 여부를 검증한다.",
            "GET 요청 대신 POST 요청으로만 파라미터를 전송하면 인가 검증이 필요 없다.",
            "객체 ID를 Base64로 인코딩해 전달하면 인가 우회가 원천 불가능하다.",
            "HTTP 응답 헤더에 `X-Powered-By` 버전 정보만 숨긴다."
        ],
        "answer_index": 0,
        "explanation": "BOLA/IDOR은 URL·바디의 식별자(`order_id=1002`)를 타인의 ID로 변경했을 때 접근이 허용되는 취약점입니다. 단순 난독화(Base64)나 메서드 변경으로는 막을 수 없으며, 서버 측에서 반드시 객체 소유권·권한 검사(Object-level Authorization)를 수행해야 합니다.",
        "keywords": "OWASP API Top 10, BOLA, IDOR, 객체 수준 인가, API 보안",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 10,
        "domain_id": 3,
        "title": "Nginx 웹서버 보안 강화 헤더 및 설정",
        "question_text": "Nginx 웹 서버 보안 강화(`/etc/nginx/nginx.conf`) 설정에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "`server_tokens off;` 설정으로 HTTP Server 헤더와 오류 페이지의 Nginx 버전 노출을 차단한다.",
            "`autoindex off;` 설정으로 인덱스 파일이 없는 디렉터리의 파일 목록 노출(리스팅)을 방지한다.",
            "`add_header X-Frame-Options \"SAMEORIGIN\" always;` 설정으로 Clickjacking 공격을 완화한다.",
            "`ssl_protocols SSLv3 TLSv1;` 설정을 권장하여 구형 취약 프로토콜 호환성을 최우선으로 보장한다."
        ],
        "answer_index": 3,
        "explanation": "SSLv3, TLS 1.0, TLS 1.1은 POODLE·BEAST 등 심각한 암호 취약점이 존재하므로 반드시 비활성화하고 **`ssl_protocols TLSv1.2 TLSv1.3;`**만 허용해야 합니다.",
        "keywords": "Nginx, server_tokens off, autoindex off, TLSv1.3, X-Frame-Options",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 11,
        "domain_id": 4,
        "title": "양자내성암호(PQC) 전환 배경 및 NIST 표준",
        "question_text": "양자컴퓨터(Shor 알고리즘 등)의 등장으로 소인수분해·이산대수 기반 기존 공개키 암호(RSA·ECC)가 무력화될 위험에 대비해, 격자 기반(Lattice-based) 수학 문제 등으로 NIST가 표준화(ML-KEM, ML-DSA 등)를 추진 중인 차세대 암호 체계는?",
        "code_or_log": "",
        "choices": [
            "양자내성암호 (PQC, Post-Quantum Cryptography)",
            "DES 3중 대칭암호 (3DES)",
            "MD5 다이제스트",
            "RC4 스트림 암호"
        ],
        "answer_index": 0,
        "explanation": "양자컴퓨터의 Shor 알고리즘은 RSA·ECC·DH를 다항시간 내에 해독할 수 있으므로, 고전 컴퓨터에서 동작하면서도 양자컴퓨터 공격에 안전한 격자·코드·해시 기반 **양자내성암호(PQC: NIST FIPS 203 ML-KEM, FIPS 204 ML-DSA, FIPS 205 SLH-DSA)** 전환이 진행 중입니다.",
        "keywords": "PQC, 양자내성암호, Shor 알고리즘, ML-KEM, ML-DSA, 격자 기반",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 12,
        "domain_id": 4,
        "title": "PKI 인증서 폐지 확인 — CRL vs OCSP Stapling",
        "question_text": "공개키 기반구조(PKI)에서 만료 전 폐지된 인증서 상태를 검증하는 OCSP 방식의 접속 지연과 사용자 방문 사이트 프라이버시 노출 문제를 개선하기 위해, 웹 서버가 CA의 서명된 OCSP 응답을 주기적으로 캐싱해 TLS 핸드셰이크 시 클라이언트에게 직접 함께 전달하는 기술은?",
        "code_or_log": "",
        "choices": [
            "OCSP Stapling",
            "CRL Full Download",
            "ARP Gratuitous",
            "DNS Zone Transfer"
        ],
        "answer_index": 0,
        "explanation": "OCSP Stapling은 클라이언트가 매번 CA의 OCSP 서버에 별도 질의하지 않고, 웹 서버가 CA로부터 시간 제한 서명(Timestamped OCSP Response)을 미리 받아 TLS 연결 시 동봉해 성능을 높이고 프라이버시를 보호합니다.",
        "keywords": "OCSP Stapling, PKI, CRL, OCSP, TLS 핸드셰이크",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 13,
        "domain_id": 4,
        "title": "Bell-LaPadula(기밀성) vs Biba(무결성) 모델 비교",
        "question_text": "강제적 접근통제(MAC) 모델인 Bell-LaPadula(BLP)와 Biba 모델의 보안 규칙 비교로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "BLP는 기밀성 중심(No Read Up / No Write Down)이고, Biba는 무결성 중심(No Read Down / No Write Up)이다.",
            "BLP는 무결성 중심(No Read Down / No Write Up)이고, Biba는 기밀성 중심(No Read Up / No Write Down)이다.",
            "BLP와 Biba 모두 데이터 가용성(Availability)만을 최우선으로 보장한다.",
            "BLP 모델에서는 낮은 등급 주체가 높은 등급 객체의 기밀 문서를 자유롭게 읽을 수 있다."
        ],
        "answer_index": 0,
        "explanation": "BLP는 기밀 정보의 하향 유출을 막기 위해 No Read Up(Simple Security) · No Write Down(*-Property)을 따르고, Biba는 저신뢰 데이터의 상향 오염을 막기 위해 No Read Down(Simple Integrity) · No Write Up(*-Integrity)을 적용합니다.",
        "keywords": "Bell-LaPadula, BLP, Biba, MAC, 기밀성, 무결성",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 14,
        "domain_id": 4,
        "title": "타원곡선 암호(ECC)의 키 길이 효율성",
        "question_text": "타원곡선 암호(ECC, Elliptic Curve Cryptography)가 RSA·DSA 등 기존 공개키 암호 대비 모바일·IoT 등 저전력 환경에서 각광받는 핵심 이유에 대한 설명으로 옳은 것은?",
        "code_or_log": "",
        "choices": [
            "타원곡선 위 이산대수 문제의 난이도가 높아 RSA 2048~3072비트에 준하는 보안 강도를 ECC 224~256비트 수준의 훨씬 짧은 키로 달성할 수 있다.",
            "ECC는 대칭키 블록 암호이므로 키 교환 없이 단일 고정 56비트 키만 사용한다.",
            "ECC는 해시 함수이므로 복호화 자체가 원천적으로 불가능하다.",
            "ECC는 양자컴퓨터의 Shor 알고리즘에 대해 완벽한 수학적 내성을 가진다."
        ],
        "answer_index": 0,
        "explanation": "ECC는 256비트 키로 RSA 3072비트와 대등한 안전성(128비트 보안 수준)을 제공하여 연산량·메모리·대역폭 소모가 크게 적습니다. (단, ECC 역시 이산대수 기반이므로 양자컴퓨터 시대에는 PQC 전환 대상입니다.)",
        "keywords": "ECC, 타원곡선 암호, 키 길이, ECDHE, ECDSA",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 15,
        "domain_id": 4,
        "title": "HMAC(키 기반 메시지 인증 코드) 동작 구조",
        "question_text": "메시지 무결성과 송신자 인증을 제공하기 위해 대칭 비밀키와 암호화 해시 함수(SHA-256 등)를 결합하여 메시지 인증 코드(MAC)를 생성하는 표준 방식은?",
        "code_or_log": "",
        "choices": [
            "HMAC (Keyed-Hash Message Authentication Code)",
            "Base64 Encoding",
            "Diffie-Hellman Public Key",
            "CRC-32 Checksum"
        ],
        "answer_index": 0,
        "explanation": "HMAC(`RFC 2104`)은 `H((K⊕opad) || H((K⊕ipad) || M))` 형태로 비밀키와 이중 해싱을 수행하여 길이 확장 공격(Length Extension Attack)에 안전하게 메시지 무결성과 공유 키 기반 인증을 제공합니다(단, 대칭키 공유 특성상 제3자 부인방지는 불가).",
        "keywords": "HMAC, MAC, SHA-256, 무결성, 길이 확장 공격",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 16,
        "domain_id": 4,
        "title": "Kerberos 티켓 발급 흐름 (AS -> TGT -> TGS -> Service)",
        "question_text": "Kerberos 인증 프로토콜에서 사용자가 실제 응용 서버(File/Web Server)에 접근하기 위해 KDC와 상호작용하는 순서로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "① 인증서버(AS) 인증 요청 및 TGT 발급 -> ② 티켓부여서버(TGS)에 TGT 제출 및 서비스 티켓(ST) 발급 -> ③ 서비스 서버에 ST 제시 후 접근",
            "① 서비스 서버에 평문 비밀번호 전송 -> ② TGS가 공개키 폐기목록 조회 -> ③ AS에 연결 종료",
            "① TGS에 먼저 접근해 마스터키 생성 -> ② AS에 TGT 반납 -> ③ ICMP Echo 응답 대기",
            "① 클라이언트가 스스로 TGT 서명 생성 -> ② 서버가 클라이언트 비밀번호 조회"
        ],
        "answer_index": 0,
        "explanation": "Kerberos는 AS로부터 티켓 부여 티켓(TGT)을 발급받은 뒤, TGS에 TGT와 인증자(Authenticator)를 제시해 특정 대상 서버용 서비스 티켓(ST)을 얻어 최종 서비스 서버와 상호 인증합니다.",
        "keywords": "Kerberos, KDC, AS, TGT, TGS, ST",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 17,
        "domain_id": 5,
        "title": "개정 개인정보보호법 72시간 유출 통지·신고 기준",
        "question_text": "2023년 전면 개정된 개인정보 보호법(제34조 및 시행령)에 따라 개인정보 유출 사실을 알게 되었을 때 정보주체 통지 및 개인정보보호위원회·KISA 신고 의무 기한과 신고 대상 규모 기준으로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "유출을 알게 된 때부터 72시간 이내 통지·신고 (신고 의무 대상: 1,000명 이상 정보주체 유출, 민감·고유식별정보 유출 등)",
            "유출을 알게 된 때부터 5일 이내 통지·신고 (신고 의무 대상: 1만 명 이상만 해당)",
            "유출 발생일로부터 30일 이내 월말 일괄 보고",
            "공공기관에 한해 14일 이내 내부 보고만 수행"
        ],
        "answer_index": 0,
        "explanation": "개정 개인정보 보호법은 구법의 '5일 이내'를 **72시간 이내**로 단축·일원화하였고, 1,000명 이상의 개인정보 유출 또는 민감정보·고유식별정보 유출 시(외부 불법 접근 포함 시행령 요건) 72시간 내 신고하도록 규정합니다.",
        "keywords": "개인정보 유출, 72시간, 1000명 이상, 개인정보보호법 제34조, KISA",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 18,
        "domain_id": 5,
        "title": "개정 정보통신망법 침해사고 24시간 최초 신고",
        "question_text": "2024년 개정 시행된 정보통신망 이용촉진 및 정보보호 등에 관한 법률(제48조의3 및 시행령)에 따라 정보통신서비스 제공자가 해킹 등 침해사고 발생을 알게 된 때 과학기술정보통신부장관 또는 KISA에 최초 신고해야 하는 기한은?",
        "code_or_log": "",
        "choices": [
            "인지한 때부터 24시간 이내",
            "인지한 때부터 7일 이내",
            "사고 원인 최종 규명 완료 후 30일 이내",
            "반기별 정기 보고 시 일괄 제출"
        ],
        "answer_index": 0,
        "explanation": "개정 정보통신망법은 기존 '발생 즉시'라는 모호한 규정을 **침해사고 발생을 알게 된 때부터 24시간 이내** 최초 신고로 구체화하고 미신고·지연신고 과태료 부과 근거를 명확히 했습니다.",
        "keywords": "정보통신망법, 침해사고 신고, 24시간, 제48조의3, KISA",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 19,
        "domain_id": 5,
        "title": "가명정보 5단계 처리 절차 및 안전조치 의무",
        "question_text": "개인정보 보호법상 통계 작성·과학적 연구·공익적 기록보존 목적으로 동의 없이 활용 가능한 '가명정보'에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "가명정보는 추가 정보의 사용 없이는 특정 개인을 알아볼 수 없도록 처리한 정보다.",
            "특정 개인을 알아보기 위한 목적으로 가명정보를 재식별 처리하는 것은 금지된다.",
            "가명정보와 추가 정보(원래 상태로 복원하기 위한 정보)는 반드시 같은 DB 테이블에 통합 저장해야 한다.",
            "다른 개인정보처리자 간 가명정보 결합은 개인정보보호위원회 또는 관계 중앙행정기관이 지정한 결합전문기관을 통해 수행한다."
        ],
        "answer_index": 2,
        "explanation": "가명정보의 안전성 확보조치를 위해 가명정보와 복원에 필요한 **추가 정보는 반드시 물리적·논리적으로 분리 보관**하고 접근 권한을 구분 통제해야 합니다.",
        "keywords": "가명정보, 추가 정보 분리 보관, 재식별 금지, 결합전문기관, 데이터 3법",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 20,
        "domain_id": 5,
        "title": "자동화된 결정에 대한 정보주체의 거부권·설명요구권",
        "question_text": "2023년 개정 개인정보 보호법 제37조의2에 신설되어 AI·알고리즘 기반 신용평가·채용 등 완전히 자동화된 시스템에 의한 결정이 정보주체의 권리·의무에 중대한 영향을 미칠 때 정보주체가 행사할 수 있는 권리는?",
        "code_or_log": "",
        "choices": [
            "자동화된 결정에 대한 거부권 및 설명 등 요구권",
            "개인정보 처리위탁 무조건 금지권",
            "서비스 무료 무제한 이용 청구권",
            "내부 시스템 관리자 계정 발급 요구권"
        ],
        "answer_index": 0,
        "explanation": "개정 개인정보 보호법 제37조의2는 AI·빅데이터 기반 완전히 자동화된 결정에 대해 정보주체가 **거부하거나(예외 사유 제외), 인적 개입에 의한 재처리 및 결정 기준·절차 설명**을 요구할 수 있는 권리를 보장합니다.",
        "keywords": "자동화된 결정, 제37조의2, 설명요구권, 거부권, AI 개인정보",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 21,
        "domain_id": 5,
        "title": "CISO(정보보호 최고책임자) 지정·겸직 제한 기준",
        "question_text": "정보통신망법 제45조의3에 따른 정보보호 최고책임자(CISO) 지정 및 겸직 제한 제도에 대한 설명으로 옳지 않은 것은?",
        "code_or_log": "",
        "choices": [
            "일정 규모 이상의 정보통신서비스 제공자는 과기정통부장관에게 CISO 지정을 신고해야 한다.",
            "자산총액 5조 원 이상 등 일정 요건에 해당하는 대기업·대규모 정보통신서비스 제공자의 CISO는 다른 직무(CIO 등) 겸직이 금지된다.",
            "CISO는 정보보호관리체계 수립·취약점 분석·침해사고 예방·대응 등의 업무를 총괄한다.",
            "CISO는 반드시 전산 업무 경험이 전혀 없는 외부 마케팅 담당자로만 선임해야 한다."
        ],
        "answer_index": 3,
        "explanation": "정보통신망법상 CISO(임원급 지정 대상 포함)는 정보보호 또는 정보기술 분야의 일정 학력·경력 자격 요건을 충족해야 하며, 자산총액 5조 원 이상 등 기준 충족 시 전담 겸직 금지 의무가 적용됩니다.",
        "keywords": "CISO, 정보통신망법 제45조의3, 겸직 금지, 자격 요건",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 22,
        "domain_id": 5,
        "title": "주요정보통신기반시설 취약점 분석·평가 주기",
        "question_text": "정보통신기반 보호법상 주요정보통신기반시설로 지정된 기관의 관리기관 장이 수행해야 하는 취약점 분석·평가 주기에 관한 설명으로 옳은 것은?",
        "code_or_log": "",
        "choices": [
            "최초 지정된 후 6개월 이내에 실시하고, 이후 매년 1회 이상 정기적으로 취약점 분석·평가를 실시한다.",
            "최초 지정 시 1회만 수행하고 이후 영구 면제된다.",
            "5년마다 1회 임의 점검한다.",
            "침해사고가 실제로 발생한 뒤에만 사후 1회 점검한다."
        ],
        "answer_index": 0,
        "explanation": "정보통신기반 보호법 제9조 및 시행령에 따라 주요정보통신기반시설 지정 후 **6개월 이내** 최초 취약점 분석·평가를 실시하고, 이후 **매년 1회** 정기 취약점 분석·평가 및 보호대책 수립·제출을 의무 이행해야 합니다.",
        "keywords": "주요정보통신기반시설, 취약점 분석 평가, 6개월, 매년 1회, 정보통신기반보호법",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 23,
        "domain_id": 5,
        "title": "사이버 위기 경보 4단계 체계",
        "question_text": "국가사이버안전관리규정에 따라 국가적 사이버 공격 위험 수준을 알리기 위해 발령하는 사이버 위기 경보 4단계가 낮은 단계부터 순서대로 나열된 것은?",
        "code_or_log": "",
        "choices": [
            "관심 -> 주의 -> 경계 -> 심각",
            "주의 -> 관심 -> 경계 -> 심각",
            "경계 -> 주의 -> 관심 -> 심각",
            "경고 -> 위험 -> 비상 -> 마비"
        ],
        "answer_index": 0,
        "explanation": "평시(정상) 이후 사이버 위기 경보 4단계는 **관심(Blue) -> 주의(Yellow) -> 경계(Orange) -> 심각(Red)** 순서로 상향 발령됩니다.",
        "keywords": "사이버 위기 경보, 관심, 주의, 경계, 심각",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 24,
        "domain_id": 5,
        "title": "클라우드 보안인증제(CSAP) 상·중·하 등급제",
        "question_text": "공공기관에 민간 클라우드 서비스를 공급하기 위해 KISA가 평가·인증하는 클라우드 보안인증제(CSAP)의 개편된 보안 등급 체계 구분으로 올바른 것은?",
        "code_or_log": "",
        "choices": [
            "상(기밀·민감 핵심 시스템) / 중(비공개 업무자료 포함 시스템) / 하(개인정보 없는 공개 데이터 중심 시스템) 3등급 체계",
            "1급 / 2급 / 3급 물리망 전용 단일 등급",
            "SaaS 전용 / Free / Enterprise 3종 가격 등급",
            "WEP / WPA2 / WPA3 무선 등급"
        ],
        "answer_index": 0,
        "explanation": "기존 단일 등급으로 운영되던 CSAP(Cloud Security Assurance Program)는 2023년 개편을 통해 시스템 중요도에 따라 **상·중·하 3등급 체계**로 차등화되어 '하' 등급의 경우 논리적 망분리 허용 등 공공 클라우드 진입 유연성이 확대되었습니다.",
        "keywords": "CSAP, 클라우드 보안인증제, 상중하 등급제, 공공 클라우드",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    },
    {
        "round_id": 5,
        "question_no": 25,
        "domain_id": 5,
        "title": "국가 망 보안체계(N2SF) 다층 보안 등급 분류",
        "question_text": "기존의 일률적 물리적 망분리 규제를 개선해 업무 정보의 중요도에 따라 보안 통제를 차등 적용하고 AI·클라우드 활용을 지원하는 차세대 국가 망 보안체계(N2SF)의 3대 보안 등급 분류는?",
        "code_or_log": "",
        "choices": [
            "기밀(Classified, C) · 민감(Sensitive, S) · 공개(Open, O)",
            "내부(Internal) · 외부(External) · 임시(Guest)",
            "1계층(물리) · 4계층(전송) · 7계층(응용)",
            "Active · Passive · Standby"
        ],
        "answer_index": 0,
        "explanation": "국가 망 보안체계(N2SF: National Network Security Framework)는 국가·공공 데이터를 **C(기밀) · S(민감) · O(공개)** 3등급으로 분류해 등급별 차등 보안 대책(제어·인증·데이터 보안)을 적용함으로써 보안성과 신기술 활용성을 함께 높입니다.",
        "keywords": "N2SF, 국가 망 보안체계, 기밀 C, 민감 S, 공개 O, 망분리 개선",
        "source": "학습은행 (최신 개정법규·신기술 출제기준)"
    }
]


def build_database():
    ensure_no_question_loss(JSON_EXPORT_PATH, DB_PATH, len(RAW_QUESTIONS))
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.executescript("""
    PRAGMA foreign_keys = ON;

    CREATE TABLE exam_rounds (
        round_id INTEGER PRIMARY KEY,
        round_title TEXT NOT NULL,
        exam_year INTEGER NOT NULL,
        exam_date TEXT NOT NULL,
        agency TEXT NOT NULL,
        key_trend TEXT NOT NULL
    );

    CREATE TABLE categories_domain (
        domain_id INTEGER PRIMARY KEY,
        domain_code TEXT NOT NULL UNIQUE,
        domain_name TEXT NOT NULL,
        description TEXT NOT NULL
    );

    CREATE TABLE questions (
        question_id INTEGER PRIMARY KEY AUTOINCREMENT,
        round_id INTEGER NOT NULL REFERENCES exam_rounds(round_id),
        question_no INTEGER NOT NULL,
        domain_id INTEGER NOT NULL REFERENCES categories_domain(domain_id),
        title TEXT NOT NULL,
        question_text TEXT NOT NULL,
        code_or_log TEXT DEFAULT '',
        choices_json TEXT NOT NULL,
        answer_index INTEGER NOT NULL,
        answer_indices_json TEXT NOT NULL,
        answer_text TEXT NOT NULL,
        explanation TEXT NOT NULL,
        keywords TEXT NOT NULL,
        source TEXT NOT NULL
    );

    CREATE TABLE domain_analytics (
        domain_id INTEGER PRIMARY KEY REFERENCES categories_domain(domain_id),
        domain_name TEXT NOT NULL,
        total_questions INTEGER NOT NULL,
        share_pct REAL NOT NULL,
        round_appearances INTEGER NOT NULL,
        restored_count INTEGER NOT NULL,
        curated_count INTEGER NOT NULL,
        pass_rule TEXT NOT NULL
    );

    CREATE VIEW v_mode_exam AS
    SELECT q.question_id, q.round_id, r.round_title, r.exam_year, r.agency,
           q.question_no, q.domain_id, d.domain_name, q.title, q.question_text,
           q.code_or_log, q.choices_json, q.source
    FROM questions q
    JOIN exam_rounds r ON q.round_id = r.round_id
    JOIN categories_domain d ON q.domain_id = d.domain_id;

    CREATE VIEW v_mode_explanation AS
    SELECT q.question_id, q.round_id, r.round_title, r.exam_year, r.agency,
           q.question_no, q.domain_id, d.domain_name, q.title, q.question_text,
           q.code_or_log, q.choices_json, q.answer_index, q.answer_indices_json,
           q.answer_text, q.explanation, q.keywords, q.source
    FROM questions q
    JOIN exam_rounds r ON q.round_id = r.round_id
    JOIN categories_domain d ON q.domain_id = d.domain_id;
    """)

    cur.executemany("INSERT INTO exam_rounds VALUES (?, ?, ?, ?, ?, ?)", EXAM_ROUNDS)
    cur.executemany("INSERT INTO categories_domain VALUES (?, ?, ?, ?)", CATEGORIES_DOMAIN)

    rows_to_insert = []
    for q in RAW_QUESTIONS:
        choices = q["choices"]
        ans_idx = int(q["answer_index"])
        ans_text = f"{ans_idx + 1}번: {choices[ans_idx]}"
        rows_to_insert.append((
            q["round_id"],
            q["question_no"],
            q["domain_id"],
            q["title"],
            q["question_text"],
            q.get("code_or_log", ""),
            json.dumps(choices, ensure_ascii=False),
            ans_idx,
            json.dumps([ans_idx]),
            ans_text,
            q["explanation"],
            q["keywords"],
            q["source"]
        ))

    cur.executemany("""
        INSERT INTO questions (
            round_id, question_no, domain_id, title, question_text, code_or_log,
            choices_json, answer_index, answer_indices_json, answer_text,
            explanation, keywords, source
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, rows_to_insert)

    total_q = len(RAW_QUESTIONS)
    analytics_rows = []
    for dom_id, dom_code, dom_name, _ in CATEGORIES_DOMAIN:
        dom_qs = [q for q in RAW_QUESTIONS if q["domain_id"] == dom_id]
        cnt = len(dom_qs)
        share = round((cnt / total_q) * 100, 1) if total_q else 0.0
        r_app = len(set(q["round_id"] for q in dom_qs))
        restored_c = sum(1 for q in dom_qs if q["source"].startswith("기출복원"))
        curated_c = cnt - restored_c
        analytics_rows.append((
            dom_id, dom_name, cnt, share, r_app, restored_c, curated_c,
            "과목 20문항 · 40점 미만 과락 / 전과목 평균 60점"
        ))

    cur.executemany("INSERT INTO domain_analytics VALUES (?, ?, ?, ?, ?, ?, ?, ?)", analytics_rows)
    conn.commit()

    with open(SQL_DUMP_PATH, 'w', encoding='utf-8') as f:
        for line in conn.iterdump():
            f.write(f"{line}\n")

    export_data = {
        "meta": {
            "cert_id": "isec-written",
            "title": "정보보안기사 필기 CBT 기출·핵심 4지선다 RDB 플랫폼",
            "rounds_count": len(EXAM_ROUNDS),
            "questions_count": len(RAW_QUESTIONS),
            "rounds_range": "기출복원 3개 트랙(2022~2025) + 출제기준 모의 2회 · 총 150문항",
            "pass_criteria": "5과목 각 20문항(총 100문항, 150분) · 과목 40점 미만 과락 · 평균 60점 이상 합격",
            "updated_at": "2026-11-26"
        },
        "rounds": [
            {
                "round_id": r[0],
                "round_title": r[1],
                "exam_year": r[2],
                "exam_date": r[3],
                "agency": r[4],
                "key_trend": r[5]
            } for r in EXAM_ROUNDS
        ],
        "domains": [
            {
                "domain_id": d[0],
                "domain_code": d[1],
                "domain_name": d[2],
                "description": d[3]
            } for d in CATEGORIES_DOMAIN
        ],
        "analytics": [
            {
                "domain_id": a[0],
                "domain_name": a[1],
                "total_questions": a[2],
                "share_pct": a[3],
                "round_appearances": a[4],
                "restored_count": a[5],
                "curated_count": a[6],
                "pass_rule": a[7]
            } for a in analytics_rows
        ],
        "questions": []
    }

    for row in cur.execute("""
        SELECT question_id, round_id, round_title, exam_year, agency,
               question_no, domain_id, domain_name, title, question_text,
               code_or_log, choices_json, answer_index, answer_indices_json,
               answer_text, explanation, keywords, source
        FROM v_mode_explanation
        ORDER BY round_id ASC, question_no ASC
    """):
        export_data["questions"].append({
            "question_id": row[0],
            "round_id": row[1],
            "round_title": row[2],
            "exam_year": row[3],
            "agency": row[4],
            "question_no": row[5],
            "domain_id": row[6],
            "domain_name": row[7],
            "title": row[8],
            "question_text": row[9],
            "code_or_log": row[10],
            "choices": json.loads(row[11]),
            "answer_index": row[12],
            "answer_indices": json.loads(row[13]),
            "answer_text": row[14],
            "explanation": row[15],
            "keywords": row[16],
            "source": row[17]
        })

    with open(JSON_EXPORT_PATH, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, ensure_ascii=False, indent=2)

    conn.close()
    print(f"[OK] Built 정보보안기사 필기 RDB: {len(EXAM_ROUNDS)} rounds, {len(RAW_QUESTIONS)} questions.")
    print(f"     DB:   {DB_PATH}")
    print(f"     SQL:  {SQL_DUMP_PATH}")
    print(f"     JSON: {JSON_EXPORT_PATH}")


if __name__ == '__main__':
    build_database()
