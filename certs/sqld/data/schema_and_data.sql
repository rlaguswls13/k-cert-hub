BEGIN TRANSACTION;
CREATE TABLE categories_domain (domain_id INTEGER PRIMARY KEY, domain_code TEXT NOT NULL UNIQUE, domain_name TEXT NOT NULL, subject_id INTEGER NOT NULL REFERENCES categories_subject(subject_id), description TEXT NOT NULL);
INSERT INTO "categories_domain" VALUES(1,'MODEL_BASIC','1과목 · 데이터 모델링 · 엔터티 · 식별자',1,'모델링 3요소/3단계, ANSI-SPARC 3단계 스키마, 엔터티·속성·도메인·관계, ERD(IE/바커), 본질/인조 식별자');
INSERT INTO "categories_domain" VALUES(2,'MODEL_PERF','1과목 · 정규화 · 반정규화 · 성능 모델링',1,'함수적 종속성, 1NF~BCNF 정규화 및 이상현상, 반정규화 기법, 슈퍼/서브타입 변환, 상호배타적 관계, 파티셔닝');
INSERT INTO "categories_domain" VALUES(3,'SQL_BASIC','2과목 · SQL 기본 · 함수 · 관리구문(DML/DDL/TCL/DCL)',2,'SQL 실행순서, CHAR/VARCHAR, NULL 3값 논리, 단일행/집계/CASE 함수, GROUP BY/HAVING/ORDER BY, DML·DDL·TCL·DCL');
INSERT INTO "categories_domain" VALUES(4,'SQL_JOIN_SUB','2과목 · 조인(JOIN) · 서브쿼리 · 집합연산자',2,'EQUI/NON-EQUI/SELF/OUTER/NATURAL/USING/CROSS JOIN, 스칼라/인라인뷰/중첩 서브쿼리, EXISTS/NOT IN, 집합연산자');
INSERT INTO "categories_domain" VALUES(5,'SQL_ADV','2과목 · 그룹함수 · 윈도우함수 · 계층형 질의',2,'ROLLUP/CUBE/GROUPING SETS/GROUPING, RANK/DENSE_RANK/ROW_NUMBER/LAG/LEAD/NTILE/ROWS vs RANGE, START WITH/CONNECT BY');
INSERT INTO "categories_domain" VALUES(6,'SQL_2024','2과목 · 2024 신유형 (Top-N · PIVOT · 정규표현식)',2,'ROWNUM/OFFSET·FETCH/TOP WITH TIES, PIVOT/UNPIVOT(LONG↔WIDE), REGEXP_SUBSTR/REPLACE/INSTR/LIKE/COUNT');
CREATE TABLE categories_qtype (qtype_id INTEGER PRIMARY KEY, qtype_code TEXT NOT NULL UNIQUE, qtype_name TEXT NOT NULL, description TEXT NOT NULL);
INSERT INTO "categories_qtype" VALUES(1,'MCQ','객관식 4지선다','SQLD 표준 4지선다 CBT 객관식 문항');
INSERT INTO "categories_qtype" VALUES(2,'SHORT','주관식 단답형','핵심 SQL 키워드·함수명·결과값 직접 입력 단답형 문항');
CREATE TABLE categories_subject (subject_id INTEGER PRIMARY KEY, subject_code TEXT NOT NULL UNIQUE, subject_name TEXT NOT NULL, weight_pct INTEGER NOT NULL, pass_cut INTEGER NOT NULL, description TEXT NOT NULL);
INSERT INTO "categories_subject" VALUES(1,'SUBJ_1','1과목: 데이터 모델링의 이해',20,40,'데이터 모델링의 이해, 엔터티·속성·관계·식별자, 정규화와 성능 데이터 모델링 (실제 시험 10문항 / 20점)');
INSERT INTO "categories_subject" VALUES(2,'SUBJ_2','2과목: SQL 기본 및 활용',80,40,'SQL 기본, DML/DDL/TCL/DCL, 조인·서브쿼리·집합연산자, 그룹·윈도우·계층형 질의, 2024 신유형 (실제 시험 40문항 / 80점)');
CREATE TABLE domain_analytics (domain_id INTEGER PRIMARY KEY REFERENCES categories_domain(domain_id), subject_id INTEGER NOT NULL, subject_name TEXT NOT NULL, domain_name TEXT NOT NULL, total_questions INTEGER NOT NULL, share_pct REAL NOT NULL, mcq_count INTEGER NOT NULL, short_count INTEGER NOT NULL, round_appearances INTEGER NOT NULL);
INSERT INTO "domain_analytics" VALUES(1,1,'1과목: 데이터 모델링의 이해','1과목 · 데이터 모델링 · 엔터티 · 식별자',31,14.1,30,1,6);
INSERT INTO "domain_analytics" VALUES(2,1,'1과목: 데이터 모델링의 이해','1과목 · 정규화 · 반정규화 · 성능 모델링',16,7.3,15,1,6);
INSERT INTO "domain_analytics" VALUES(3,2,'2과목: SQL 기본 및 활용','2과목 · SQL 기본 · 함수 · 관리구문(DML/DDL/TCL/DCL)',72,32.7,71,1,7);
INSERT INTO "domain_analytics" VALUES(4,2,'2과목: SQL 기본 및 활용','2과목 · 조인(JOIN) · 서브쿼리 · 집합연산자',34,15.5,32,2,7);
INSERT INTO "domain_analytics" VALUES(5,2,'2과목: SQL 기본 및 활용','2과목 · 그룹함수 · 윈도우함수 · 계층형 질의',43,19.5,40,3,6);
INSERT INTO "domain_analytics" VALUES(6,2,'2과목: SQL 기본 및 활용','2과목 · 2024 신유형 (Top-N · PIVOT · 정규표현식)',24,10.9,22,2,5);
CREATE TABLE exam_rounds (round_id INTEGER PRIMARY KEY, round_title TEXT NOT NULL, exam_year INTEGER NOT NULL, exam_date TEXT NOT NULL, agency TEXT NOT NULL, key_trend TEXT NOT NULL);
INSERT INTO "exam_rounds" VALUES(1,'2024 신유형 집중 (PIVOT · Top-N · 정규표현식)',2024,'2024-03-09','K-Data 개정기준','제52회~2026년 개정 출제기준 신유형(PIVOT/UNPIVOT, OFFSET/FETCH, REGEXP_*) 완벽 대비');
INSERT INTO "exam_rounds" VALUES(2,'쪽집게 실전 기출 세트 A (모델링 · SQL 기본)',2023,'2023-06-10','공개 특강·기출복원','엔터티/정규화/식별자, DDL·DML·TCL·DCL, NULL 3값 논리 및 단일행/CASE 함수 핵심');
INSERT INTO "exam_rounds" VALUES(3,'쪽집게 실전 기출 세트 B (조인 · 서브쿼리 · 윈도우 · 계층)',2023,'2023-09-09','공개 특강·기출복원','표준조인/OUTER JOIN, EXISTS/NOT IN, ROLLUP/CUBE, 윈도우 함수(RANK/LAG/LEAD/ROWS) 및 계층형 질의');
INSERT INTO "exam_rounds" VALUES(4,'2024~2026 개정 모의고사 (1과목 20% · 2과목 80%)',2025,'2025-05-31','K-Data 출제기준','실제 SQLD 시험(50문항, 1과목 10 + 2과목 40) 출제 비중 및 과락 기준 반영 실전 모의세트');
INSERT INTO "exam_rounds" VALUES(5,'2026 빈출 함정 & 핵심 단답 마스터',2026,'2026-08-22','K-Data · 통합RDB','K-Cert Hub 핵심 4문항 계승 및 오답률 높은 NULL/반정규화/윈도우프레임/단답형 집중 공략');
INSERT INTO "exam_rounds" VALUES(6,'2025~2026 최신 출제경향 50객관식 실전 (15선)',2026,'2026-11-21','K-Data · 50문항 객관식 체제','제52회~현행 전 문항 객관식 출제경향 집중: NULL 3값 논리·반정규화·PIVOT/UNPIVOT·OFFSET FETCH·윈도우 프레임(ROWS vs RANGE)·REGEXP');
INSERT INTO "exam_rounds" VALUES(7,'2026 기출유형 50객관식 실전 1회',2026,'2026-09-01','K-Data (기출유형 모의)','SQLD 50문항 100% 객관식 체제 실전 모의 (47문항, 텍스트 전용)');
INSERT INTO "exam_rounds" VALUES(8,'2026 기출유형 50객관식 실전 2회',2026,'2026-11-01','K-Data (기출유형 모의)','SQLD 50문항 100% 객관식 체제 실전 모의 (48문항, 텍스트 전용)');
CREATE TABLE questions (question_id INTEGER PRIMARY KEY AUTOINCREMENT, round_id INTEGER NOT NULL REFERENCES exam_rounds(round_id), question_no INTEGER NOT NULL, subject_id INTEGER NOT NULL REFERENCES categories_subject(subject_id), domain_id INTEGER NOT NULL REFERENCES categories_domain(domain_id), qtype_id INTEGER NOT NULL REFERENCES categories_qtype(qtype_id), title TEXT NOT NULL, question_text TEXT NOT NULL, code_or_log TEXT NOT NULL DEFAULT '', choices_json TEXT NOT NULL DEFAULT '[]', answer_index INTEGER NOT NULL DEFAULT -1, answer_text TEXT NOT NULL, acceptable_answers TEXT NOT NULL DEFAULT '', core_keywords TEXT NOT NULL, explanation TEXT NOT NULL, source TEXT NOT NULL, study_tip TEXT NOT NULL);
INSERT INTO "questions" VALUES(1,2,1,1,1,1,'데이터 모델링의 3가지 핵심 특징','복잡한 현실 세계의 비즈니스 프로세스와 데이터 구조를 일정한 표기법에 의해 표현하는 데이터 모델링의 3가지 핵심 특징으로 가장 올바르게 짝지어진 것은?','','["추상화(Abstraction), 단순화(Simplification), 명확화(Clarity)", "정규화(Normalization), 추상화(Abstraction), 독립화(Independence)", "단순화(Simplification), 무결성(Integrity), 캡슐화(Encapsulation)", "명확화(Clarity), 종속화(Dependency), 다형화(Polymorphism)"]',0,'① 추상화(Abstraction), 단순화(Simplification), 명확화(Clarity)','','데이터 모델링 특징, 추상화, 단순화, 명확화','데이터 모델링의 3대 특징은 ① 추상화(현실 세계를 일정한 형식에 맞추어 간략하게 표현), ② 단순화(복잡한 현실 세계를 약속된 규약에 의해 제한된 표기법이나 언어로 쉽게 이해할 수 있도록 표현), ③ 명확화(애매모호함을 제거하고 누구나 이해하기 쉽게 정확하게 현상을 기술)입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','1과목 첫 단원 필수 암기: 모델링 3특징(추·단·명) vs 3요소(Things·Attributes·Relationships).');
INSERT INTO "questions" VALUES(2,2,2,1,1,1,'데이터 모델링 시 유의점 3가지 (중복·비유연성·비일관성)','데이터 모델링 시 주의해야 할 3가지 사항 중, 사소한 업무 변화에도 데이터 모델이 수시로 변경되어 유지보수가 어려워지는 현상을 피하기 위해 데이터의 정의를 데이터의 사용 프로세스와 분리해야 한다는 원칙과 관련된 항목은?','','["중복(Duplication)", "비유연성(Inflexibility)", "비일관성(Inconsistency)", "비원자성(Non-Atomicity)"]',1,'② 비유연성(Inflexibility)','','모델링 유의점, 비유연성, 데이터 정의와 프로세스 분리','데이터 모델링의 3대 유의점은 ① 중복(여러 장소에 같은 정보 저장 금지), ② 비유연성(데이터 정의를 프로세스와 분리해 사소한 업무 변화에 잦은 모델 변경 방지), ③ 비일관성(데이터 간 상호 모순 발생 방지, 예: 신용 상태 갱신 시 연관 잔액 정보의 불일치 차단)입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','키워드 매칭: 중복(동일 정보) / 비유연성(프로세스 분리) / 비일관성(모순·상반).');
INSERT INTO "questions" VALUES(3,2,3,1,1,1,'ANSI-SPARC 3단계 스키마 구조와 데이터 독립성','ANSI-SPARC에서 정의한 데이터베이스 3단계 구조(Three-Level Architecture)에서 아래 설명이 가리키는 스키마 구조로 가장 적절한 것은?','• 모든 사용자 관점을 통합한 조직 전체 관점의 통합적 표현
• 모든 응용 시스템들이나 사용자들이 필요로 하는 데이터를 통합한 조직 전체의 DB를 기술한 것으로, DB에 저장되는 데이터와 그들 간의 관계를 표현하는 스키마','["외부 스키마(External Schema)", "개념 스키마(Conceptual Schema)", "내부 스키마(Internal Schema)", "물리 스키마(Physical Schema)"]',1,'② 개념 스키마(Conceptual Schema)','','ANSI-SPARC, 개념 스키마, 논리적 독립성, 물리적 독립성','외부 스키마는 개별 사용자/응용 관점(View), 개념 스키마는 조직 전체의 통합된 논리적 관점, 내부 스키마는 물리적 저장장치 관점입니다. 외부↔개념 사상은 논리적 독립성(개념 스키마가 바뀌어도 외부 스키마 영향 없음), 개념↔내부 사상은 물리적 독립성을 보장합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','외부(사용자) - 개념(조직 전체 통합) - 내부(물리 저장). 논리적/물리적 독립성 사상 구조도 함께 출제됩니다.');
INSERT INTO "questions" VALUES(4,4,4,1,1,1,'데이터 모델링의 3단계 (개념적 · 논리적 · 물리적 모델링)','데이터 모델링의 3단계 중, 업무 중심적이고 포괄적인 수준의 모델링을 수행하며 전사적 데이터 모델링 시 핵심 엔터티와 그들 간의 관계를 발견하여 ERD를 생성하는 단계는?','','["개념적 데이터 모델링(Conceptual Data Modeling)", "논리적 데이터 모델링(Logical Data Modeling)", "물리적 데이터 모델링(Physical Data Modeling)", "객체지향 데이터 모델링(Object-Oriented Data Modeling)"]',0,'① 개념적 데이터 모델링(Conceptual Data Modeling)','','개념적 모델링, 논리적 모델링, 물리적 모델링, 추상화 수준','개념적 모델링은 추상화 수준이 가장 높고 업무 중심적·포괄적으로 핵심 엔터티와 관계를 도출합니다. 논리적 모델링은 키·속성·관계·정규화를 구체화하며 재사용성이 가장 높습니다. 물리적 모델링은 특정 DBMS의 성능·저장구조·인덱스·파티셔닝을 반영하므로 가장 구체적입니다.','SQLD 2024 개정 출제기준 핵심문제','추상화 수준: 개념 > 논리 > 물리 / 재사용성 최고: 논리적 모델링.');
INSERT INTO "questions" VALUES(5,2,5,1,1,1,'ERD(Entity Relationship Diagram) 작성 절차 6단계','IE(Information Engineering) 표기법 등을 활용하여 ERD를 작성하는 일반적인 6단계 절차로 가장 올바른 순서는?','','["엔터티 도출 및 그리기 → 엔터티 배치 → 관계 설정 → 관계명 서술 → 관계의 참여도 기술 → 관계의 필수 여부 확인", "엔터티 배치 → 엔터티 도출 및 그리기 → 관계명 서술 → 관계 설정 → 관계의 필수 여부 확인 → 관계의 참여도 기술", "엔터티 도출 및 그리기 → 관계 설정 → 엔터티 배치 → 관계의 참여도 기술 → 관계명 서술 → 관계의 필수 여부 확인", "엔터티 도출 및 그리기 → 엔터티 배치 → 관계의 참여도 기술 → 관계 설정 → 관계의 필수 여부 확인 → 관계명 서술"]',0,'① 엔터티 도출 및 그리기 → 엔터티 배치 → 관계 설정 → 관계명 서술 → 관계의 참여도 기술 → 관계의 필수 여부 확인','','ERD 작성 순서, 엔터티 배치, 관계의 참여도, 필수 여부','ERD 작성 6단계는 ① 엔터티를 그린다 → ② 엔터티를 적절하게 배치한다(가장 중요한 엔터티를 좌상단에 배치) → ③ 엔터티 간 관계를 설정한다 → ④ 관계명을 기술한다 → ⑤ 관계의 참여도(1:1, 1:M, M:N)를 기술한다 → ⑥ 관계의 필수 여부를 기술한다 순서입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','암기 팁: "도·배·관·명·참·필" (도출→배치→관계설정→관계명→참여도→필수여부).');
INSERT INTO "questions" VALUES(6,2,6,1,1,1,'엔터티(Entity)의 성립 특징으로 부적절한 것','데이터 모델링에서 엔터티(Entity)가 갖추어야 할 특징에 대한 설명으로 가장 부적절한 것은?','','["반드시 해당 업무에서 필요로 하고 관리하고자 하는 정보여야 한다.", "유일한 식별자에 의해 식별이 가능해야 한다.", "영속적으로 존재하는 1개 이상의 인스턴스의 집합이어야 한다.", "반드시 2개 이상의 속성을 가져야 하며 다른 엔터티와 최소 1개 이상의 관계를 가져야 한다."]',2,'③ 영속적으로 존재하는 1개 이상의 인스턴스의 집합이어야 한다.','','엔터티 특징, 인스턴스 2개 이상, 속성 2개 이상, 관계 1개 이상','엔터티는 반드시 영속적으로 존재하는 **2개 이상**의 인스턴스 집합이어야 합니다(단 1건만 존재하는 대상은 엔터티로 보기 어렵습니다). 또한 반드시 속성이 있어야 하며(보통 2개 이상), 업무 프로세스에 의해 이용되고 다른 엔터티와 최소 1개 이상의 관계를 가져야 합니다(통계·코드성 엔터티는 관계 생략 예외 가능).','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','인스턴스 2개 이상, 속성 2개 이상, 관계 1개 이상(코드/통계성 엔터티 예외).');
INSERT INTO "questions" VALUES(7,2,7,1,1,1,'엔터티의 분류 (유무형 기준 vs 발생 시점 기준)','엔터티를 발생 시점(Time of Occurrence)에 따라 분류할 때, 업무에서 원래 존재하는 정보로 다른 엔터티로부터 주식별자를 상속받지 않고 자신의 고유한 주식별자를 가지며 사원·부서·고객 등이 해당하는 유형은?','','["기본 엔터티(Fundamental Entity)", "중심 엔터티(Main Entity)", "행위 엔터티(Active Entity)", "개념 엔터티(Conceptual Entity)"]',0,'① 기본 엔터티(Fundamental Entity)','','기본 엔터티, 중심 엔터티, 행위 엔터티, 유형/개념/사건 엔터티','발생 시점 기준 분류는 ① 기본 엔터티(독립 생성, 사원·고객·상품), ② 중심 엔터티(기본 엔터티로부터 발생하며 업무의 중심 역할, 계약·사고·주문·청구), ③ 행위 엔터티(2개 이상의 부모 엔터티로부터 발생하며 내용이 자주 바뀌거나 양이 증가, 주문내역·결제이력)입니다. 개념 엔터티는 유무형 기준(유형/개념/사건) 분류입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','유무형 기준: 유형/개념/사건 | 발생시점 기준: 기본(키엔터티)/중심/행위.');
INSERT INTO "questions" VALUES(8,2,8,1,1,1,'속성(Attribute)의 특성에 따른 분류 — 파생속성','데이터 모델링에서 데이터를 조회할 때 빠른 성능을 낼 수 있도록 하기 위해 원래 속성의 값을 계산하여 미리 저장할 수 있도록 만든 속성에 해당하는 것은?','예) 주문 엔터티의 주문금액 합계(총결제금액), 사원 테이블의 근속연수 또는 평균 급여 컬럼 등','["파생속성(Derived Attribute)", "기본속성(Basic Attribute)", "설계속성(Designed Attribute)", "주식별자 속성(PK Attribute)"]',0,'① 파생속성(Derived Attribute)','','파생속성, 기본속성, 설계속성, 데이터 정합성','특성에 따른 속성 분류는 ① 기본속성(업무로부터 추출한 원래의 속성, 예: 이름·단가), ② 설계속성(업무에 없으나 데이터 모델링 시 규칙화를 위해 새로 만든 속성, 예: 상품코드·일련번호), ③ 파생속성(다른 속성에 영향을 받아 계산·가공되어 발생하는 속성, 예: 합계·평균)입니다. 파생속성은 조회 성능을 높이지만 정합성 유지 관리가 필요합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','파생속성은 데이터 정합성을 해칠 수 있으므로 꼭 필요한 경우에만 최소화하여 설계합니다.');
INSERT INTO "questions" VALUES(9,4,9,1,1,1,'도메인(Domain)의 개념과 속성의 특징','데이터 모델링에서 도메인(Domain)과 속성(Attribute)에 대한 설명으로 가장 부적절한 것은?','','["도메인은 각 속성이 가질 수 있는 값의 범위(데이터 타입, 크기, 제약조건)를 의미한다.", "하나의 엔터티 내에서 각 속성은 반드시 하나의 값(원자값)만을 가져야 한다.", "속성의 명칭이 동일하더라도 엔터티의 특성에 따라 서로 다른 도메인을 가질 수 있다.", "하나의 속성이 여러 개의 값을 갖는 다중값 속성은 별도의 엔터티로 분리하지 않고 콤마(,)로 구분해 저장하는 것이 원칙이다."]',3,'④ 하나의 속성이 여러 개의 값을 갖는 다중값 속성은 별도의 엔터티로 분리하지 않고 콤마(,)로 구분해 저장하는 것이 원칙이다.','','도메인, 원자값, 다중값 속성, 제1정규형','하나의 속성이 여러 개의 값을 갖는 다중값 속성(Multi-Valued Attribute, 예: 하나의 컬럼에 전화번호 여러 개 저장)은 제1정규형(1NF)에 위배되므로 별도의 엔터티(테이블)로 분리해야 합니다.','SQLD 2024 개정 출제기준 핵심문제','속성 = 더 이상 쪼개지지 않는 최소의 데이터 단위(원자성).');
INSERT INTO "questions" VALUES(10,4,10,1,1,1,'관계(Relationship)의 구성요소 및 존재/행위 관계','엔터티 간의 관계(Relationship)에 대한 설명으로 가장 부적절한 것은?','','["관계의 표기법에는 관계명(Membership), 관계차수(Cardinality), 관계선택사양(Optionality) 세 가지 개념이 포함된다.", "존재에 의한 관계의 예로 \"사원은 부서에 소속된다\"를 들 수 있다.", "행위에 의한 관계의 예로 \"고객이 주문을 한다\"를 들 수 있다.", "ERD에서는 존재에 의한 관계와 행위에 의한 관계를 실선과 점선으로 엄격히 구분하여 표기한다."]',3,'④ ERD에서는 존재에 의한 관계와 행위에 의한 관계를 실선과 점선으로 엄격히 구분하여 표기한다.','','관계의 구성요소, 존재 관계, 행위 관계, IE 표기법','ERD(IE 표기법)에서는 존재에 의한 관계와 행위에 의한 관계를 따로 구분해 표기하지 않습니다(클래스 다이어그램에서는 연관/의존으로 구분 가능). IE 표기법에서 실선/점선은 "식별자 관계 vs 비식별자 관계"를 구분하는 표기입니다.','SQLD 2024 개정 출제기준 핵심문제','ERD 실선/점선 = IE에서는 식별/비식별, 바커(Barker)에서는 필수/선택!');
INSERT INTO "questions" VALUES(11,4,11,1,1,1,'ERD 표기법 비교 — IE(까마귀발) 표기법 vs Barker 표기법','데이터 모델링의 두 대표 표기법인 IE(Information Engineering) 표기법과 Barker(바커) 표기법의 비교 설명으로 가장 올바른 것은?','[표기 비교 요약]
- IE 표기법: 관계선 실선/점선, 끝부분 원(O) 또는 막대(|)와 까마귀발
- Barker 표기법: 관계선 실선/점선, UID Bar(|), 엔터티 속성 앞 # / * / ○','["IE 표기법에서 관계선의 점선은 선택적 참여(Optional)를 의미하고, 실선은 필수적 참여를 의미한다.", "Barker 표기법에서 관계선의 점선은 비식별자 관계를 의미하고, 실선은 식별자 관계를 의미한다.", "Barker 표기법에서는 식별자 관계와 비식별자 관계를 UID Bar(|) 유무로 구분하며, 실선/점선은 필수/선택 여부를 나타낸다.", "IE 표기법에서는 속성 앞에 # 기호를 붙여 주식별자(PK)를 표시하고, ○ 기호로 NULL 허용을 표시한다."]',2,'③ Barker 표기법에서는 식별자 관계와 비식별자 관계를 UID Bar(|) 유무로 구분하며, 실선/점선은 필수/선택 여부를 나타낸다.','','IE 표기법, Barker 표기법, UID Bar, 선택적/필수적, 식별/비식별','① IE 표기법에서 실선/점선은 식별/비식별 관계이며, 필수/선택 여부는 관계선 끝의 원(O, 선택) 유무로 표기합니다. ② Barker 표기법에서 실선/점선은 필수/선택 여부이고, 식별/비식별 관계는 관계선 위의 UID Bar(|) 유무로 구분합니다. ④ #/* /○ 표기는 Barker 표기법의 속성 표기입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','매우 잦은 함정! IE(실선=식별, O=선택) vs Barker(실선=필수, UID Bar=식별).');
INSERT INTO "questions" VALUES(12,2,12,1,1,1,'고객과 주문 ERD 참여도(Optionality) 해석','아래 IE 표기법 기준 [고객]과 [주문] 엔터티 간의 관계 규칙을 해석한 내용으로 가장 부적절한 것은?','[고객] ----||--------O<---- [주문]
• 고객 쪽 관계선: 실선 막대(||, 1이며 필수)
• 주문 쪽 관계선: 원 + 까마귀발(O<, 0 이상 선택적 다수)
• 관계선 종류: 점선(비식별자 관계)','["한 명의 고객은 여러 개의 주문을 할 수 있으며, 주문을 아직 하지 않은 고객도 존재할 수 있다.", "하나의 주문은 반드시 한 명의 고객에 의해서만 생성된다.", "주문 테이블에 데이터를 입력할 때는 반드시 고객 테이블에 해당 고객 데이터가 먼저 존재해야 한다.", "고객 테이블에 데이터를 입력할 때는 주문 데이터가 존재하는 고객만을 입력할 수 있다."]',3,'④ 고객 테이블에 데이터를 입력할 때는 주문 데이터가 존재하는 고객만을 입력할 수 있다.','','ERD 해석, Optionality, 부모-자식 엔터티, 참여도','주문 쪽에 선택 표시(O<)가 있으므로 고객은 주문이 없어도(0건) 존재할 수 있습니다. 따라서 신규 고객을 입력할 때 주문 데이터가 미리 존재할 필요는 없습니다. 반면 고객 쪽은 필수(||)이므로 주문 생성 시에는 반드시 고객이 존재해야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','까마귀발이 달린 쪽이 자식(M쪽)이며, 반대편(부모 쪽) 기호를 보고 자식이 부모를 필수/선택으로 참조하는지 읽습니다.');
INSERT INTO "questions" VALUES(13,2,13,1,1,1,'주식별자(Primary Identifier)의 4대 특징','엔터티 내에서 각 인스턴스를 유일하게 구분할 수 있는 주식별자가 반드시 만족해야 하는 4가지 특징에 대한 설명으로 가장 부적절한 것은?','','["유일성: 주식별자에 의해 엔터티 내에 모든 인스턴스들을 유일하게 구분해야 한다.", "최소성: 주식별자를 구성하는 속성의 수는 유일성을 만족하는 최소의 수가 되어야 한다.", "불변성: 주식별자가 한 번 특정 엔터티에 지정되면 그 식별자의 값은 변하지 않아야 한다.", "가변성: 업무 요건이 변경될 경우 주식별자 값은 NULL을 허용하여 유연하게 대체할 수 있어야 한다."]',3,'④ 가변성: 업무 요건이 변경될 경우 주식별자 값은 NULL을 허용하여 유연하게 대체할 수 있어야 한다.','','주식별자 특징, 유일성, 최소성, 불변성, 존재성','주식별자의 4대 특징은 ① 유일성, ② 최소성, ③ 불변성, ④ 존재성(주식별자가 지정되면 반드시 데이터 값이 존재해야 하며 NULL 불가)입니다. 가변성이나 NULL 허용은 주식별자 특징에 위배됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','암기 두문자: "유·최·불·존" (유일성, 최소성, 불변성, 존재성).');
INSERT INTO "questions" VALUES(14,4,14,1,1,1,'식별자 분류 기준과 본질식별자 vs 인조식별자','식별자를 대체 여부에 따라 분류한 본질식별자와 인조식별자에 대한 설명으로 가장 부적절한 것은?','• 주문(주문번호[PK], 고객번호)
• 주문상세(주문상세번호[PK], 주문번호[FK], 상품번호, 수량)  <-- 인조식별자 적용 사례','["본질식별자는 업무에 의해 자연스럽게 만들어지는 식별자이다.", "인조식별자는 업무적으로 꼭 필요하지 않지만 원조식별자가 복잡한 구성을 가질 때 인위적으로 만든 식별자이다.", "인조식별자를 사용하면 중복 데이터 발생 가능성이 높아져 데이터 품질이 저하될 수 있다.", "인조식별자를 사용하면 별도의 인덱스가 생성되지 않아 DML 성능이 항상 향상된다."]',3,'④ 인조식별자를 사용하면 별도의 인덱스가 생성되지 않아 DML 성능이 항상 향상된다.','','본질식별자, 인조식별자, 중복 데이터, 불필요한 인덱스','인조식별자(예: 일련번호 주문상세번호)를 PK로 생성하면 DBMS는 해당 PK에 대해 자동으로 UNIQUE INDEX를 생성합니다. 따라서 업무 조건에 불필요한 인덱스가 추가되어 저장공간을 낭비하고 INSERT/UPDATE/DELETE 시 인덱스 유지 비용으로 DML 성능이 저하될 수 있습니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','식별자 4가지 분류: 대표성(주/보조), 생성여부(내부/외부), 속성수(단일/복합), 대체여부(본질/인조).');
INSERT INTO "questions" VALUES(15,5,15,1,1,2,'식별자 관계(실선) vs 비식별자 관계(점선) 개념 및 선택 기준','부모 엔터티의 주식별자가 자식 엔터티의 주식별자(PK)에는 포함되지 않고 일반 속성(FK)으로만 상속되어, 약한 종속 관계를 나타내며 IE 표기법에서 점선으로 표시되는 관계의 명칭을 쓰시오. (예: OOO 관계)','[부모 엔터티] 부서(부서코드[PK], 부서명)
       |
       : (점선 - 약한 종속)
       v
[자식 엔터티] 사원(사원번호[PK], 사원명, 부서코드[FK])','[]',-1,'비식별자 관계','비식별자 관계|비식별자관계|비식별 관계|비식별관계','식별자 관계, 비식별자 관계, 점선, 약한 종속, FK','• 식별자 관계(실선): 부모 PK가 자식 PK의 일부가 됨 (강한 종속, 1:1 또는 1:M)
• 비식별자 관계(점선): 부모 PK가 자식의 일반 속성(FK)으로 내려감
• 비식별자 선택 기준: 부모 없이 자식 생성 가능(NULL 허용), 여러 부모를 거쳐 PK 속성이 지나치게 길어져 SQL 조인이 복잡해질 때.','K-Cert Hub SQLD 미니팩 계승 (2024 개정 기준)','식별자 관계가 너무 깊어지면 자식 테이블의 PK 컬럼 수가 폭발하므로, 적정 수준에서 비식별자 관계로 전환하는 것이 실무 모델링의 핵심입니다.');
INSERT INTO "questions" VALUES(16,2,16,1,2,1,'함수적 종속성(Functional Dependency)과 결정자','릴레이션 R에서 속성 X의 값에 따라 속성 Y의 값이 유일하게 결정될 때 "X는 Y를 함수적으로 결정한다(X → Y)"고 한다. 이때 X와 Y의 관계에 대한 설명으로 옳은 것은?','사원(사번, 이름, 주민번호, 부서코드, 부서명)
• 사번 → 이름, 주민번호, 부서코드
• 부서코드 → 부서명','["X를 종속자(Dependent), Y를 결정자(Determinant)라고 한다.", "X를 결정자(Determinant), Y를 종속자(Dependent)라고 한다.", "부서코드 → 부서명 관계에서 부서명이 결정자이고 부서코드가 종속자이다.", "완전 함수 종속이란 기본키의 일부 속성에만 종속되는 경우를 말한다."]',1,'② X를 결정자(Determinant), Y를 종속자(Dependent)라고 한다.','','함수적 종속성, 결정자, 종속자, 완전 함수 종속','X → Y에서 좌변 X가 결정자, 우변 Y가 종속자입니다. 완전 함수 종속은 복합키 전체에 종속되는 경우를 말하며, 기본키의 일부분에만 종속되는 경우는 부분 함수 종속입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','화살표 시작점(X) = 결정자, 화살표 끝점(Y) = 종속자.');
INSERT INTO "questions" VALUES(17,2,17,1,2,1,'정규화가 필요한 이유 — 3대 이상 현상(Anomaly)','정규화되지 않은 테이블에서 발생하는 이상 현상(Anomaly) 중, 특정 학생이 수강을 취소하여 해당 튜플을 삭제할 때 원하지 않았던 강좌와 담당 교수 정보까지 함께 사라지는 현상은?','수강(학번[PK], 과목코드[PK], 학생명, 과목명, 담당교수)
• (202401, CS101, 김철수, 데이터베이스, 이교수) 행 삭제 시
  -> 데이터베이스 과목과 이교수 정보까지 DB에서 영구 소실','["삽입 이상(Insertion Anomaly)", "갱신 이상(Update Anomaly)", "삭제 이상(Deletion Anomaly)", "참조 이상(Reference Anomaly)"]',2,'③ 삭제 이상(Deletion Anomaly)','','이상현상, 삽입 이상, 갱신 이상, 삭제 이상','• 삽입 이상: 새 데이터를 삽입하기 위해 불필요한 데이터(예: 수강생 없는 신설 과목 등록 불가)를 함께 넣어야 하는 현상
• 갱신 이상: 중복된 튜플 중 일부만 수정되어 데이터 불일치 발생
• 삭제 이상: 튜플 삭제 시 연쇄적으로 필요한 다른 정보까지 함께 삭제되는 현상.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','정규화의 궁극적 목적은 중복 제거를 통한 이상 현상(삽입·갱신·삭제) 방지입니다.');
INSERT INTO "questions" VALUES(18,4,18,1,2,1,'제1정규형(1NF) — 도메인의 원자값과 반복 그룹 제거','다음 중 제1정규형(1NF)을 만족하지 못해 제1정규화 대상이 되는 테이블 설계 사례로 가장 적절한 것은?','CASE A: 회원(회원ID[PK], 회원명, 보유자격증1, 보유자격증2, 보유자격증3)
CASE B: 주문(주문번호[PK], 고객번호, 주문일자)
CASE C: 부서(부서코드[PK], 부서명, 위치)','["CASE A — 하나의 속성에 여러 값이 반복되거나 유사 속성(보유자격증1,2,3)이 반복 존재한다.", "CASE B — 고객번호가 주문번호에 종속되어 있다.", "CASE C — 부서명과 위치가 모두 부서코드에 종속되어 있다.", "CASE A, B, C 모두 제1정규형을 만족한다."]',0,'① CASE A — 하나의 속성에 여러 값이 반복되거나 유사 속성(보유자격증1,2,3)이 반복 존재한다.','','제1정규형, 1NF, 원자값, 반복 속성','제1정규형은 모든 속성의 도메인이 원자값(Atomic Value)으로만 구성되어야 하며, 다중값 속성이나 유사한 속성이 반복(보유자격증1, 2, 3 등)되는 경우 별도의 릴레이션(회원자격증)으로 분리하여 1NF를 만족시켜야 합니다.','SQLD 2024 개정 출제기준 핵심문제','정규화 암기법 "도·부·이·결·다·조": 1NF(도메인 원자값), 2NF(부분 종속), 3NF(이행 종속), BCNF(결정자 후보키), 4NF(다치), 5NF(조인).');
INSERT INTO "questions" VALUES(19,2,19,1,2,1,'제2정규형(2NF)과 부분 함수 종속 제거','아래와 같이 [수강지도] 엔터티를 설계하였을 때, 이 엔터티가 현재 만족하는 정규형과 앞으로 수행해야 할 정규화 단계로 가장 바르게 짝지어진 것은?','수강지도(학번[PK], 과목코드[PK], 성적, 지도교수)
• 함수 종속성:
  - (학번, 과목코드) → 성적
  - (학번) → 지도교수   <-- 복합키의 일부에만 종속','["제1정규형 — 제2정규화 대상", "제2정규형 — 제3정규화 대상", "제3정규형 — BCNF 정규화 대상", "BCNF — 제4정규화 대상"]',0,'① 제1정규형 — 제2정규화 대상','','제2정규화, 부분 함수 종속, 복합키, 수강지도','모든 속성이 원자값을 가지므로 제1정규형(1NF)은 만족하지만, 기본키가 (학번, 과목코드)인 복합키에서 일반 속성인 "지도교수"가 기본키 전체가 아닌 일부(학번)에만 종속되는 부분 함수 종속이 존재하므로 제2정규화 대상입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','기본키가 단일 컬럼(1개)인 테이블은 부분 함수 종속 자체가 발생할 수 없으므로 1NF이면 자동으로 2NF도 만족합니다.');
INSERT INTO "questions" VALUES(20,4,20,1,2,1,'제3정규형(3NF)과 이행적 함수 종속 제거','아래 [계좌] 테이블에서 이행적 함수 종속을 제거하기 위해 제3정규화를 수행한 결과로 가장 적절한 테이블 분리 방식은?','계좌(계좌번호[PK], 고객명, 관리점코드, 관리점명)
• 계좌번호 → 고객명, 관리점코드
• 관리점코드 → 관리점명','["계좌(계좌번호[PK], 고객명, 관리점코드[FK])와 관리점(관리점코드[PK], 관리점명)으로 분리", "계좌(계좌번호[PK], 고객명)와 관리점(관리점코드[PK], 관리점명)으로 분리(FK 제거)", "계좌(계좌번호[PK], 관리점코드[PK], 고객명, 관리점명)로 복합키 구성", "이미 모든 결정자가 후보키이므로 추가 분리가 불필요하다."]',0,'① 계좌(계좌번호[PK], 고객명, 관리점코드[FK])와 관리점(관리점코드[PK], 관리점명)으로 분리','','제3정규형, 3NF, 이행적 함수 종속, 외래키','계좌번호 → 관리점코드 → 관리점명의 이행적 함수 종속이 존재합니다. 제3정규화 시 관리점코드(결정자)와 관리점명(종속자)을 별도 테이블(관리점)로 분리하고, 기존 계좌 테이블에는 연결을 위한 외래키(관리점코드)를 남겨둡니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','분리 후 두 테이블을 조인할 수 있도록 결정자 컬럼(관리점코드)을 기존 테이블의 FK로 유지해야 무손실 분해가 됩니다.');
INSERT INTO "questions" VALUES(21,4,21,1,2,1,'BCNF (보이스-코드 정규형) 판별 기준','제3정규형(3NF)을 만족하지만 아래 조건을 갖는 [특강수강] 릴레이션이 BCNF를 위배하는 이유와 해결 방법으로 옳은 것은?','특강수강(학번[PK], 과목명[PK], 교수명)
• 한 학생은 한 과목에 대해 한 명의 교수에게만 수강
• 각 교수는 한 과목만 담당함 (교수명 → 과목명)
• 즉, (학번, 과목명) → 교수명  AND  교수명 → 과목명','["결정자인 \"교수명\"이 후보키가 아니므로, (학번, 교수명)과 (교수명, 과목명)으로 분해한다.", "학번이 교수명을 결정하므로, (학번, 과목명)만 남기고 교수명을 삭제한다.", "이행적 함수 종속이 존재하므로 제3정규화 대상이다.", "복합키가 존재하므로 제2정규화 대상이다."]',0,'① 결정자인 "교수명"이 후보키가 아니므로, (학번, 교수명)과 (교수명, 과목명)으로 분해한다.','','BCNF, 결정자가 후보키, 강한 제3정규형','BCNF는 릴레이션의 모든 결정자가 후보키(Candidate Key)여야 합니다. 위 사례에서 "교수명"은 과목명을 결정하는 결정자이지만 후보키가 아니므로 BCNF에 위배됩니다. 따라서 교수명이 PK가 되는 (교수명, 과목명) 테이블과 (학번, 교수명) 테이블로 분해합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','3NF까지는 일반속성이 키에 종속될 때를 다루고, BCNF는 "후보키의 일부가 일반속성에 종속"될 때(결정자가 후보키가 아닐 때) 분해합니다.');
INSERT INTO "questions" VALUES(22,2,22,1,2,1,'정규화가 데이터베이스 성능(조회 vs 입력·수정)에 미치는 영향','데이터 모델에 대해 정규화를 철저히 수행했을 때 나타나는 성능 및 구조적 변화에 대한 설명으로 가장 부적절한 것은?','','["데이터의 중복이 제거되어 테이블의 크기가 작아지므로 INSERT, UPDATE, DELETE 성능은 대체로 향상된다.", "테이블이 여러 개로 분해됨에 따라 여러 테이블의 데이터를 함께 조회할 때 조인(JOIN)이 발생하여 SELECT 속도가 느려질 수 있다.", "정규화를 수행하면 논리 데이터 모델의 유연성과 데이터 무결성이 향상된다.", "정규화를 수행할수록 테이블 수가 줄어들고 조인 연산이 감소하여 모든 SQL 조회 성능이 항상 빨라진다."]',3,'④ 정규화를 수행할수록 테이블 수가 줄어들고 조인 연산이 감소하여 모든 SQL 조회 성능이 항상 빨라진다.','','정규화 성능, 조인 부하, INSERT/UPDATE 성능 향상, 반정규화','정규화를 수행하면 테이블이 분해되어 테이블 수가 늘어나며, 분산된 데이터를 함께 조회하려면 조인(JOIN)이 필요해 SELECT 성능이 저하될 수 있습니다(단, 한 테이블 내 단일 조회는 행 크기 감소로 오히려 빨라지기도 함). 반면 중복 제거로 인해 입력·수정·삭제(DML) 성능은 향상됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','정규화 = 입력/수정/삭제 성능 UP, 다중 테이블 조회(조인) 부하 증가 가능.');
INSERT INTO "questions" VALUES(23,4,23,1,2,1,'반정규화(De-Normalization)의 개념과 수행 절차','반정규화(De-Normalization)에 대한 설명 및 수행 절차로 가장 부적절한 것은?','','["반정규화는 정규화된 데이터 모델에서 성능 향상과 개발·운영의 단순화를 위해 중복·통합·분리를 수행하는 기법이다.", "비정규화(Un-normalization)는 애초에 정규화를 전혀 수행하지 않은 상태를 뜻하므로 반정규화와 구분된다.", "반정규화 적용 전에는 반드시 반정규화 대상 조사(범위처리 빈도수, 통계처리 여부 등) 후 뷰·클러스터링·인덱스 조정 등 다른 방법을 먼저 검토해야 한다.", "반정규화를 수행하면 항상 데이터 무결성이 강화되고 데이터 모델의 유연성이 높아진다."]',3,'④ 반정규화를 수행하면 항상 데이터 무결성이 강화되고 데이터 모델의 유연성이 높아진다.','','반정규화 절차, 비정규화 차이, 다른 방법 검토, 무결성 저하','반정규화는 데이터 중복을 허용하므로 데이터의 무결성이 깨질 위험이 커지고 데이터 모델의 유연성이 낮아집니다. 반정규화 4단계 절차는 ① 반정규화 대상 조사 → ② 다른 방법 유도 검토(뷰, 클러스터링, 인덱스 조정, 응용 애플리케이션) → ③ 반정규화 적용(테이블·속성·관계)입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','반정규화 전 "다른 방법(뷰·클러스터링·인덱스·응용로직)"으로 해결 가능한지 먼저 검토하는 것이 원칙!');
INSERT INTO "questions" VALUES(24,3,24,1,2,1,'반정규화 기법 중 데이터 무결성에 영향을 주지 않는 기법','다음 중 반정규화 기법 가운데 데이터 중복으로 인한 무결성 훼손 위험이 가장 적거나(데이터 무결성을 깨뜨리지 않는), 여러 엔터티를 거쳐 조인해야 하는 SQL 문장을 단순화하기 위해 사용하는 반정규화 기법은?','[관계 경로]
부서 --(1:M)-- 팀 --(1:M)-- 사원
사원이 속한 최상위 부서코드를 매번 팀을 거쳐 조인하지 않고, 부서와 사원 사이에 직접 관계를 추가','["중복 컬럼 추가 (칼럼의 반정규화)", "중복 테이블 추가 (테이블의 반정규화)", "중복 관계 추가 (관계의 반정규화)", "파생 컬럼 추가 (집계값 저장)"]',2,'③ 중복 관계 추가 (관계의 반정규화)','','관계의 반정규화, 중복 관계 추가, 데이터 무결성, 조인 경로 단축','테이블·칼럼 반정규화는 데이터를 물리적으로 중복 저장하므로 데이터 무결성을 해칠 우려가 큽니다. 반면 관계의 반정규화(중복 관계 추가)는 데이터 자체를 중복시키는 것이 아니라 릴레이션 간 FK 참조 경로를 추가로 설정해 조인 단계를 줄이므로 데이터 무결성을 깨뜨리지 않으면서 SQL을 단순화할 수 있습니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','SQLD 기출 단골: "데이터 무결성을 깨뜨리지 않는 반정규화 기법" = 중복 관계 추가!');
INSERT INTO "questions" VALUES(25,3,25,1,2,1,'슈퍼타입/서브타입 논리 모델의 물리 데이터 모델 변환 3가지','논리적 데이터 모델의 슈퍼타입/서브타입(Super/Sub Type)을 성능을 고려해 물리적 테이블로 변환하는 3가지 방법과 그 특성에 대한 설명으로 가장 부적절한 것은?','1. One-to-One Type (개별 테이블 변환)
2. Plus Type (슈퍼 + 서브 테이블 변환)
3. Single Type / All-in-One Type (통합 테이블 변환)','["One-to-One Type은 서브타입별로 개별 테이블을 도출하므로 트랜잭션이 서브타입 개별로 발생할 때 유리하다.", "Plus Type은 슈퍼타입과 서브타입을 각각의 테이블로 생성하므로 슈퍼+서브를 함께 처리할 때 조인이 발생한다.", "Single Type(All-in-One)은 모든 속성을 하나의 테이블로 통합하므로 NULL 값이 많아지고 블록 I/O가 증가할 수 있다.", "트랜잭션이 항상 전체 통합(일괄)으로 처리되는 경우에도 One-to-One Type으로 분리해야 UNION 성능이 가장 우수하다."]',3,'④ 트랜잭션이 항상 전체 통합(일괄)으로 처리되는 경우에도 One-to-One Type으로 분리해야 UNION 성능이 가장 우수하다.','','슈퍼타입/서브타입, One to One, Plus Type, Single Type','트랜잭션이 항상 전체 일괄로 처리되는데 테이블이 개별로(One-to-One) 분리되어 있으면 매번 UNION 연산이 발생해 성능이 저하됩니다. 일괄 처리가 주된 경우에는 Single Type(All-in-One)으로 통합하는 것이 유리합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','개별 처리 → One-to-One | 슈퍼+서브 공통 → Plus Type | 전체 일괄 처리 → Single(All-in-One).');
INSERT INTO "questions" VALUES(26,4,26,1,2,1,'상호배타적 관계(Exclusive Relationship / Arc)의 이해','데이터 모델에서 아래와 같은 상호배타적 관계(Arc)가 설계되었을 때, [주문] 테이블의 인스턴스 저장 규칙으로 가장 올바른 것은?','[개인고객] ──┐
             ├─(Arc 호)──▶ [주문](주문번호, 개인고객번호[FK], 법인고객번호[FK])
[법인고객] ──┘','["하나의 주문 행에는 개인고객번호와 법인고객번호가 반드시 모두 NULL이 아니어야 한다.", "하나의 주문 행에는 개인고객번호 또는 법인고객번호 중 정확히 하나만 값이 존재하고, 나머지 하나는 NULL이어야 한다.", "두 외래키 모두 NOT NULL 제약조건을 설정해야 한다.", "개인고객과 법인고객 테이블 간에 1:1 식별자 관계가 형성된다."]',1,'② 하나의 주문 행에는 개인고객번호 또는 법인고객번호 중 정확히 하나만 값이 존재하고, 나머지 하나는 NULL이어야 한다.','','상호배타적 관계, Arc, Exclusive OR, NULL 허용','상호배타적(Exclusive OR) 관계에서는 두 부모 엔터티 중 하나만 선택적으로 관계를 맺습니다. 따라서 주문 엔터티의 개인고객번호와 법인고객번호 FK 컬럼은 둘 다 NULL 허용으로 설계하되, 애플리케이션이나 CHECK 제약조건으로 둘 중 하나만 값이 들어가도록 관리합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','상호배타적 관계 = "개인 또는 법인 중 택 1", 두 FK가 동시에 NOT NULL일 수 없습니다.');
INSERT INTO "questions" VALUES(27,3,27,1,2,1,'대용량 테이블 파티셔닝(Partitioning) 기법 4종 비교','대용량 테이블의 성능 향상과 관리 편의성을 위해 논리적으로는 하나의 테이블이지만 물리적으로 여러 세그먼트(파티션)로 분할하는 파티셔닝 기법 중, 특정 코드 값(예: 지역코드 = ''서울'', ''부산'')을 기준으로 관리자가 분할 기준 값을 직접 지정하는 방식은?','','["Range Partition (범위 분할)", "List Partition (목록 분할)", "Hash Partition (해시 분할)", "Composite Partition (복합 분할)"]',1,'② List Partition (목록 분할)','','List Partition, Range Partition, Hash Partition, Composite Partition','• Range Partition: 날짜·숫자 범위 기준(가장 많이 사용)
• List Partition: 지역·부서코드 등 특정 이산 값 목록 기준(데이터 편향 가능)
• Hash Partition: 해시 함수를 이용해 균등 분산(특정 값 분포 파악·관리 어려움)
• Composite Partition: Range + Hash 등 복합 적용.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','Range(범위/날짜) / List(특정 목록값) / Hash(해시 균등분산) / Composite(복합).');
INSERT INTO "questions" VALUES(28,5,28,1,2,2,'Row Migration(행 이전) 방지를 위한 저장 파라미터','테이블의 기존 행이 UPDATE 되어 길이가 늘어났을 때, 현재 데이터 블록 내 여유 공간이 부족하여 행 전체가 다른 블록으로 이동하고 기존 블록에는 포인터 주소만 남는 현상을 행 이전(Row Migration)이라고 한다. 이를 방지하기 위해 블록 내에 미리 예약해 두는 빈 공간 비율 파라미터 명칭을 영문으로 쓰시오.','-- UPDATE로 행 크기 증가 시 블록 여유공간 부족 → Row Migration 발생
-- 테이블 생성 시 여유 공간 확보 파라미터: CREATE TABLE T (...) _______ 20;','[]',-1,'PCTFREE','PCTFREE|pctfree','Row Migration, Row Chaining, PCTFREE, DB_BLOCK_SIZE','행 이전(Row Migration)은 UPDATE 시 공간 부족으로 발생하며 테이블 생성/수정 시 PCTFREE를 충분히 설정해 예방합니다. 반면 처음부터 행 자체가 하나의 블록 크기보다 커서 여러 블록에 나뉘어 저장되는 현상은 행 연결(Row Chaining)이며 DB_BLOCK_SIZE를 키워 완화합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','Row Migration(UPDATE 공간 부족) → PCTFREE | Row Chaining(행이 블록보다 큼) → DB_BLOCK_SIZE.');
INSERT INTO "questions" VALUES(29,2,29,2,3,1,'SQL 문장의 논리적 실행 순서 (FROM → ORDER BY)','관계형 데이터베이스에서 SELECT 문장이 내부적으로 파싱·실행되는 논리적 처리 순서로 올바른 것은?','SELECT DEPTNO, COUNT(*) AS CNT
FROM EMP
WHERE SAL >= 1000
GROUP BY DEPTNO
HAVING COUNT(*) >= 3
ORDER BY CNT DESC;','["SELECT → FROM → WHERE → GROUP BY → HAVING → ORDER BY", "FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY", "FROM → GROUP BY → WHERE → HAVING → SELECT → ORDER BY", "FROM → WHERE → SELECT → GROUP BY → HAVING → ORDER BY"]',1,'② FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY','','SQL 실행 순서, FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY','SQL은 FROM(테이블 확인) → WHERE(행 필터링) → GROUP BY(그룹화) → HAVING(그룹 필터링) → SELECT(컬럼 추출/별칭 부여) → ORDER BY(정렬) 순으로 논리적으로 실행됩니다. 따라서 SELECT 절에서 정의한 별칭(CNT)은 WHERE/GROUP BY/HAVING에서는 참조할 수 없고 ORDER BY에서만 사용할 수 있습니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','실행순서 암기: "프·웨·그·해·셀·오" — SELECT 별칭은 ORDER BY에서만 사용 가능!');
INSERT INTO "questions" VALUES(30,2,30,2,3,1,'SELECT DISTINCT 다중 컬럼 및 별칭(Alias) 주의사항','다음 중 SELECT 절의 DISTINCT와 컬럼 별칭(Alias) 사용에 관한 설명으로 가장 부적절한 것은?','SELECT DISTINCT DEPTNO, JOB FROM EMP;
SELECT ENAME AS "사원 이름" FROM EMP ORDER BY "사원 이름";','["SELECT DISTINCT COL1, COL2 FROM TBL; 은 COL1과 COL2 두 컬럼의 조합이 모두 중복되는 행을 제거하여 출력한다.", "컬럼 별칭에 공백이나 특수문자가 포함되면 큰따옴표(\" \")로 묶어야 한다.", "SELECT 절에서 정의한 컬럼 별칭은 동일 쿼리의 WHERE 절 조건식에서도 바로 사용할 수 있다.", "FROM 절에서 테이블에 별칭(Alias)을 부여했다면 SELECT 절이나 WHERE 절에서는 원 테이블명이 아닌 별칭을 사용해야 한다."]',2,'③ SELECT 절에서 정의한 컬럼 별칭은 동일 쿼리의 WHERE 절 조건식에서도 바로 사용할 수 있다.','','DISTINCT, Alias, WHERE 절 오류, 테이블 별칭','WHERE 절은 SELECT 절보다 먼저 실행되므로 SELECT 절에서 정의한 컬럼 별칭을 WHERE 절에서 사용할 수 없습니다(ORA-00904 부적합한 식별자 오류). 또한 FROM 절에서 테이블 별칭을 지정하면 Oracle/SQL Server 모두 원래 테이블명 대신 별칭으로 컬럼을 한정해야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','SELECT DISTINCT A, B 는 (A, B) 쌍 전체가 같은 경우만 중복 제거됩니다.');
INSERT INTO "questions" VALUES(31,4,31,2,3,1,'CHAR vs VARCHAR 데이터 저장 및 공백 비교 규칙','고정 길이 문자열 타입(CHAR)과 가변 길이 문자열 타입(VARCHAR/VARCHAR2)의 비교 연산 결과에 대한 설명으로 가장 올바른 것은?','CREATE TABLE T_STR (C1 CHAR(10), V1 VARCHAR2(10));
INSERT INTO T_STR VALUES (''ORACLE'', ''ORACLE'');','["CHAR(10) 컬럼 C1에 ''ORACLE''을 저장했을 때 WHERE C1 = ''ORACLE   '' 조건은 참(TRUE)으로 평가된다.", "VARCHAR2(10) 컬럼 V1에 ''ORACLE''을 저장했을 때 WHERE V1 = ''ORACLE   '' 조건은 참(TRUE)으로 평가된다.", "CHAR(10) 컬럼 C1에 대해 WHERE C1 = ''  ORACLE'' 조건은 앞 공백도 무시되므로 참(TRUE)이다.", "CHAR 타입과 VARCHAR2 타입 모두 문자열 끝의 공백 길이에 관계없이 동일하게 비교된다."]',0,'① CHAR(10) 컬럼 C1에 ''ORACLE''을 저장했을 때 WHERE C1 = ''ORACLE   '' 조건은 참(TRUE)으로 평가된다.','','CHAR, VARCHAR2, 뒤 공백 무시, 앞 공백 엄격 비교','CHAR 타입은 고정 길이만큼 뒤에 공백을 채워 저장하므로 비교 시 뒤 공백은 무시합니다(단, 앞 공백이 다르면 불일치). 반면 VARCHAR/VARCHAR2 타입은 입력된 길이 그대로 저장하므로 뒤 공백까지 정확히 일치해야 같은 값으로 인정합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','CHAR 비교 = 뒤 공백 무시(앞 공백은 다르면 FALSE) | VARCHAR 비교 = 모든 공백까지 엄격 비교!');
INSERT INTO "questions" VALUES(32,4,32,2,3,1,'Oracle vs SQL Server 빈 문자열('''') 및 묵시적 형변환 처리','Oracle과 SQL Server(MSSQL)의 문자열 처리 및 묵시적 형변환 규칙에 대한 설명으로 가장 부적절한 것은?','-- TBL_MIX(STR_COL VARCHAR2(10)) 데이터: ''0001'', ''100'', ''ABCDE''
SELECT * FROM TBL_MIX WHERE STR_COL = 100;','["빈 문자열('''')을 INSERT 하면 Oracle은 NULL로 저장하고, SQL Server는 빈 문자열('''') 그대로 저장한다.", "문자 컬럼(STR_COL)과 숫자 상수(100)를 비교하면 DBMS는 숫자 타입에 맞추어 문자 컬럼을 묵시적 형변환(TO_NUMBER)한다.", "위 TBL_MIX 테이블에 ''ABCDE'' 행이 존재할 때 WHERE STR_COL = 100 을 실행하면 숫자로 변환할 수 없어 오류가 발생할 수 있다.", "숫자 컬럼(NUM_COL)과 숫자처럼 생긴 문자 상수(''100'')를 비교할 때도 항상 형변환 오류가 발생한다."]',3,'④ 숫자 컬럼(NUM_COL)과 숫자처럼 생긴 문자 상수(''100'')를 비교할 때도 항상 형변환 오류가 발생한다.','','빈문자열, Oracle NULL, 묵시적 형변환, TO_NUMBER','문자와 숫자를 비교하면 숫자 타입으로 묵시적 형변환됩니다. 숫자 컬럼과 숫자로 변환 가능한 문자 상수(''100'')를 비교하면 상수 ''100''이 숫자 100으로 문제없이 변환됩니다. 반면 문자 컬럼에 ''ABCDE'' 같은 비숫자 값이 들어있는 상태에서 숫자 상수와 비교하면 풀스캔 중 TO_NUMBER 오류가 발생합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','문자 vs 숫자 비교 → 숫자 쪽으로 묵시적 변환! (인덱스 무력화 원인도 됨).');
INSERT INTO "questions" VALUES(33,2,33,2,3,1,'NULL의 3값 논리, 사칙연산 및 0 나누기 오류','아래 데이터를 가진 EMP 테이블에서 세 개의 SQL 문장을 차례대로 실행했을 때의 결과로 가장 적절한 것은?','EMP (ENAME 문자, SAL 숫자, COMM 숫자)
KING  | 0    | 300
QUEEN | 5000 | 0
SCOTT | 1000 | NULL

SQL1) SELECT SAL / COMM FROM EMP WHERE ENAME = ''KING'';
SQL2) SELECT SAL / COMM FROM EMP WHERE ENAME = ''QUEEN'';
SQL3) SELECT SAL / COMM FROM EMP WHERE ENAME = ''SCOTT'';','["0, 에러발생, NULL", "0, 에러발생, 에러발생", "에러발생, 에러발생, NULL", "0, NULL, NULL"]',0,'① 0, 에러발생, NULL','','NULL 산술연산, 0 나누기 오류, 3값 논리','• SQL1: 0 / 300 = 0
• SQL2: 5000 / 0 → 분모가 0이므로 제수(0)로 나누기 오류(ORA-01476) 발생
• SQL3: 1000 / NULL → NULL과의 모든 사칙연산 결과는 NULL입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','NULL은 0도 공백도 아닌 미지의 값! NULL과의 산술연산은 무조건 NULL, 비교연산(=, !=)은 UNKNOWN.');
INSERT INTO "questions" VALUES(34,2,34,2,3,1,'NULL 처리 함수 (NVL · NVL2 · NULLIF · COALESCE) 결과 계산','아래 TAB 테이블을 대상으로 SQL 문장을 수행했을 때 출력 결과 값으로 가장 적절한 것은?','TAB
COL1 | COL2 | COL3
  5  |  2   |  3
NULL |  1   |  3
NULL | NULL |  3

[SQL]
SELECT SUM(COALESCE(COL1, COL2, COL3)) FROM TAB;','["0", "9", "6", "14"]',1,'② 9','','COALESCE, NVL, NVL2, NULLIF','COALESCE(A, B, C)는 인수 중 NULL이 아닌 첫 번째 값을 반환합니다.
• 1행: COALESCE(5, 2, 3) = 5
• 2행: COALESCE(NULL, 1, 3) = 1
• 3행: COALESCE(NULL, NULL, 3) = 3
따라서 SUM 결과는 5 + 1 + 3 = 9입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','NVL(a,b) / NVL2(a,b,c) / NULLIF(a,b): a==b면 NULL, 아니면 a / COALESCE: 최초 비NULL.');
INSERT INTO "questions" VALUES(35,2,35,2,3,1,'COUNT(*) vs COUNT(컬럼) 및 SUM(COL1+COL2) vs SUM(COL1)+SUM(COL2)','아래와 같이 COL1, COL2, COL3을 가진 3건의 데이터가 있을 때, SQL1과 SQL2의 실행 결과를 순서대로 바르게 나열한 것은?','TBL_SUM
COL1 | COL2 | COL3
NULL | NULL |  1
  2  |  3   |  2
  1  | NULL | NULL

SQL1) SELECT SUM(COL1 + COL2 + COL3) FROM TBL_SUM;
SQL2) SELECT SUM(COL1) + SUM(COL2) + SUM(COL3) FROM TBL_SUM;','["7, 9", "9, 9", "7, 7", "NULL, 9"]',0,'① 7, 9','','SUM, NULL 연산 순서, 행 단위 덧셈 vs 컬럼 집계','• SQL1: 각 행별로 먼저 COL1+COL2+COL3를 계산합니다. 1행(NULL+NULL+1=NULL), 2행(2+3+2=7), 3행(1+NULL+NULL=NULL). SUM은 NULL을 제외하므로 7이 됩니다.
• SQL2: 각 컬럼별 SUM을 먼저 계산합니다. SUM(COL1)=3, SUM(COL2)=3, SUM(COL3)=3이므로 3+3+3 = 9가 됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','SQLD 초빈출 함정! 행 내부 + 연산은 하나라도 NULL이면 NULL, 집계함수 SUM/COUNT/AVG는 NULL을 무시하고 계산.');
INSERT INTO "questions" VALUES(36,4,36,2,3,1,'연산자 우선순위 및 LIKE ESCAPE / BETWEEN / IN 활용','다음 중 SQL 조건절에서 사용되는 연산자에 대한 설명으로 가장 부적절한 것은?','SELECT * FROM EMP WHERE EMAIL LIKE ''%@_%'' ESCAPE ''@'';
SELECT * FROM EMP WHERE SAL BETWEEN 1000 AND 3000;','["WHERE EMAIL LIKE ''%@_%'' ESCAPE ''@'' 는 이메일 문자열에 언더바(''_'') 문자가 포함된 모든 행을 검색한다.", "A BETWEEN 1000 AND 3000 은 A >= 1000 AND A <= 3000 과 동일하게 양 끝 경계값을 포함한다.", "논리 연산자의 우선순위는 일반적으로 NOT > AND > OR 순서로 평가된다.", "WHERE SAL NOT IN (1000, 2000) 과 WHERE NOT (SAL = 1000 AND SAL = 2000) 은 논리적으로 항상 동일한 조건이다."]',3,'④ WHERE SAL NOT IN (1000, 2000) 과 WHERE NOT (SAL = 1000 AND SAL = 2000) 은 논리적으로 항상 동일한 조건이다.','','연산자 우선순위, ESCAPE, BETWEEN, NOT IN, 드모르간','SAL IN (1000, 2000)은 (SAL = 1000 OR SAL = 2000)과 같습니다. 따라서 NOT IN (1000, 2000)은 NOT (SAL = 1000 OR SAL = 2000), 즉 (SAL != 1000 AND SAL != 2000)과 같습니다. ④는 OR 대신 AND를 썼으므로 항상 참(SAL이 NULL이 아닌 경우)이 되어 완전히 다릅니다.','SQLD 2024 개정 출제기준 핵심문제','연산자 우선순위: 괄호 > 산술(*,/ > +,-) > 연결(||) > 비교(=,>,<) > SQL연산자(BETWEEN/IN/LIKE/IS NULL) > NOT > AND > OR.');
INSERT INTO "questions" VALUES(37,4,37,2,3,1,'숫자 함수 (ROUND · TRUNC · CEIL · FLOOR · MOD) 결과 추론','Oracle 환경에서 아래 SQL을 실행했을 때 출력되는 결과 값으로 올바른 것은?','SELECT ROUND(456.78, -1) AS A,
       TRUNC(456.78, -1) AS B,
       CEIL(-3.2) AS C,
       FLOOR(-3.2) AS D
FROM DUAL;','["A=460, B=450, C=-3, D=-4", "A=457, B=456, C=-3, D=-4", "A=460, B=450, C=-4, D=-3", "A=456.8, B=456.7, C=-3, D=-3"]',0,'① A=460, B=450, C=-3, D=-4','','ROUND, TRUNC, CEIL, FLOOR, 음수 자릿수','• ROUND(456.78, -1): 일의 자리(6)에서 반올림 → 460
• TRUNC(456.78, -1): 일의 자리 이하 버림 → 450
• CEIL(-3.2): -3.2보다 크거나 같은 최소 정수(올림) → -3
• FLOOR(-3.2): -3.2보다 작거나 같은 최대 정수(내림) → -4.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','음수 올림/내림 주의! CEIL(-3.2) = -3, FLOOR(-3.2) = -4 (수직선에서 오른쪽이 올림, 왼쪽이 내림).');
INSERT INTO "questions" VALUES(38,4,38,2,3,1,'문자 함수 (SUBSTR · INSTR · LPAD · TRIM · CONCAT)','Oracle 환경에서 다음 문자 함수들의 실행 결과로 가장 올바르게 짝지어진 것은?','SELECT SUBSTR(''DATABASE'', -4, 3) AS R1,
       INSTR(''CORPORATE FLOOR'', ''OR'', 3, 2) AS R2,
       LPAD(''SQL'', 5, ''*'') AS R3
FROM DUAL;','["R1=''BAS'', R2=14, R3=''**SQL''", "R1=''BAS'', R2=5, R3=''**SQL''", "R1=''ABA'', R2=14, R3=''SQL**''", "R1=''BAS'', R2=2, R3=''**SQL''"]',0,'① R1=''BAS'', R2=14, R3=''**SQL''','','SUBSTR, INSTR, LPAD, 음수 시작위치','• SUBSTR(''DATABASE'', -4, 3): 뒤에서 4번째 글자 ''B''부터 3글자 추출 → ''BAS''
• INSTR(''CORPORATE FLOOR'', ''OR'', 3, 2): 3번째 위치(''R'')부터 검색하여 두 번째로 발견되는 ''OR''의 시작 위치 → 5번째 ''OR''(1번째) 지나 ''FLOOR''의 ''OR'' 시작 위치인 14 반환
• LPAD(''SQL'', 5, ''*''): 총 5자리 중 왼쪽 빈칸을 ''*''로 채움 → ''**SQL''.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','Oracle CONCAT(s1, s2)은 인수가 반드시 2개만 가능(SQL Server CONCAT은 가변 인수 가능).');
INSERT INTO "questions" VALUES(39,4,39,2,3,1,'날짜 함수 (TO_CHAR · TO_DATE · 날짜 산술 연산)','Oracle에서 날짜형 데이터와 변환 함수에 대한 설명으로 가장 부적절한 것은?','SELECT TO_CHAR(TO_DATE(''2026-05-01'', ''YYYY-MM-DD'') + 1/24, ''YYYY-MM-DD HH24:MI'') FROM DUAL;','["날짜형에 숫자 1을 더하면 1일(24시간)이 더해지고, 1/24를 더하면 1시간이 더해진다.", "위 쿼리의 실행 결과는 ''2026-05-01 01:00'' 이다.", "TO_CHAR 함수는 날짜형이나 숫자형 데이터를 지정된 포맷의 문자열로 변환한다.", "DATE 타입 컬럼인 SYSDATE를 TO_DATE(SYSDATE, ''YYYY-MM-DD'')로 변환하면 항상 안전하게 시분초만 제거된 DATE가 반환된다."]',3,'④ DATE 타입 컬럼인 SYSDATE를 TO_DATE(SYSDATE, ''YYYY-MM-DD'')로 변환하면 항상 안전하게 시분초만 제거된 DATE가 반환된다.','','TO_DATE, TO_CHAR, SYSDATE, 날짜 연산, TRUNC','TO_DATE의 첫 번째 인수는 문자열이어야 합니다. DATE 타입인 SYSDATE를 TO_DATE에 전달하면 묵시적으로 문자열(NLS_DATE_FORMAT)로 변환된 뒤 다시 파싱하므로 포맷 불일치 오류가 발생할 수 있습니다. 시분초를 제거하려면 TRUNC(SYSDATE)를 사용해야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','1일 = 1, 1시간 = 1/24, 1분 = 1/24/60 = 1/1440.');
INSERT INTO "questions" VALUES(40,2,40,2,3,1,'CASE 표현식 (Simple vs Searched) 및 DECODE 결과 추론','아래 SEARCHED CASE 표현식과 완전히 동일한 결과를 반환하도록 SIMPLE CASE 표현식의 ( A )에 들어갈 구문과, DECODE(COL1, ''A'', 10, ''B'', 20, 30)에 대한 설명으로 옳은 것은?','-- [Searched CASE]
SELECT LOC,
       CASE WHEN LOCATION = ''SEOUL'' THEN ''EAST''
            ELSE ''ETC''
       END AS AREA
FROM DEPT;

-- [Simple CASE]
SELECT LOC,
       CASE (  A  )
            ELSE ''ETC''
       END AS AREA
FROM DEPT;','["(A): LOCATION WHEN ''SEOUL'' THEN ''EAST'' / DECODE의 마지막 인수가 생략되고 일치 항목이 없으면 NULL을 반환한다.", "(A): WHEN LOCATION = ''SEOUL'' THEN ''EAST'' / DECODE의 마지막 인수가 생략되면 0을 반환한다.", "(A): LOCATION = ''SEOUL'' WHEN THEN ''EAST'' / DECODE는 부등호(>) 비교가 가능하다.", "(A): LOCATION WHEN ''SEOUL'' THEN ''EAST'' / CASE 문에서 ELSE를 생략하면 에러가 발생한다."]',0,'① (A): LOCATION WHEN ''SEOUL'' THEN ''EAST'' / DECODE의 마지막 인수가 생략되고 일치 항목이 없으면 NULL을 반환한다.','','Simple CASE, Searched CASE, DECODE, ELSE 생략 NULL','Simple CASE 문은 `CASE 대상컬럼 WHEN 비교값 THEN 결과 ... ELSE 기본값 END` 형태입니다. 또한 DECODE와 CASE 모두 기본값(ELSE)을 생략하고 일치하는 조건이 없으면 NULL을 반환합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','CASE는 `=` 외에 `>`, `<`, `BETWEEN` 등 범위 조건 가능 | Simple CASE와 DECODE는 동등(`=`) 비교만 가능.');
INSERT INTO "questions" VALUES(41,2,41,2,3,1,'GROUP BY · HAVING · ORDER BY 문법 오류 판별','아래 SQL 문장 중 문법적 오류(실행 에러)가 발생하는 것은?','테이블: 지역별매출(지역, 년, 매출금액)','["SELECT 지역, SUM(매출금액) AS 매출금액 FROM 지역별매출 GROUP BY 지역 ORDER BY 매출금액;", "SELECT 지역, 년, 매출금액 FROM 지역별매출 ORDER BY 매출금액 DESC;", "SELECT 지역, SUM(매출금액) AS 매출금액 FROM 지역별매출 GROUP BY 지역 ORDER BY 년;", "SELECT 지역, SUM(매출금액) AS 매출금액 FROM 지역별매출 GROUP BY 지역 HAVING SUM(매출금액) > 1000 ORDER BY COUNT(*);"]',2,'③ SELECT 지역, SUM(매출금액) AS 매출금액 FROM 지역별매출 GROUP BY 지역 ORDER BY 년;','','GROUP BY, ORDER BY 오류, 집계함수, HAVING','GROUP BY 절을 사용한 쿼리에서는 GROUP BY에 명시된 컬럼(지역)과 집계함수만 SELECT, HAVING, ORDER BY 절에 사용할 수 있습니다. ③의 ORDER BY 절에는 GROUP BY에 없는 일반 컬럼 "년"이 사용되었으므로 오류가 발생합니다(④처럼 ORDER BY COUNT(*)는 집계함수이므로 정상 실행됨).','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','GROUP BY 이후 단계(HAVING, SELECT, ORDER BY)에는 그룹핑 컬럼과 집계함수만 올 수 있습니다!');
INSERT INTO "questions" VALUES(42,2,42,2,3,1,'ORDER BY CASE 복합 정렬 결과 추론','아래 TBL1 테이블을 대상으로 SQL을 실행했을 때 출력되는 행의 순서(ID, AMT)로 올바른 것은?','TBL1
ID | AMT
A  | 50
A  | 200
B  | 300
C  | 100

[SQL]
SELECT ID, AMT
FROM TBL1
ORDER BY (CASE WHEN ID = ''A'' THEN 1 ELSE 2 END), AMT DESC;','["(B, 300) → (A, 200) → (C, 100) → (A, 50)", "(A, 200) → (A, 50) → (B, 300) → (C, 100)", "(A, 50) → (A, 200) → (B, 300) → (C, 100)", "(B, 300) → (C, 100) → (A, 200) → (A, 50)"]',1,'② (A, 200) → (A, 50) → (B, 300) → (C, 100)','','ORDER BY CASE, 복합 정렬, 내림차순','1차 정렬 기준 `CASE WHEN ID = ''A'' THEN 1 ELSE 2 END` (기본 ASC)에 의해 ID가 ''A''인 행들이 1순위로 먼저 나오고, 나머지(B, C)는 모두 2순위가 됩니다. 2차 정렬 기준 `AMT DESC`에 의해 A 그룹 내에서는 200 → 50 순, 나머지 그룹(B, C)에서는 300 → 100 순으로 정렬됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','ORDER BY에 CASE문을 쓰면 특정 코드/값을 최상단 또는 최하단으로 우선 배치할 수 있습니다.');
INSERT INTO "questions" VALUES(43,2,43,2,3,1,'ALTER TABLE 컬럼 수정 문법 (SQL Server vs Oracle)','데이터가 들어있지 않은 왼쪽의 [기관분류] 테이블(가)를 오른쪽(나)처럼 변경하고자 할 때, SQL Server 환경에서 올바른 SQL 문장은?','(가) 기관분류: 분류ID VARCHAR(10) NOT NULL, 분류명 VARCHAR(20) NOT NULL, 등록일자 VARCHAR(10) NULL
(나) 기관분류: 분류ID VARCHAR(10) NOT NULL, 분류명 VARCHAR(30) NOT NULL, 등록일자 DATE NOT NULL','["ALTER TABLE 기관분류 ALTER COLUMN (분류명 VARCHAR(30), 등록일자 DATE NOT NULL);", "ALTER TABLE 기관분류 ALTER COLUMN (분류명 VARCHAR(30) NOT NULL, 등록일자 DATE NOT NULL);", "ALTER TABLE 기관분류 ALTER COLUMN 분류명 VARCHAR(30) NULL;\nALTER TABLE 기관분류 ALTER COLUMN 등록일자 DATE;", "ALTER TABLE 기관분류 ALTER COLUMN 분류명 VARCHAR(30) NOT NULL;\nALTER TABLE 기관분류 ALTER COLUMN 등록일자 DATE NOT NULL;"]',3,'④ ALTER TABLE 기관분류 ALTER COLUMN 분류명 VARCHAR(30) NOT NULL;
ALTER TABLE 기관분류 ALTER COLUMN 등록일자 DATE NOT NULL;','','ALTER TABLE, ALTER COLUMN, MODIFY, SQL Server NULL 유지 불가','SQL Server에서 `ALTER COLUMN`은 괄호로 여러 컬럼을 동시에 수정할 수 없고 컬럼마다 별도 문장으로 작성해야 합니다. 또한 Oracle의 `MODIFY`는 기존 NOT NULL 제약이 유지되지만, SQL Server의 `ALTER COLUMN`은 NULL 여부를 명시하지 않으면 기본적으로 NULL 허용으로 변경되므로 반드시 `NOT NULL`을 다시 명시해야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','Oracle = MODIFY (다중 컬럼 괄호 가능) | SQL Server = ALTER COLUMN (단일 컬럼씩만 수정, NOT NULL 재명시 필수).');
INSERT INTO "questions" VALUES(44,2,44,2,3,1,'INSERT 문장 오류 판별 (컬럼 수 · 크기 · NOT NULL)','아래 CREATE TABLE 문으로 생성된 TBL 테이블에 대하여 5개의 INSERT 문장을 실행할 때, 오류 없이 정상적으로 삽입이 성공하는 문장만 묶은 것은?','CREATE TABLE TBL (
  ID NUMBER PRIMARY KEY,
  AMT NUMBER NOT NULL,
  DEGREE VARCHAR2(3)
);

1. INSERT INTO TBL VALUES (1, 100);
2. INSERT INTO TBL (ID, AMT, DEGREE) VALUES (2, 200, ''ABCD'');
3. INSERT INTO TBL (ID, DEGREE) VALUES (4, ''X'');
4. INSERT INTO TBL (ID, AMT) VALUES (3, 500);
5. INSERT INTO TBL VALUES (5, 500, NULL);','["1, 2", "2, 3", "3, 4", "4, 5"]',3,'④ 4, 5','','INSERT, NOT NULL 제약, VARCHAR2 크기 초과, 컬럼 생략','• 1번 실패: 컬럼명을 생략했으므로 테이블의 전체 3개 컬럼 값을 모두 제공해야 함(2개만 입력).
• 2번 실패: DEGREE는 VARCHAR2(3)인데 ''ABCD''(4바이트)를 입력해 크기 초과.
• 3번 실패: NOT NULL 제약조건이 있는 AMT 컬럼 값이 누락됨.
• 4, 5번 성공: DEGREE는 NULL 허용이므로 생략하거나 NULL을 명시해 정상 삽입됨.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','INSERT 시 전체 컬럼 생략은 VALUES 개수 일치가 필수이며, NOT NULL 컬럼은 반드시 값이 들어가야 합니다.');
INSERT INTO "questions" VALUES(45,4,45,2,3,1,'DELETE vs TRUNCATE vs DROP 차이점 완벽 비교','테이블의 데이터를 삭제하거나 구조를 제거하는 명령어인 DELETE, TRUNCATE, DROP에 대한 비교 설명으로 가장 부적절한 것은?','','["DELETE는 DML로 WHERE 조건을 이용해 일부 행만 삭제할 수 있으며 COMMIT 전에는 ROLLBACK이 가능하다.", "TRUNCATE는 DDL로 테이블의 구조(정의)는 남기고 전체 데이터만 즉시 삭제하며 ROLLBACK이 불가능하다.", "DROP은 DDL로 테이블의 데이터와 구조(정의)를 모두 삭제한다.", "TRUNCATE TABLE EMP WHERE DEPTNO = 10; 구문을 사용하면 특정 부서의 데이터만 로그 없이 빠르게 삭제할 수 있다."]',3,'④ TRUNCATE TABLE EMP WHERE DEPTNO = 10; 구문을 사용하면 특정 부서의 데이터만 로그 없이 빠르게 삭제할 수 있다.','','DELETE, TRUNCATE, DROP, DDL, DML, ROLLBACK','TRUNCATE는 테이블 전체 데이터만 일괄 삭제할 수 있는 DDL이므로 WHERE 조건절을 사용할 수 없습니다. 일부 행만 조건부 삭제하려면 DML인 DELETE를 사용해야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','DELETE(DML, 일부 가능, 롤백 O) | TRUNCATE(DDL, 전체만, 롤백 X, 구조 유지) | DROP(DDL, 구조+데이터 삭제, 롤백 X).');
INSERT INTO "questions" VALUES(46,4,46,2,3,1,'데이터베이스 제약조건 5종과 CTAS(CREATE TABLE AS SELECT) 특징','관계형 데이터베이스의 제약조건(Constraint)에 대한 설명으로 가장 부적절한 것은?','CREATE TABLE EMP_COPY AS SELECT * FROM EMP;','["PRIMARY KEY는 하나의 테이블에 한 개만 생성할 수 있으나, 여러 컬럼을 묶어 복합키로 구성할 수 있다.", "UNIQUE 제약조건이 설정된 컬럼은 중복된 값을 허용하지 않지만, NULL 값은 입력할 수 있다.", "FOREIGN KEY가 참조하는 부모 테이블의 컬럼은 반드시 사전에 PRIMARY KEY 또는 UNIQUE 제약조건이 설정되어 있어야 한다.", "CREATE TABLE EMP_COPY AS SELECT * FROM EMP; 로 테이블을 복제하면 PRIMARY KEY, UNIQUE, FOREIGN KEY 등 모든 제약조건이 그대로 복사된다."]',3,'④ CREATE TABLE EMP_COPY AS SELECT * FROM EMP; 로 테이블을 복제하면 PRIMARY KEY, UNIQUE, FOREIGN KEY 등 모든 제약조건이 그대로 복사된다.','','제약조건, CTAS, NOT NULL 복사, UNIQUE NULL 허용','Oracle에서 CTAS(CREATE TABLE ... AS SELECT)로 테이블을 복제할 경우 컬럼의 데이터 타입과 **NOT NULL** 속성만 복사되며, PRIMARY KEY, UNIQUE, FOREIGN KEY, CHECK 등 기타 제약조건과 인덱스는 복사되지 않습니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','CTAS 시 NOT NULL만 복사됨! (PK/FK/UNIQUE/CHECK/INDEX 미복사).');
INSERT INTO "questions" VALUES(47,2,47,2,3,1,'FOREIGN KEY 참조 무결성 옵션 (ON DELETE CASCADE) 결과 건수','아래 SQL 문장이 순차적으로 실행되었을 때, A와 C의 SELECT 문장 실행 결과 건수로 올바른 것은?','CREATE TABLE 부서 (부서번호 CHAR(10) PRIMARY KEY, 부서명 CHAR(10));
CREATE TABLE 직원 (
  직원번호 CHAR(10) PRIMARY KEY,
  소속부서 CHAR(10) REFERENCES 부서(부서번호) ON DELETE CASCADE
);

INSERT INTO 부서 VALUES (''10'', ''영업과'');
INSERT INTO 부서 VALUES (''30'', ''기획과'');
INSERT INTO 직원 VALUES (''100'', ''10'');
INSERT INTO 직원 VALUES (''200'', ''30'');
INSERT INTO 직원 VALUES (''300'', ''30'');
COMMIT;

-- A. SELECT COUNT(직원번호) FROM 직원;
-- B. DELETE FROM 부서 WHERE 부서번호 = ''30'';
-- C. SELECT COUNT(직원번호) FROM 직원;','["3, 0", "3, 1", "3, 2", "3, 3"]',1,'② 3, 1','','ON DELETE CASCADE, ON DELETE SET NULL, 외래키, 참조 무결성','A 시점에는 직원이 3명(100, 200, 300)이므로 3입니다. B에서 부서번호 ''30''을 삭제하면 `ON DELETE CASCADE` 옵션에 의해 자식 테이블(직원)에서 소속부서가 ''30''인 직원 2명(200, 300)도 함께 연쇄 삭제됩니다. 따라서 C 시점에는 직원 ''100'' 1명만 남아 1이 출력됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','ON DELETE CASCADE(자식 행 동시 삭제) vs ON DELETE SET NULL(자식 FK만 NULL로 변경).');
INSERT INTO "questions" VALUES(48,2,48,2,3,1,'Oracle vs SQL Server DDL 묵시적 COMMIT 및 TCL 동작 차이','AUTO COMMIT이 FALSE인 상태에서 테이블 A에 대해 아래와 같은 SQL을 수행했을 때, 테이블 A의 ID ''001''에 해당하는 최종 VAL 값이 Oracle에서는 200, SQL Server에서는 100이 되었다. 다음 설명 중 가장 부적절한 것은?','테이블 A: (001, 100), (002, 200)

[SQL]
UPDATE A SET VAL = 200 WHERE ID = ''001'';
CREATE TABLE B (ID CHAR(3) PRIMARY KEY);
ROLLBACK;','["Oracle에서는 CREATE TABLE 문장을 수행하기 전후로 묵시적 COMMIT이 수행되어 VAL 값은 200으로 확정되었다.", "Oracle에서는 CREATE TABLE 문장 수행에 의해 VAL 값은 200이 되었지만, ROLLBACK 실행으로 인해 최종적으로 B 테이블은 생성이 취소되었다.", "SQL Server에서는 ROLLBACK 문장에 의해 UPDATE가 취소되어 VAL 값은 100이 되었다.", "SQL Server에서는 ROLLBACK 실행으로 인해 UPDATE가 취소되었으며, 최종적으로 B 테이블도 생성되지 않았다."]',1,'② Oracle에서는 CREATE TABLE 문장 수행에 의해 VAL 값은 200이 되었지만, ROLLBACK 실행으로 인해 최종적으로 B 테이블은 생성이 취소되었다.','','묵시적 COMMIT, DDL, Oracle vs SQL Server, ROLLBACK','Oracle에서는 DDL(CREATE/ALTER/DROP/TRUNCATE)을 실행하면 실행 직전까지의 트랜잭션이 묵시적으로 COMMIT 되며 DDL 자체도 즉시 확정되므로, 이후 ROLLBACK을 실행해도 B 테이블은 삭제되지 않고 유지됩니다. 반면 SQL Server는 트랜잭션 블록 내에서 DDL도 ROLLBACK이 가능합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','Oracle은 DDL = 자동 커밋(롤백 불가)! SQL Server는 명시적 트랜잭션 내 DDL 롤백 가능.');
INSERT INTO "questions" VALUES(49,2,49,2,3,1,'트랜잭션 격리성(Isolation) 부족 시 발생하는 이상 현상 3가지','데이터베이스 트랜잭션에 대한 격리성(Isolation)이 낮은 경우 발생할 수 있는 문제점에 대한 설명으로 가장 부적절한 것은?','','["Dirty Read: 다른 트랜잭션에 의해 수정되었으나 아직 커밋되지 않은(Uncommitted) 데이터를 읽는 현상", "Non-Repeatable Read: 한 트랜잭션 내에서 같은 쿼리를 두 번 수행할 때, 그 사이에 다른 트랜잭션이 값을 수정·삭제 후 커밋하여 두 결과가 달라지는 현상", "Phantom Read: 한 트랜잭션 내에서 같은 조건의 쿼리를 두 번 수행할 때, 다른 트랜잭션이 새 행을 삽입·커밋하여 첫 번째 쿼리에서 없던 유령 레코드가 나타나는 현상", "Dirty Read는 다른 트랜잭션에 의해 수정되었고 이미 COMMIT까지 완료된 데이터를 읽을 때 발생하는 현상이다."]',3,'④ Dirty Read는 다른 트랜잭션에 의해 수정되었고 이미 COMMIT까지 완료된 데이터를 읽을 때 발생하는 현상이다.','','트랜잭션 격리수준, Dirty Read, Non-Repeatable Read, Phantom Read','Dirty Read는 다른 트랜잭션이 수정만 하고 아직 COMMIT 하지 않은(롤백될 수 있는) 데이터를 읽어버리는 현상입니다. 이미 커밋된 데이터를 읽고 이전과 달라지는 현상은 Non-Repeatable Read입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','READ UNCOMMITTED → Dirty Read 발생 | READ COMMITTED → Non-Repeatable/Phantom 발생 | REPEATABLE READ → Phantom 발생 | SERIALIZABLE → 모두 방지.');
INSERT INTO "questions" VALUES(50,4,50,2,3,1,'DCL 권한 회수 — WITH GRANT OPTION vs WITH ADMIN OPTION','DCL(GRANT / REVOKE)의 중간 권한 부여 옵션인 WITH GRANT OPTION과 WITH ADMIN OPTION에 대한 설명으로 가장 부적절한 것은?','-- 오브젝트 권한 부여
GRANT SELECT ON EMP TO USER_A WITH GRANT OPTION;
-- USER_A가 USER_B에게 권한 재부여
GRANT SELECT ON SCOTT.EMP TO USER_B;

-- 시스템 권한 부여
GRANT CREATE TABLE TO USER_A WITH ADMIN OPTION;','["WITH GRANT OPTION으로 부여받은 오브젝트 권한은 중간관리자(USER_A)의 권한을 회수하면 제3자(USER_B)에게 부여된 권한도 함께 연쇄 회수된다.", "WITH ADMIN OPTION으로 부여받은 시스템 권한/롤은 중간관리자(USER_A)의 권한을 회수하더라도 제3자(USER_B)의 권한은 남아있다.", "오브젝트 권한을 ROLE에 담아 사용자에게 부여한 경우, 테이블 소유자가 그 사용자의 개별 오브젝트 권한을 REVOKE로 직접 회수할 수 있다.", "WITH GRANT OPTION으로 권한을 재부여받은 USER_B의 권한은 최초 소유자가 직접 회수할 수 없고 중간관리자(USER_A)를 통해서만 회수하거나 USER_A의 권한을 회수해야 한다."]',2,'③ 오브젝트 권한을 ROLE에 담아 사용자에게 부여한 경우, 테이블 소유자가 그 사용자의 개별 오브젝트 권한을 REVOKE로 직접 회수할 수 있다.','','DCL, WITH GRANT OPTION, WITH ADMIN OPTION, ROLE, REVOKE','ROLE을 통해 부여받은 권한은 사용자에게서 직접 회수할 수 없고, ROLE 자체에서 권한을 회수하거나 사용자에게서 ROLE을 REVOKE해야 합니다. ROLE에서 회수된 권한은 즉시 반영됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','WITH GRANT OPTION(오브젝트 권한, 연쇄 회수 O) vs WITH ADMIN OPTION(시스템/롤 권한, 연쇄 회수 X).');
INSERT INTO "questions" VALUES(51,3,51,2,3,1,'VIEW(뷰) 생성 및 조회 SQL 결과 추론','아래 테이블 TBL에 대하여 [뷰 생성 스크립트]를 실행한 후 [조회 SQL]을 수행했을 때의 실행 결과로 알맞은 것은?','TBL
COL1 | COL2
 A   | 10
 C   | 20
 C   | 10
 C   | NULL
NULL | 20

[뷰 생성 스크립트]
CREATE VIEW V_TBL AS
SELECT COL1, COL2 FROM TBL WHERE COL1 = ''C'';

[조회 SQL]
SELECT SUM(COL2) AS COL2
FROM V_TBL
WHERE COL2 > 10 AND COL1 = ''C'';','["0", "20", "30", "40"]',1,'② 20','','VIEW, 뷰 조회, NULL 비교, SUM','V_TBL 뷰는 TBL에서 COL1 = ''C''인 행 3건((C, 20), (C, 10), (C, NULL))만을 가집니다. 이 중 `COL2 > 10`을 만족하는 행은 (C, 20) 1건뿐이므로(NULL > 10은 UNKNOWN), SUM(COL2)의 결과는 20입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','VIEW 특징 3가지: 독립성, 편리성, 보안성 (물리적 저장공간 X, 인덱스 생성 불가).');
INSERT INTO "questions" VALUES(52,5,52,2,3,2,'오브젝트 권한 부여 및 회수 SQL 명령어 (DCL 단답)','특정 유저에게 테이블 조회 등의 오브젝트 권한을 부여할 때 사용하는 명령어(A)와, 부여된 권한을 회수할 때 사용하는 명령어(B)를 쉼표로 구분하여 대문자로 쓰시오. (예: AAA, BBB)','-- ( A ) SELECT ON EMP TO HR;
-- ( B ) SELECT ON EMP FROM HR;','[]',-1,'GRANT, REVOKE','GRANT, REVOKE|GRANT,REVOKE|grant, revoke|grant,revoke','DCL, GRANT, REVOKE, TO, FROM','권한 부여는 `GRANT 권한 ON 객체 TO 유저`, 권한 회수는 `REVOKE 권한 ON 객체 FROM 유저` 구문을 사용합니다(전치사 TO vs FROM 구분 주의).','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','GRANT ... TO ... / REVOKE ... FROM ...');
INSERT INTO "questions" VALUES(53,3,53,2,4,1,'3개 테이블 조인 시 필요한 최소 조인 조건과 카티션 곱','아래 생산설비 데이터 모델(제품 - 생산제품 - 생산라인)에 대한 설명으로 가장 올바른 것은?','제품(제품코드[PK], 제품명, 제품유형코드, 단위)
생산제품(라인코드[PK,FK], 제품코드[PK,FK])
생산라인(라인코드[PK], 최초가동일자)','["제품, 생산제품, 생산라인 3개 엔터티를 INNER JOIN할 때 필요한 최소 조인 조건의 개수는 1개이다.", "제품과 생산라인 엔터티를 조인 조건 없이 직접 JOIN하면 카티션 곱(Cartesian Product)이 발생한다.", "특정 생산라인에서 생산되는 제품의 제품명을 조회할 때는 생산라인과 제품 2개 테이블만 조인하면 된다.", "제품과 생산라인 엔터티에는 교차 엔터티(생산제품)와 대응되지 않는 레코드가 절대 존재할 수 없다."]',1,'② 제품과 생산라인 엔터티를 조인 조건 없이 직접 JOIN하면 카티션 곱(Cartesian Product)이 발생한다.','','조인 조건 개수, N-1, 카티션 곱, 교차 엔터티','N개 테이블을 조인할 때는 최소 N-1개(3개면 2개)의 조인 조건이 필요합니다. 제품과 생산라인은 M:N 관계를 해소하는 교차 엔터티(생산제품)를 거쳐 연결되므로, 두 테이블을 직접 조인하면 공통 조인 키가 없어 카티션 곱이 발생합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','N개 테이블 조인 = 최소 N-1개의 조인 조건 필요.');
INSERT INTO "questions" VALUES(54,2,54,2,4,1,'다중 테이블 EQUI JOIN 조건과 컬럼 한정자 작성','아래 영화 데이터베이스 스키마에서 출연료가 800 이상인 영화명, 배우명, 출연료를 조회하는 SQL로 가장 적절한 것은?','배우(배우ID[PK], 배우명, 성별)
영화(영화번호[PK], 영화명, 제작년도)
출연(배우ID[PK,FK], 영화번호[PK,FK], 출연료)','["SELECT 출연.영화명, 영화.배우명, 출연.출연료 FROM 배우, 영화, 출연 WHERE 출연료 >= 800 AND 출연.영화번호 = 영화.영화번호 AND 출연.배우ID = 배우.배우ID;", "SELECT 영화.영화명, 배우.배우명, 출연료 FROM 영화, 배우, 출연 WHERE 출연료 > 800 AND 출연.영화번호 = 영화.영화번호 AND 영화.영화번호 = 배우.배우ID;", "SELECT 영화명, 배우명, 출연료 FROM 배우, 영화, 출연 WHERE 출연료 >= 800 AND 영화번호 = 영화.영화번호 AND 배우ID = 배우.배우ID;", "SELECT 영화.영화명, 배우.배우명, 출연료 FROM 배우, 영화, 출연 WHERE 출연료 >= 800 AND 출연.영화번호 = 영화.영화번호 AND 출연.배우ID = 배우.배우ID;"]',3,'④ SELECT 영화.영화명, 배우.배우명, 출연료 FROM 배우, 영화, 출연 WHERE 출연료 >= 800 AND 출연.영화번호 = 영화.영화번호 AND 출연.배우ID = 배우.배우ID;','','EQUI JOIN, 컬럼 한정자, 모호성 제거','① 영화명/배우명은 출연 테이블에 없는 컬럼입니다. ② > 800이 아니라 >= 800이며 영화번호=배우ID 조인 조건이 잘못되었습니다. ③ 영화번호, 배우ID가 두 테이블에 공통으로 존재해 테이블명을 생략하면 "열의 정의가 애매합니다" 오류가 발생합니다. ④가 유일하게 정확한 SQL입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','두 테이블에 동일한 이름의 컬럼이 존재하면 반드시 `테이블명.컬럼명` (또는 `별칭.컬럼명`)으로 명시해야 합니다.');
INSERT INTO "questions" VALUES(55,3,55,2,4,1,'NATURAL JOIN과 USING 조건절의 컬럼 별칭 제한','ANSI 표준 조인 중 NATURAL JOIN과 USING 조건절에 대한 설명으로 가장 부적절한 것은?','SELECT D.DEPTNO, D.DNAME, E.ENAME
FROM DEPT D JOIN EMP E USING (DEPTNO);','["NATURAL JOIN은 두 테이블 간 동일한 이름을 가진 모든 컬럼에 대해 자동으로 EQUI JOIN을 수행한다.", "NATURAL JOIN 사용 시 조인에 사용된 동일 컬럼에는 SELECT 절이나 WHERE 절에서 테이블명이나 별칭(Alias)을 붙일 수 없다.", "USING 절에 사용된 조인 컬럼(예: DEPTNO)에도 SELECT 절에서 테이블명이나 별칭(D.DEPTNO)을 붙이면 오류가 발생한다.", "NATURAL JOIN과 USING 절은 두 테이블의 조인 조건을 더욱 명확히 하기 위해 하나의 JOIN 문에 함께 쓸 수 있다."]',3,'④ NATURAL JOIN과 USING 절은 두 테이블의 조인 조건을 더욱 명확히 하기 위해 하나의 JOIN 문에 함께 쓸 수 있다.','','NATURAL JOIN, USING, 식별자 금지, 데이터 타입','NATURAL JOIN과 USING 절, ON 절은 함께 사용할 수 없습니다. 또한 위 code_or_log의 `SELECT D.DEPTNO ... USING (DEPTNO)` 역시 조인 컬럼인 DEPTNO에 별칭 `D.`를 붙였기 때문에 실제로 에러가 발생합니다(조인 컬럼은 `DEPTNO`처럼 식별자 없이 써야 함).','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','NATURAL JOIN & USING 절의 핵심 규칙: 조인에 참여하는 컬럼에는 절대 테이블명/Alias를 붙이지 않는다!');
INSERT INTO "questions" VALUES(56,3,56,2,4,1,'LEFT OUTER JOIN에서 ON 절 조건 vs WHERE 절 조건 결과 차이','아래 TAB1, TAB2 테이블에 대하여 SQL1과 SQL2를 각각 실행했을 때 출력되는 결과 건수로 올바른 것은?','TAB1 (C1)         TAB2 (C1, C2)
1                   1, 2
2                   2, 5
3                   3, 1

SQL1) SELECT * FROM TAB1 A LEFT OUTER JOIN TAB2 B
      ON (A.C1 = B.C1 AND B.C2 BETWEEN 1 AND 3);

SQL2) SELECT * FROM TAB1 A LEFT OUTER JOIN TAB2 B
      ON (A.C1 = B.C1)
      WHERE B.C2 BETWEEN 1 AND 3;','["SQL1: 3건, SQL2: 2건", "SQL1: 2건, SQL2: 2건", "SQL1: 3건, SQL2: 3건", "SQL1: 2건, SQL2: 3건"]',0,'① SQL1: 3건, SQL2: 2건','','LEFT OUTER JOIN, ON 절 필터, WHERE 절 필터','• SQL1: `B.C2 BETWEEN 1 AND 3`이 ON 절에 있으므로, 조인 시점에 TAB2의 C1=2 행(C2=5)만 매칭에서 탈락하고 기준 테이블 TAB1의 행(1, 2, 3)은 모두 보존되어 총 3건이 출력됩니다(2번 행의 B 컬럼들은 NULL).
• SQL2: 먼저 LEFT JOIN으로 3건이 만들어진 뒤 WHERE 절에서 `B.C2 BETWEEN 1 AND 3`으로 필터링하므로 B.C2=5인 2번 행이 탈락해 총 2건만 출력됩니다(사실상 INNER JOIN과 동일 결과).','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','OUTER JOIN 시 B 테이블 조건을 WHERE에 쓰면 NULL 행이 다 날아가 INNER JOIN처럼 변합니다! 반드시 ON 절에 두어야 합니다.');
INSERT INTO "questions" VALUES(57,3,57,2,4,1,'Oracle (+) 기호 외부조인을 ANSI 표준 OUTER JOIN으로 변환','아래 Oracle 전용 문법의 조인 쿼리를 ANSI 표준 SQL 문법으로 올바르게 변환한 것은?','SELECT A.EMPNO, A.ENAME, B.DNAME
FROM EMP A, DEPT B
WHERE A.DEPTNO(+) = B.DEPTNO;','["FROM EMP A LEFT OUTER JOIN DEPT B ON A.DEPTNO = B.DEPTNO", "FROM EMP A RIGHT OUTER JOIN DEPT B ON A.DEPTNO = B.DEPTNO", "FROM EMP A FULL OUTER JOIN DEPT B ON A.DEPTNO = B.DEPTNO", "FROM EMP A INNER JOIN DEPT B ON A.DEPTNO = B.DEPTNO"]',1,'② FROM EMP A RIGHT OUTER JOIN DEPT B ON A.DEPTNO = B.DEPTNO','','Oracle (+), OUTER JOIN, RIGHT OUTER JOIN, ANSI 표준','Oracle의 `(+)` 기호는 데이터가 부족해서 NULL이 채워지는 쪽에 붙입니다. `A.DEPTNO(+) = B.DEPTNO`는 A(EMP) 쪽이 NULL로 채워지고 B(DEPT)가 기준 테이블이므로 ANSI 표준으로는 `EMP A RIGHT OUTER JOIN DEPT B` (또는 `DEPT B LEFT OUTER JOIN EMP A`)가 됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','(+)가 붙은 쪽이 NULL이 채워지는 쪽 → 반대쪽 테이블이 기준(주) 테이블!');
INSERT INTO "questions" VALUES(58,3,58,2,4,1,'FULL OUTER JOIN과 집합 연산자 등가 SQL 판별','두 테이블 TBL1과 TBL2에 대해 (1), (2), (3)의 SQL을 실행했을 때, 실행 결과가 항상 같은 것끼리 묶인 것은? (단, ID는 각 테이블의 PK이며 문법 오타는 보정된 것으로 가정)','(1) SELECT A.ID, B.ID FROM TBL1 A FULL OUTER JOIN TBL2 B ON A.ID = B.ID;

(2) SELECT A.ID, B.ID FROM TBL1 A LEFT OUTER JOIN TBL2 B ON A.ID = B.ID
    UNION ALL
    SELECT A.ID, B.ID FROM TBL1 A RIGHT OUTER JOIN TBL2 B ON A.ID = B.ID;

(3) SELECT A.ID, B.ID FROM TBL1 A, TBL2 B WHERE A.ID = B.ID
    UNION ALL
    SELECT A.ID, NULL FROM TBL1 A WHERE NOT EXISTS (SELECT 1 FROM TBL2 B WHERE A.ID = B.ID)
    UNION ALL
    SELECT NULL, B.ID FROM TBL2 B WHERE NOT EXISTS (SELECT 1 FROM TBL1 A WHERE B.ID = A.ID);','["(1), (2)", "(1), (3)", "(2), (3)", "(1), (2), (3)"]',1,'② (1), (3)','','FULL OUTER JOIN, UNION ALL, NOT EXISTS, 중복 제거','(1) FULL OUTER JOIN은 (교집합) + (TBL1에만 있는 행) + (TBL2에만 있는 행)을 반환하며 (3)의 3개 SELECT를 UNION ALL한 결과와 정확히 일치합니다. 반면 (2)는 LEFT JOIN과 RIGHT JOIN을 UNION ALL 했으므로 교집합 영역이 2번 중복 출력됩니다(UNION을 써야 FULL OUTER JOIN과 동일).','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','FULL OUTER JOIN = (LEFT JOIN) UNION (RIGHT JOIN) [중복제거 UNION 필수!].');
INSERT INTO "questions" VALUES(59,3,59,2,4,1,'SELF JOIN을 수행해야 하는 데이터 구조','SQL에서 동일 테이블을 두 번 이상 참조하여 조인하는 SELF JOIN을 수행해야 하는 경우로 가장 적절한 것은?','SELECT E.ENAME AS 사원명, M.ENAME AS 관리자명
FROM EMP E LEFT OUTER JOIN EMP M ON E.MGR = M.EMPNO;','["한 테이블 내에서 두 컬럼 이상이 서로 내부적인 연관관계(예: 사원번호와 관리자사번)를 가지고 있다.", "두 개의 서로 다른 테이블에 연관된 컬럼은 없으나 모든 조합을 조인해야 한다.", "두 테이블에 공통 컬럼이 존재하고 두 테이블이 1:M 연관관계가 있다.", "한 테이블의 모든 컬럼을 중복 제거하여 단일 행으로 요약해야 한다."]',0,'① 한 테이블 내에서 두 컬럼 이상이 서로 내부적인 연관관계(예: 사원번호와 관리자사번)를 가지고 있다.','','SELF JOIN, 계층 구조, MGR, EMPNO','SELF JOIN은 하나의 테이블 내에서 두 컬럼이 상하·계층적 연관관계를 가질 때(예: EMP 테이블의 MGR이 같은 테이블의 EMPNO를 참조), 같은 테이블에 서로 다른 별칭(E, M)을 부여해 조인하는 기법입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','SELF JOIN 시 반드시 서로 다른 테이블 별칭(Alias)을 부여해야 합니다.');
INSERT INTO "questions" VALUES(60,3,60,2,4,1,'CROSS JOIN (카티션 곱) 결과 행 수와 표준 문법','4개의 행을 가진 EMP 테이블과 3개의 행을 가진 DEPT 테이블을 대상으로 아래 두 SQL 문장을 실행했을 때, 사례 2의 빈칸에 들어갈 키워드와 출력 행의 개수로 올바른 것은?','-- [사례 1]
SELECT ENAME, DNAME FROM EMP, DEPT;

-- [사례 2]
SELECT ENAME, DNAME FROM EMP (      ) DEPT;','["NATURAL JOIN / 4건", "CROSS JOIN / 12건", "CROSS JOIN / 7건", "INNER JOIN / 12건"]',1,'② CROSS JOIN / 12건','','CROSS JOIN, 카티션 곱, M×N','조인 조건 없이 두 테이블을 나열한 사례 1은 카티션 곱(Cartesian Product)이며, ANSI 표준 SQL에서는 `CROSS JOIN`으로 표현합니다. 결과 행 수는 두 테이블 행 수의 곱인 4 × 3 = 12건이 됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','CROSS JOIN에는 ON 절이나 USING 절을 사용할 수 없습니다.');
INSERT INTO "questions" VALUES(61,2,61,2,4,1,'INNER JOIN + GROUP BY + HAVING COUNT 조건 결합','아래 테이블 스키마에서 "구매 이력이 있는 고객 중 구매 횟수가 5회 이상인 고객의 이름과 등급을 출력하시오"라는 질의에 대해 (ㄱ), (ㄴ)에 들어갈 구문으로 가장 적절한 것은?','[테이블]
고객(고객번호[PK], 이름, 등급)
구매이력(구매번호[PK], 구매금액, 고객번호[FK])

[SQL]
SELECT A.이름, A.등급
FROM 고객 A
(  ㄱ  )
GROUP BY A.이름, A.등급
(  ㄴ  );','["(ㄱ) INNER JOIN 구매이력 B ON A.고객번호 = B.고객번호\n(ㄴ) HAVING SUM(B.구매번호) >= 5", "(ㄱ) INNER JOIN 구매이력 B ON A.고객번호 = B.고객번호\n(ㄴ) HAVING COUNT(B.구매번호) >= 5", "(ㄱ) LEFT OUTER JOIN 구매이력 B ON A.고객번호 = B.고객번호\n(ㄴ) HAVING SUM(B.구매번호) >= 5", "(ㄱ) INNER JOIN 구매이력 B ON A.고객번호 = B.고객번호\n(ㄴ) WHERE B.구매번호 >= 5"]',1,'② (ㄱ) INNER JOIN 구매이력 B ON A.고객번호 = B.고객번호 / (ㄴ) HAVING COUNT(B.구매번호) >= 5','','INNER JOIN, GROUP BY, HAVING COUNT','구매 이력이 있는 고객만 대상이므로 INNER JOIN으로 고객번호를 연결하고, 고객별 구매 횟수(건수)가 5회 이상인 그룹을 필터링해야 하므로 GROUP BY 뒤에 `HAVING COUNT(B.구매번호) >= 5`를 작성해야 합니다(SUM이 아닌 COUNT, WHERE가 아닌 HAVING).','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','건수 = COUNT, 그룹 필터링 = HAVING!');
INSERT INTO "questions" VALUES(62,3,62,2,4,1,'집합 연산자 4종 (UNION · UNION ALL · INTERSECT · MINUS) 특징','SQL의 집합 연산자에 대한 설명으로 가장 부적절한 것은?','집합 A = {가, 나, 다, 라},  집합 B = {다, 라, 마, 바}','["집합 A와 B의 교집합 {다, 라}를 구하는 SQL 집합 연산자는 INTERSECT이다.", "UNION은 중복을 제거하고 정렬 작업을 수행하므로 정렬·중복제거를 하지 않는 UNION ALL보다 일반적으로 느리다.", "집합 연산자 사용 시 두 SELECT 문장의 컬럼 개수와 각 위치의 데이터 타입이 일치해야 하며, 컬럼명이 다르면 첫 번째 SELECT의 컬럼명이 결과 헤더로 사용된다.", "ORDER BY 절은 집합 연산으로 연결되는 개별 SELECT 문장마다 각각 자유롭게 작성할 수 있다."]',3,'④ ORDER BY 절은 집합 연산으로 연결되는 개별 SELECT 문장마다 각각 자유롭게 작성할 수 있다.','','UNION, UNION ALL, INTERSECT, MINUS, EXCEPT, ORDER BY','집합 연산자 사용 시 ORDER BY 절은 개별 SELECT 문장 중간에 넣을 수 없고(인라인 뷰로 감싸지 않는 한), 전체 SQL 문장의 **가장 마지막에 한 번만** 사용할 수 있습니다. 참고로 SQL Server에서는 차집합 연산자로 MINUS 대신 EXCEPT를 사용합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','집합 연산자 3대 규칙: ① 컬럼 개수 동일 ② 대응 컬럼 데이터 타입 호환 ③ ORDER BY는 맨 마지막에 한 번만!');
INSERT INTO "questions" VALUES(63,3,63,2,4,1,'UNION과 UNION ALL 혼합 서브쿼리 결과 건수 추론','아래 TBL1, TBL2 테이블에 대하여 UNION과 UNION ALL이 혼합된 SQL을 수행했을 때의 결과로 가장 적절한 것은?','TBL1 (COL1, COL2)      TBL2 (COL1, COL2)
AA | A1                AA | A1
AB | A2                AB | A2
                       AC | A3
                       AD | A4

[SQL]
SELECT COL1, COL2, COUNT(*) AS CNT
FROM (
  SELECT COL1, COL2 FROM TBL1
  UNION
  SELECT COL1, COL2 FROM TBL2
  UNION ALL
  SELECT COL1, COL2 FROM TBL1
)
GROUP BY COL1, COL2
ORDER BY COL1;','["(AA,A1,2), (AB,A2,2), (AC,A3,1), (AD,A4,1)", "(AA,A1,3), (AB,A2,3), (AC,A3,1), (AD,A4,1)", "(AA,A1,1), (AB,A2,1), (AC,A3,1), (AD,A4,1)", "(AA,A1,3), (AB,A2,3), (AC,A3,2), (AD,A4,2)"]',0,'① (AA,A1,2), (AB,A2,2), (AC,A3,1), (AD,A4,1)','','UNION, UNION ALL, 집합 연산 우선순위, 위에서 아래로','동일한 우선순위를 갖는 집합 연산자(UNION, UNION ALL)는 **위에서 아래로** 순차 평가됩니다.
1단계 `TBL1 UNION TBL2`: 중복 제거되어 {(AA,A1), (AB,A2), (AC,A3), (AD,A4)} 4건.
2단계 `UNION ALL TBL1`: 중복 허용해 {(AA,A1), (AB,A2)} 2건 추가.
따라서 GROUP BY 결과 AA와 AB는 CNT=2, AC와 AD는 CNT=1이 됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','Oracle에서 INTERSECT는 UNION/UNION ALL/MINUS보다 우선순위가 높으며, 나머지는 위에서 아래로 실행됩니다.');
INSERT INTO "questions" VALUES(64,3,64,2,4,1,'서브쿼리의 사용 위치 및 특징 판별','아래 서브쿼리에 대한 설명 중 옳은 것끼리만 묶인 것은?','가) 서브쿼리는 단일 행(Single Row) 또는 복수 행(Multi Row) 비교 연산자와 함께 사용할 수 있다.
나) 서브쿼리는 SELECT 절, FROM 절, WHERE 절, HAVING 절, ORDER BY 절 등에서 사용할 수 있다.
다) 서브쿼리의 결과가 복수 행을 반환하는 경우에는 ''='', ''<='', ''>='' 등의 단일 행 연산자와 함께 사용할 수 없다.
라) 연관(Correlated) 서브쿼리는 서브쿼리가 메인쿼리 컬럼을 전혀 포함하지 않고 독립적으로 실행되는 서브쿼리이다.','["나, 라", "가, 나, 라", "가, 나, 다", "가, 다, 라"]',2,'③ 가, 나, 다','','서브쿼리, 연관 서브쿼리, 인라인뷰, 스칼라 서브쿼리','라)는 비연관(Uncorrelated) 서브쿼리에 대한 설명입니다. 연관(Correlated) 서브쿼리는 서브쿼리 내부에 메인쿼리의 컬럼을 참조하여 메인쿼리의 각 행마다 반복 실행되는 서브쿼리입니다. 참고로 GROUP BY 절에는 서브쿼리를 사용할 수 없습니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','서브쿼리 불가 위치: GROUP BY 절! | 서브쿼리 내 ORDER BY: 인라인 뷰(Top-N) 외 일반 중첩 서브쿼리에서는 불가.');
INSERT INTO "questions" VALUES(65,3,65,2,4,1,'다중 행 서브쿼리 비교 연산자 (IN · ANY · ALL · > ALL vs > ANY)','서브쿼리가 {100, 200, 300} 3개의 값을 반환할 때, 메인쿼리 조건식의 의미와 단일행/다중행 연산자 사용 규칙으로 가장 부적절한 것은?','WHERE SAL > ANY (100, 200, 300)
WHERE SAL > ALL (100, 200, 300)','["WHERE SAL > ANY (100, 200, 300) 은 SAL > 100 (서브쿼리 결과의 최솟값보다 큼)과 동일하다.", "WHERE SAL > ALL (100, 200, 300) 은 SAL > 300 (서브쿼리 결과의 최댓값보다 큼)과 동일하다.", "다중 행 서브쿼리 연산자(IN, ANY, ALL)는 서브쿼리가 우연히 1건 이하의 행만 반환하는 경우에도 문법적으로 사용할 수 있다.", "WHERE SAL <> ANY (100, 200, 300) 은 SAL이 100, 200, 300 중 어느 것과도 같지 않은 행만 출력한다."]',3,'④ WHERE SAL <> ANY (100, 200, 300) 은 SAL이 100, 200, 300 중 어느 것과도 같지 않은 행만 출력한다.','','ANY, ALL, IN, <> ANY 함정, 다중행 서브쿼리','`ANY`는 OR 조건입니다. 따라서 `SAL <> ANY (100, 200, 300)`은 `(SAL != 100 OR SAL != 200 OR SAL != 300)`이 되므로 SAL이 100이어도 `100 != 200`이 참이 되어 NULL을 제외한 **모든 행이 참**이 됩니다! 어느 것과도 같지 않으려면 `<> ALL` (또는 `NOT IN`)을 써야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','ANY = OR (하나라도 만족) | ALL = AND (모두 만족). `<> ANY` 함정에 절대 속지 마세요!');
INSERT INTO "questions" VALUES(66,3,66,2,4,1,'연관 서브쿼리와 EXISTS 연산자 동작 결과 건수','아래 STUDENT와 DEPARTMENT 테이블에 대하여 EXISTS를 사용한 SQL 문장의 실행 결과 건수로 올바른 것은?','STUDENT (student_id, st_name, dept_id)
101 Yoo 1 | 102 Kim 3 | 103 Lee 2 | 104 Park 1 | 105 Choi 2 | 106 Jeong 1

DEPARTMENT (dept_id, dept_name)
1 컴퓨터공학과 | 2 원자력공학과 | 3 전자계산학과

[SQL]
SELECT COUNT(*)
FROM student s
WHERE EXISTS (
  SELECT 1 FROM department d
  WHERE s.dept_id = d.dept_id AND d.dept_id = 3
);','["0", "1", "3", "6"]',1,'② 1','','EXISTS, 연관 서브쿼리, Semi-Join, COUNT(*)','EXISTS는 서브쿼리의 SELECT 절 값(1, ''X'' 등)과 무관하게 서브쿼리를 만족하는 행이 1건이라도 존재하면 TRUE를 반환합니다. dept_id가 3인 학생은 (102 Kim 3) 1명뿐이므로 COUNT(*)는 1입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','EXISTS는 조건을 만족하는 첫 번째 행을 찾는 즉시 TRUE를 반환하고 탐색을 멈추므로(Short-circuit) 대용량에서 IN보다 유리할 때가 많습니다.');
INSERT INTO "questions" VALUES(67,3,67,2,4,1,'EXISTS 서브쿼리 내 HAVING COUNT(*) 비교 해석','아래 [회원], [메일발송], [이벤트] 테이블 모델을 기준으로 작성된 SQL 문장에 대한 설명으로 가장 올바른 것은?','회원(회원ID, 회원명, 이메일) / 이벤트(이벤트ID, 시작일자) / 메일발송(이벤트ID, 회원ID, 발송일자)

SELECT A.회원ID, A.회원명, A.이메일
FROM 회원 A
WHERE EXISTS (
  SELECT 1
  FROM 이벤트 B, 메일발송 C
  WHERE B.시작일자 >= ''2021.10.01''       -- ⓐ
    AND B.이벤트ID = C.이벤트ID
    AND A.회원ID = C.회원ID             -- ⓑ
  HAVING COUNT(*) < (
    SELECT COUNT(*) FROM 이벤트 WHERE 시작일자 >= ''2021.10.01''
  )                                     -- ⓒ
);','["2021.10.01 이후 시작된 이벤트에 대해 메일 발송 기록이 있는 모든 회원을 추출하는 SQL이다.", "ⓑ를 제거하고 EXISTS 연산자를 IN 연산자로 변경해도 결과는 항상 동일하다.", "ⓒ는 2021.10.01 이후 시작된 전체 이벤트 건수와 해당 회원의 발송 건수를 비교해 일부만 발송된(전체 미만) 회원을 판별하는 조건이다.", "GROUP BY 없이 HAVING 절을 단독으로 사용했으므로 문법 에러가 발생한다."]',2,'③ ⓒ는 2021.10.01 이후 시작된 전체 이벤트 건수와 해당 회원의 발송 건수를 비교해 일부만 발송된(전체 미만) 회원을 판별하는 조건이다.','','EXISTS, HAVING COUNT(*), GROUP BY 생략, 연관 서브쿼리','서브쿼리 전체가 하나의 그룹으로 집계될 때는 GROUP BY 없이도 HAVING COUNT(*)를 사용할 수 있습니다(④ 오답). 단, 메일발송 기록이 0건인 회원은 COUNT(*)=0 이 되어 조건 `0 < 전체이벤트수`를 만족하므로 결국 메일발송이 1건도 없거나 일부만 발송된 회원이 조회됩니다(① 오답). ③이 정확한 해석입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','GROUP BY 없이 SELECT/HAVING에 집계함수를 쓰면 테이블 전체를 1개 그룹으로 봅니다!');
INSERT INTO "questions" VALUES(68,4,68,2,4,1,'다중 컬럼 서브쿼리 (Pairwise vs Unpairwise 비교)','EMP 테이블에 아래 데이터가 존재할 때, Pairwise 다중 컬럼 서브쿼리(SQL1)와 Unpairwise 단일 컬럼 서브쿼리 조합(SQL2)의 결과 건수 차이로 올바른 것은?','EMP (EMPNO, DEPTNO, SAL)
(1, 10, 1000), (2, 20, 2000), (3, 10, 2000), (4, 20, 1000)
-- 조건 대상: (DEPTNO=10, SAL=1000) 과 (DEPTNO=20, SAL=2000)

SQL1) SELECT EMPNO FROM EMP
      WHERE (DEPTNO, SAL) IN ((10, 1000), (20, 2000));

SQL2) SELECT EMPNO FROM EMP
      WHERE DEPTNO IN (10, 20) AND SAL IN (1000, 2000);','["SQL1: 2건, SQL2: 4건", "SQL1: 4건, SQL2: 2건", "SQL1: 2건, SQL2: 2건", "SQL1: 오류발생, SQL2: 4건"]',0,'① SQL1: 2건, SQL2: 4건','','다중 컬럼 서브쿼리, Pairwise, Unpairwise','SQL1(Pairwise)은 (DEPTNO, SAL) 쌍이 정확히 (10, 1000) 또는 (20, 2000)인 행만 선택하므로 1, 2번 2건만 출력됩니다. 반면 SQL2(Unpairwise)는 DEPTNO가 10 또는 20이면서 SAL이 1000 또는 2000인 모든 조합((10, 2000), (20, 1000) 포함)을 허용하므로 1, 2, 3, 4번 총 4건이 출력됩니다.','SQLD 2024 개정 출제기준 핵심문제','참고: SQL Server는 `(A, B) IN (SELECT ...)` 다중 컬럼 쌍 비교 문법을 직접 지원하지 않으며 Oracle 등에서 지원합니다.');
INSERT INTO "questions" VALUES(69,5,69,2,4,1,'NOT IN과 NOT EXISTS에서 NULL 값 포함 시 동작 차이','서브쿼리의 반환 결과 집합에 NULL 값이 포함되어 있을 때(예: {10, 20, NULL}), `WHERE DEPTNO NOT IN (서브쿼리)`의 결과 건수가 0건이 되는 이유와 해결 방법으로 가장 적절한 것은?','SELECT ENAME FROM EMP
WHERE DEPTNO NOT IN (SELECT DEPTNO FROM DEPT_TEMP); -- 결과: (10, 20, NULL)','["NOT IN은 내부적으로 OR 조건으로 전개되며 NULL 비교가 TRUE가 되어 전체가 0건이 된다.", "NOT IN은 `DEPTNO != 10 AND DEPTNO != 20 AND DEPTNO != NULL`로 전개되며, `!= NULL`이 UNKNOWN이 되어 전체 AND가 FALSE(UNKNOWN) 처리된다. 서브쿼리에 IS NOT NULL 조건을 추가하거나 NOT EXISTS를 써야 한다.", "IN 연산자 역시 서브쿼리에 NULL이 포함되면 무조건 결과 건수가 0건이 된다.", "NOT EXISTS도 서브쿼리 결과에 NULL이 있으면 무조건 0건을 반환한다."]',1,'② NOT IN은 `DEPTNO != 10 AND DEPTNO != 20 AND DEPTNO != NULL`로 전개되며, `!= NULL`이 UNKNOWN이 되어 전체 AND가 FALSE(UNKNOWN) 처리된다. 서브쿼리에 IS NOT NULL 조건을 추가하거나 NOT EXISTS를 써야 한다.','','NOT IN, NOT EXISTS, NULL, UNKNOWN, 3값 논리','IN은 OR 조건이므로 NULL이 섞여 있어도 다른 일치 값(TRUE OR UNKNOWN = TRUE)을 반환하지만, NOT IN은 AND 조건이므로 하나라도 UNKNOWN이 되면 전체가 UNKNOWN이 되어 0건이 반환됩니다. NOT EXISTS는 조인 조건 매칭 여부(TRUE/FALSE)만 보므로 NULL이 있어도 정상 동작합니다.','K-Cert Hub SQLD 미니팩 계승 (2024 개정 기준)','SQLD & 정처기 실기 부동의 1위 함정! `NOT IN (NULL)` = 0건 | `NOT EXISTS` = 정상 반환.');
INSERT INTO "questions" VALUES(70,4,70,2,4,1,'스칼라 서브쿼리(Scalar Subquery) 반환 행 수 제약과 NULL 처리','SELECT 절에 위치하는 스칼라 서브쿼리(Scalar Subquery)에 대한 설명으로 가장 부적절한 것은?','SELECT E.EMPNO, E.ENAME,
       (SELECT D.DNAME FROM DEPT D WHERE D.DEPTNO = E.DEPTNO) AS DNAME
FROM EMP E;','["스칼라 서브쿼리는 한 행, 한 컬럼(1×1)의 단일 값만 반환해야 한다.", "스칼라 서브쿼리가 특정 메인 행에 대해 2건 이상의 행을 반환하면 런타임 에러가 발생한다.", "스칼라 서브쿼리에서 조건을 만족하는 행이 0건이면 에러가 발생하지 않고 NULL을 반환한다(OUTER JOIN과 유사).", "스칼라 서브쿼리 내부에서는 메인쿼리(EMP E)의 컬럼을 참조할 수 없다."]',3,'④ 스칼라 서브쿼리 내부에서는 메인쿼리(EMP E)의 컬럼을 참조할 수 없다.','','스칼라 서브쿼리, 단일값, 2건 이상 에러, 0건 NULL','스칼라 서브쿼리는 위 예제(`WHERE D.DEPTNO = E.DEPTNO`)처럼 메인쿼리의 컬럼을 참조하는 연관 서브쿼리 형태로 매우 자주 사용됩니다. 0건 반환 시 NULL을 반환해 LEFT OUTER JOIN과 유사한 결과를 내며, 2건 이상 반환 시 오류가 발생합니다.','SQLD 2024 개정 출제기준 핵심문제','스칼라 서브쿼리 3원칙: 1건=값, 0건=NULL, 2건 이상=에러!');
INSERT INTO "questions" VALUES(71,5,71,2,4,2,'LEFT OUTER JOIN ON 절 vs WHERE 절 필터 조건 위치 (단답)','LEFT OUTER JOIN 수행 시 기준 테이블(왼쪽)의 모든 행을 NULL 매칭 포함하여 그대로 유지하면서 오른쪽 테이블(B)의 조건(예: B.STATUS = ''Y'')만 조인 단계에서 거르고 싶다면, 해당 조건은 WHERE 절이 아닌 어느 절에 작성해야 하는지 대문자로 쓰시오.','SELECT A.ID, B.VAL
FROM TBL_A A LEFT OUTER JOIN TBL_B B
  (    ) (A.ID = B.ID AND B.STATUS = ''Y'');','[]',-1,'ON','ON|on|ON 절|ON절','LEFT OUTER JOIN, ON 절, 조인 조건','OUTER JOIN에서 비기준(오른쪽) 테이블에 대한 필터 조건을 WHERE 절에 두면 NULL로 채워진 행들이 모두 제거되어 INNER JOIN과 같은 결과가 됩니다. 조인 대상만 제한하고 왼쪽 행을 보존하려면 반드시 ON 절에 함께 기술해야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','OUTER JOIN에서 오른쪽 테이블 필터 조건 = ON 절에 위치!');
INSERT INTO "questions" VALUES(72,5,72,2,4,2,'NOT IN 서브쿼리 NULL 함정 회피 대체 연산자 (단답)','서브쿼리 결과에 NULL 값이 포함되어 있을 때 `NOT IN` 사용 시 0건이 반환되는 문제를 회피하기 위해, 서브쿼리에 `IS NOT NULL`을 추가하는 방법 외에 `NOT IN` 대신 사용할 수 있는 SQL 연산자 키워드를 대문자로 쓰시오.','SELECT * FROM DEPT D
WHERE (        ) (SELECT 1 FROM EMP E WHERE E.DEPTNO = D.DEPTNO);','[]',-1,'NOT EXISTS','NOT EXISTS|not exists','NOT EXISTS, NOT IN, NULL 안전성','NOT EXISTS는 서브쿼리에서 조인 조건에 일치하는 행의 존재 여부(TRUE/FALSE)만 검사하므로 서브쿼리 테이블의 컬럼에 NULL이 존재하더라도 0건이 되는 함정 없이 정확히 차집합 결과를 반환합니다.','K-Cert Hub SQLD 미니팩 계승 (2024 개정 기준)','Anti-Join 구현 시 NULL 안전성을 위해 `NOT EXISTS` 사용을 습관화하세요.');
INSERT INTO "questions" VALUES(73,3,73,2,5,1,'GROUPING SETS 함수의 특징과 총계 출력 방법','GROUP BY 절에 사용하는 GROUPING SETS 함수에 대한 설명으로 가장 부적절한 것은?','SELECT DEPTNO, JOB, SUM(SAL)
FROM EMP
GROUP BY GROUPING SETS (DEPTNO, JOB, ());','["GROUPING SETS(A, B)는 GROUP BY A와 GROUP BY B의 결과를 UNION ALL 한 것과 동일하다.", "GROUPING SETS(A, B)는 인수의 나열 순서가 결과 행의 집계 구성에 영향을 주지 않는다.", "GROUPING SETS(A, B)는 기본적으로 전체 총계(Grand Total)를 함께 출력한다.", "GROUPING SETS(A, B, ())처럼 빈 괄호 () 또는 NULL을 인수로 추가하면 전체 총계도 함께 출력할 수 있다."]',2,'③ GROUPING SETS(A, B)는 기본적으로 전체 총계(Grand Total)를 함께 출력한다.','','GROUPING SETS, UNION ALL, 총계 미출력, ()','ROLLUP과 CUBE는 기본적으로 전체 총계를 포함하지만, GROUPING SETS는 명시된 그룹핑 대상들만 독립적으로 집계하므로 전체 총계를 출력하려면 반드시 `()` 또는 `NULL`을 인수로 추가해야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','GROUPING SETS(A, B) = A별 + B별 (총계 X) | GROUPING SETS(A, B, ()) = A별 + B별 + 총계.');
INSERT INTO "questions" VALUES(74,3,74,2,5,1,'ROLLUP(A, B) vs ROLLUP(B, A) 계층적 소계 차이','ROLLUP 함수의 동작 원리와 컬럼 순서에 따른 결과 차이에 대한 설명으로 가장 올바른 것은?','SELECT DEPTNO, JOB, SUM(SAL) FROM EMP GROUP BY ROLLUP(DEPTNO, JOB);
SELECT DEPTNO, JOB, SUM(SAL) FROM EMP GROUP BY ROLLUP(JOB, DEPTNO);','["ROLLUP(A, B)와 ROLLUP(B, A)는 나열 순서와 무관하게 항상 동일한 소계 그룹들을 출력한다.", "ROLLUP(A, B)는 (A, B)별 집계, A별 소계, 전체 총계 3가지 레벨을 출력하므로 인수의 순서에 따라 소계 기준이 달라진다.", "ROLLUP(A, B)는 B별 소계까지 자동으로 함께 출력한다.", "ROLLUP(A, B, C)는 총 2^3 = 8가지 레벨의 집계를 생성한다."]',1,'② ROLLUP(A, B)는 (A, B)별 집계, A별 소계, 전체 총계 3가지 레벨을 출력하므로 인수의 순서에 따라 소계 기준이 달라진다.','','ROLLUP, 계층적 소계, 순서 중요, N+1 레벨','ROLLUP은 오른쪽에서 왼쪽으로 컬럼을 하나씩 빼며 계층적 소계를 생성합니다. `ROLLUP(A, B)`는 `(A, B) → (A) → ()` 순서로 N+1=3가지 레벨을 출력하며, `ROLLUP(B, A)`는 `(B, A) → (B) → ()`를 출력하므로 순서가 중요합니다. 2^N개를 생성하는 것은 CUBE입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','ROLLUP(A, B) != ROLLUP(B, A) [순서 중요!] | CUBE(A, B) == CUBE(B, A) [순서 무관].');
INSERT INTO "questions" VALUES(75,4,75,2,5,1,'CUBE(A, B)와 GROUPING SETS 등가 변환','아래 `GROUP BY CUBE(DEPTNO, JOB)` 문장과 완전히 동일한 집계 결과를 출력하는 GROUPING SETS 표현식은?','SELECT DEPTNO, JOB, SUM(SAL) AS TOTAL_SAL
FROM EMP
GROUP BY CUBE(DEPTNO, JOB);','["GROUP BY GROUPING SETS ((DEPTNO, JOB), DEPTNO, ())", "GROUP BY GROUPING SETS ((DEPTNO, JOB), DEPTNO, JOB)", "GROUP BY GROUPING SETS ((DEPTNO, JOB), DEPTNO, JOB, ())", "GROUP BY GROUPING SETS (DEPTNO, JOB, ())"]',2,'③ GROUP BY GROUPING SETS ((DEPTNO, JOB), DEPTNO, JOB, ())','','CUBE, GROUPING SETS, 다차원 조합, 2^N','CUBE(DEPTNO, JOB)는 가능한 모든 다차원 조합인 ① (DEPTNO, JOB)별, ② DEPTNO별, ③ JOB별, ④ 전체 총계 () 총 2^2 = 4가지 레벨을 출력합니다. 참고로 ①번은 `ROLLUP(DEPTNO, JOB)`과 동일한 표현입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','CUBE(A, B) = GROUPING SETS((A, B), A, B, ()) | ROLLUP(A, B) = GROUPING SETS((A, B), A, ()).');
INSERT INTO "questions" VALUES(76,5,76,2,5,1,'ROLLUP vs CUBE vs GROUPING SETS 출력 행 수 비교','GROUP BY 대상 컬럼 (A, B)에서 A의 고유값이 3개, B의 고유값이 2개이고 모든 (A, B) 조합이 최소 1건씩 존재할 때, ROLLUP(A, B), CUBE(A, B), GROUPING SETS(A, B)를 실행한 총 출력 행의 개수를 순서대로 바르게 나열한 것은?','-- A 고유값: 3개 (a1, a2, a3)
-- B 고유값: 2개 (b1, b2)
-- (A, B) 실제 조합: 3 × 2 = 6개','["ROLLUP: 10행, CUBE: 12행, GROUPING SETS: 5행", "ROLLUP: 9행, CUBE: 12행, GROUPING SETS: 6행", "ROLLUP: 10행, CUBE: 11행, GROUPING SETS: 5행", "ROLLUP: 9행, CUBE: 11행, GROUPING SETS: 5행"]',0,'① ROLLUP: 10행, CUBE: 12행, GROUPING SETS: 5행','','ROLLUP 행 수, CUBE 행 수, GROUPING SETS 행 수','• ROLLUP(A, B): (A, B) 6행 + (A) 3행 + () 1행 = 10행
• CUBE(A, B): (A, B) 6행 + (A) 3행 + (B) 2행 + () 1행 = 12행
• GROUPING SETS(A, B): (A) 3행 + (B) 2행 = 5행.','K-Cert Hub SQLD 미니팩 계승 (2024 개정 기준)','조합별 행 수를 직접 더해 검산하면 실수를 완전히 없앨 수 있습니다.');
INSERT INTO "questions" VALUES(77,4,77,2,5,1,'GROUPING() 함수 반환값과 소계/총계 라벨링','ROLLUP 또는 CUBE와 함께 사용하는 `GROUPING(컬럼)` 함수에 대한 설명과 아래 SQL의 출력 라벨로 가장 적절한 것은?','SELECT CASE GROUPING(DEPTNO) WHEN 1 THEN ''ALL_DEPT'' ELSE TO_CHAR(DEPTNO) END AS DEPT,
       CASE GROUPING(JOB)    WHEN 1 THEN ''ALL_JOB''  ELSE JOB END AS JOB,
       SUM(SAL) AS TOTAL_SAL
FROM EMP
GROUP BY ROLLUP(DEPTNO, JOB);','["GROUPING(컬럼)은 해당 컬럼이 소계/총계 계산으로 인해 NULL로 집계된 행이면 1, 일반 데이터 그룹 행이면 0을 반환한다.", "GROUPING(컬럼)은 일반 그룹 행이면 1, 소계/총계 행이면 0을 반환한다.", "전체 총계(Grand Total) 행에서는 DEPT = 실제부서코드, JOB = ALL_JOB 으로 출력된다.", "원본 데이터의 DEPTNO에 실제 NULL 값이 존재하면 GROUPING(DEPTNO)는 1을 반환한다."]',0,'① GROUPING(컬럼)은 해당 컬럼이 소계/총계 계산으로 인해 NULL로 집계된 행이면 1, 일반 데이터 그룹 행이면 0을 반환한다.','','GROUPING 함수, 소계 1, 일반행 0, NULL 구분','GROUPING(컬럼)은 해당 컬럼이 GROUP BY 집계(소계/총계)에 의해 생략된 행이면 1, 실제 데이터 그룹이면 0을 반환합니다. 따라서 원본 데이터 자체에 들어있는 NULL(그룹핑 결과 NULL이 아닌 실제 NULL)에 대해서는 0을 반환하여 소계 NULL과 정확히 구별할 수 있습니다.','SQLD 2024 개정 출제기준 핵심문제','GROUPING(col) = 1 이면 "소계/총계로 합쳐진 행"! 전체 총계 행은 둘 다 1이므로 (ALL_DEPT, ALL_JOB).');
INSERT INTO "questions" VALUES(78,5,78,2,5,1,'RANK() vs DENSE_RANK() vs ROW_NUMBER() 동점자 순위 비교','점수(SCORE)가 (100, 90, 90, 80)인 4명의 학생에 대해 내림차순으로 `RANK()`, `DENSE_RANK()`, `ROW_NUMBER()`를 각각 적용했을 때 출력되는 순위 결과를 순서대로 나열한 것은?','SELECT SCORE,
       RANK() OVER (ORDER BY SCORE DESC) AS R1,
       DENSE_RANK() OVER (ORDER BY SCORE DESC) AS R2,
       ROW_NUMBER() OVER (ORDER BY SCORE DESC) AS R3
FROM STUDENT;','["RANK: (1,2,2,4) / DENSE_RANK: (1,2,2,3) / ROW_NUMBER: (1,2,3,4)", "RANK: (1,2,2,3) / DENSE_RANK: (1,2,2,4) / ROW_NUMBER: (1,2,3,4)", "RANK: (1,2,3,4) / DENSE_RANK: (1,2,2,3) / ROW_NUMBER: (1,2,2,4)", "RANK: (1,2,2,4) / DENSE_RANK: (1,2,3,4) / ROW_NUMBER: (1,2,2,3)"]',0,'① RANK: (1,2,2,4) / DENSE_RANK: (1,2,2,3) / ROW_NUMBER: (1,2,3,4)','','RANK, DENSE_RANK, ROW_NUMBER, 동점자 처리','• RANK(): 동점자에게 같은 순위 부여 후 다음 순위를 건너뜀 (1, 2, 2, 4)
• DENSE_RANK(): 동점자에게 같은 순위 부여 후 다음 순위를 연속 부여 (1, 2, 2, 3)
• ROW_NUMBER(): 동점자 여부와 무관하게 고유한 일련번호 부여 (1, 2, 3, 4).','K-Cert Hub SQLD 미니팩 계승 (2024 개정 기준)','세 순위 함수 모두 OVER() 내부에 ORDER BY 절이 필수입니다!');
INSERT INTO "questions" VALUES(79,3,79,2,5,1,'ROW_NUMBER() OVER(PARTITION BY ... ORDER BY ...) 그룹별 Top-1 추출','아래 추천내역 테이블에서 SQL을 수행했을 때 출력되는 결과로 가장 적절한 것은?','테이블: 추천내역 (추천경로, 추천인, 피추천인, 추천점수)
SNS      | 나한일 | 강감찬 | 75
SNS      | 이순신 | 강감찬 | 90
이벤트   | 홍길동 | 강감찬 | 80
이벤트   | 정치인 | 이순신 | 78
홈페이지 | 정치인 | 허민   | 93
홈페이지 | 홍두깨 | 심청이 | 99

[SQL]
SELECT 추천경로, 추천인, 피추천인, 추천점수
FROM (
  SELECT 추천경로, 추천인, 피추천인, 추천점수,
         ROW_NUMBER() OVER (PARTITION BY 추천경로 ORDER BY 추천점수 DESC) AS RNUM
  FROM 추천내역
)
WHERE RNUM = 1;','["(SNS, 나한일, 강감찬, 75), (이벤트, 정치인, 이순신, 78), (홈페이지, 정치인, 허민, 93)", "(홈페이지, 홍두깨, 심청이, 99) 1건만 출력", "(SNS, 이순신, 강감찬, 90), (이벤트, 홍길동, 강감찬, 80), (홈페이지, 홍두깨, 심청이, 99)", "전체 6건이 추천점수 내림차순으로 모두 출력"]',2,'③ (SNS, 이순신, 강감찬, 90), (이벤트, 홍길동, 강감찬, 80), (홈페이지, 홍두깨, 심청이, 99)','','ROW_NUMBER, PARTITION BY, 그룹별 1위 추출, 인라인뷰','`PARTITION BY 추천경로`로 추천경로별 그룹을 나누고 `ORDER BY 추천점수 DESC`로 각 그룹 내에서 점수가 가장 높은 행에 RNUM=1을 부여했습니다. 바깥 쿼리에서 `WHERE RNUM = 1`로 필터링하므로 각 추천경로별 최고 점수 행 3건이 출력됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','그룹별 최대/최소 1건 추출 패턴: 인라인뷰에서 `ROW_NUMBER() OVER(PARTITION BY 그룹 ORDER BY 기준 DESC)` 후 `WHERE RN = 1`.');
INSERT INTO "questions" VALUES(80,4,80,2,5,1,'RANK(값) WITHIN GROUP (ORDER BY ...) 일반 집계 함수형 순위','윈도우 함수가 아닌 일반 집계 함수 형태로 특정 값(예: 급여 3000)이 테이블 내 정렬 순서에서 몇 번째 순위에 해당하는지 확인하려 할 때 사용하는 올바른 SQL 구문은?','EMP 급여 데이터: (800, 1600, 2975, 3000, 5000)','["SELECT RANK(3000) OVER (ORDER BY SAL DESC) FROM EMP;", "SELECT RANK(3000) WITHIN GROUP (ORDER BY SAL DESC) FROM EMP;", "SELECT WITHIN GROUP (ORDER BY SAL DESC) RANK(3000) FROM EMP;", "SELECT DENSE_RANK() WITHIN GROUP (3000 ORDER BY SAL DESC) FROM EMP;"]',1,'② SELECT RANK(3000) WITHIN GROUP (ORDER BY SAL DESC) FROM EMP;','','RANK WITHIN GROUP, 가상 순위, 일반 집계함수','`RANK(값) WITHIN GROUP (ORDER BY 컬럼 [ASC|DESC])`는 해당 값이 정렬된 데이터 집합에 포함된다고 가정했을 때의 순위를 반환하는 집계 함수(1행 반환)입니다. 위 급여 데이터(5000, 3000, 2975, 1600, 800) 내림차순에서 3000의 순위는 2가 됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','RANK(값) 뒤에는 OVER가 아니라 `WITHIN GROUP (ORDER BY ...)`가 옵니다!');
INSERT INTO "questions" VALUES(81,4,81,2,5,1,'윈도우 함수 OVER 절 내부 문법 순서 및 특징','윈도우 함수(Window Function)에 대한 설명으로 가장 부적절한 것은?','SELECT ENAME, DEPTNO, SAL,
       SUM(SAL) OVER (PARTITION BY DEPTNO ORDER BY EMPNO) AS CUM_SAL
FROM EMP;','["윈도우 함수는 GROUP BY를 사용하지 않고도 기존 행의 수를 유지하면서 그룹별 합계·평균·순위 등을 함께 출력할 수 있다.", "OVER() 절 내부에서 절의 기술 순서는 반드시 PARTITION BY → ORDER BY → ROWS|RANGE 순서를 지켜야 한다.", "윈도우 함수는 SELECT 절이나 ORDER BY 절에서는 사용할 수 있으나, WHERE 절에서는 직접 사용할 수 없다.", "집계형 윈도우 함수(SUM, AVG, MIN, MAX, COUNT)를 사용할 때도 OVER() 내부에 ORDER BY 절을 반드시 생략 없이 적어야 한다."]',3,'④ 집계형 윈도우 함수(SUM, AVG, MIN, MAX, COUNT)를 사용할 때도 OVER() 내부에 ORDER BY 절을 반드시 생략 없이 적어야 한다.','','윈도우 함수, OVER 절 순서, WHERE 사용 불가, 누적합','순위 함수(RANK, DENSE_RANK, ROW_NUMBER), LAG/LEAD, NTILE 등은 ORDER BY가 필수이지만, 집계형 윈도우 함수(`SUM(SAL) OVER(PARTITION BY DEPTNO)` 또는 `SUM(SAL) OVER()`)는 ORDER BY를 생략하면 해당 파티션/전체 합계를 출력하며, ORDER BY를 적으면 누적합으로 동작합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','WHERE 절은 윈도우 함수보다 먼저 실행되므로 윈도우 함수 결과를 조건으로 쓰려면 인라인 뷰로 감싸야 합니다.');
INSERT INTO "questions" VALUES(82,3,82,2,5,1,'윈도우 프레임 ROWS vs RANGE 기본값(동점자 누적합 차이)','아래 T_WIN 테이블에 대해 SQL1(프레임 생략: 기본 RANGE)과 SQL2(ROWS 지정)를 실행했을 때, 각 행의 S1, S2 출력 결과로 올바른 것은?','T_WIN
ID | AMT
1  | 100
2  | 200
3  | 200
4  | 300

[SQL]
SELECT ID, AMT,
       SUM(AMT) OVER (ORDER BY AMT) AS S1,
       SUM(AMT) OVER (ORDER BY AMT ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS S2
FROM T_WIN;','["S1: (100, 500, 500, 800) / S2: (100, 300, 500, 800)", "S1: (100, 300, 500, 800) / S2: (100, 500, 500, 800)", "S1: (100, 300, 500, 800) / S2: (100, 300, 500, 800)", "S1: (100, 500, 500, 800) / S2: (100, 500, 500, 800)"]',0,'① S1: (100, 500, 500, 800) / S2: (100, 300, 500, 800)','','ROWS, RANGE, 기본 윈도우 프레임, 동점자 누적합','OVER 절에 ORDER BY만 있고 프레임을 생략하면 기본값은 `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`입니다. RANGE는 논리적 값 기준이므로 AMT가 200으로 같은 ID=2, 3 행을 하나의 묶음으로 처리해 둘 다 100+200+200 = 500이 됩니다. 반면 ROWS는 물리적 행 기준이므로 ID=2는 300, ID=3은 500이 됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','ORDER BY만 있을 때 기본값 = RANGE (동점자 한꺼번에 합산)! 물리적 순차 누적은 반드시 `ROWS` 명시!');
INSERT INTO "questions" VALUES(83,4,83,2,5,1,'윈도우 프레임 BETWEEN N PRECEDING AND N FOLLOWING 이동합 계산','아래 T_SALE 테이블에 대해 이동합 윈도우 함수를 실행했을 때, 3번째 행(DAY=3)과 4번째 행(DAY=4)의 MOV_SUM 값을 순서대로 바르게 나열한 것은?','T_SALE (DAY, AMT)
(1, 10), (2, 20), (3, 30), (4, 40)

[SQL]
SELECT DAY, AMT,
       SUM(AMT) OVER (ORDER BY DAY ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING) AS MOV_SUM
FROM T_SALE;','["60, 90", "90, 70", "60, 70", "50, 90"]',1,'② 90, 70','','ROWS BETWEEN, PRECEDING, FOLLOWING, 이동합','`ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING`은 [바로 앞 1행 ~ 현재 행 ~ 바로 뒤 1행]의 합을 구합니다.
• DAY=1: (10 + 20) = 30
• DAY=2: (10 + 20 + 30) = 60
• DAY=3: (20 + 30 + 40) = 90
• DAY=4: (30 + 40) = 70 (뒤 행 없음).','SQLD 2024 개정 출제기준 핵심문제','PRECEDING(이전 행), CURRENT ROW(현재 행), FOLLOWING(이후 행).');
INSERT INTO "questions" VALUES(84,4,84,2,5,1,'윈도우 프레임 시작점·끝점 키워드 사용 제약','윈도우 함수의 `ROWS|RANGE BETWEEN A AND B` 구문에서 시작점(A)과 끝점(B) 지정 시 문법 오류가 발생하는 잘못된 표현은?','','["ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW", "ROWS BETWEEN CURRENT ROW AND UNBOUNDED FOLLOWING", "ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING", "ROWS BETWEEN CURRENT ROW AND UNBOUNDED PRECEDING"]',3,'④ ROWS BETWEEN CURRENT ROW AND UNBOUNDED PRECEDING','','UNBOUNDED PRECEDING, UNBOUNDED FOLLOWING, 윈도우 프레임 제약','UNBOUNDED PRECEDING(파티션의 맨 처음 행)은 끝점(B)에 사용할 수 없으며, 반대로 UNBOUNDED FOLLOWING(파티션의 맨 마지막 행)은 시작점(A)에 사용할 수 없습니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','시작점 A는 항상 끝점 B보다 앞이거나 같아야 합니다(UNBOUNDED PRECEDING은 시작점 전용, UNBOUNDED FOLLOWING은 끝점 전용).');
INSERT INTO "questions" VALUES(85,3,85,2,5,1,'LAG()와 LEAD() 이전 행 · 이후 행 참조 함수','아래 EMP 테이블 데이터에 대하여 LAG 및 LEAD 함수를 사용한 SQL을 실행했을 때, 각 행의 PREV_SAL, NEXT_SAL 값 중 ''C'' 사원의 (PREV_SAL, NEXT_SAL) 결과로 올바른 것은?','EMP (ENAME, SAL)
A | 1000
B | 2000
C | 3000

[SQL]
SELECT ENAME, SAL,
       LAG(SAL, 2, 0) OVER (ORDER BY SAL) AS PREV_SAL,
       LEAD(SAL, 1, -1) OVER (ORDER BY SAL) AS NEXT_SAL
FROM EMP;','["(1000, -1)", "(2000, 0)", "(1000, 0)", "(0, -1)"]',0,'① (1000, -1)','','LAG, LEAD, offset, default 값','• `LAG(SAL, 2, 0)`: 현재 행 기준 2칸 이전 행의 SAL을 가져오고, 없으면 기본값 0을 반환합니다. C(3행)에서 2칸 이전은 A(1행)이므로 1000입니다.
• `LEAD(SAL, 1, -1)`: 현재 행 기준 1칸 이후 행의 SAL을 가져오고, 없으면 기본값 -1을 반환합니다. C(3행)는 마지막 행이므로 -1을 반환합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','LAG(컬럼, N, 기본값) = N행 이전 | LEAD(컬럼, N, 기본값) = N행 이후 (N 생략 시 1, 기본값 생략 시 NULL).');
INSERT INTO "questions" VALUES(86,4,86,2,5,1,'FIRST_VALUE()와 LAST_VALUE() 기본 프레임 함정 해결','부서 내에서 급여가 가장 높은 사원의 이름(LAST_VALUE 기준)을 모든 사원 행에 동일하게 출력하려고 아래 SQL1을 작성하였으나 의도와 다르게 각 행 자기 자신의 이름이 출력되었다. 이를 해결하기 위해 SQL2의 빈칸에 들어가야 할 프레임 지정은?','-- [SQL1: 의도 실패 — 매 행 자기 자신 출력]
SELECT ENAME, SAL, LAST_VALUE(ENAME) OVER (ORDER BY SAL) FROM EMP;

-- [SQL2: 수정]
SELECT ENAME, SAL,
       LAST_VALUE(ENAME) OVER (ORDER BY SAL (                    )) AS MAX_ENAME
FROM EMP;','["ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW", "ROWS BETWEEN CURRENT ROW AND CURRENT ROW", "ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING", "RANGE BETWEEN 1 PRECEDING AND CURRENT ROW"]',2,'③ ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING','','LAST_VALUE, FIRST_VALUE, UNBOUNDED FOLLOWING, 윈도우 프레임','ORDER BY만 쓰고 프레임을 생략하면 기본 프레임이 `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`이므로, LAST_VALUE는 매 행마다 "현재 행까지의 마지막 값(=자기 자신 또는 동점자 마지막)"을 반환합니다. 파티션 전체의 진짜 마지막 값을 보려면 끝점을 `UNBOUNDED FOLLOWING`까지 확장해야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','FIRST_VALUE는 기본 프레임에서도 첫 행이 포함되어 정상 작동하지만, LAST_VALUE는 반드시 `UNBOUNDED FOLLOWING` 프레임을 명시해야 전체 최댓값이 나옵니다!');
INSERT INTO "questions" VALUES(87,4,87,2,5,1,'NTILE(N) 버킷 분할 시 나머지 행 배분 규칙','총 7명의 사원이 있는 테이블에 대해 `NTILE(3) OVER (ORDER BY SAL DESC)`를 실행했을 때, 그룹 번호(1, 2, 3)별로 배정되는 사원 수의 분포로 올바른 것은?','SELECT ENAME, SAL, NTILE(3) OVER (ORDER BY SAL DESC) AS GRP FROM EMP; -- 총 7행','["1그룹: 3명, 2그룹: 2명, 3그룹: 2명", "1그룹: 2명, 2그룹: 2명, 3그룹: 3명", "1그룹: 3명, 2그룹: 3명, 3그룹: 1명", "1그룹: 2명, 2그룹: 3명, 3그룹: 2명"]',0,'① 1그룹: 3명, 2그룹: 2명, 3그룹: 2명','','NTILE, 버킷 분할, 나머지 우선 배분','NTILE(N)은 전체 행 수(7)를 N(3)으로 나눈 몫(2)만큼 각 그룹에 기본 배정하고, 나머지(7 mod 3 = 1) 행은 **앞쪽 그룹(1번 그룹부터)에 1개씩 우선 배분**합니다. 따라서 1그룹 3명, 2그룹 2명, 3그룹 2명이 됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','NTILE 나머지 배분: 무조건 1번 버킷부터 차례로 +1명씩!');
INSERT INTO "questions" VALUES(88,4,88,2,5,1,'비율 관련 윈도우 함수 (RATIO_TO_REPORT · CUME_DIST · PERCENT_RANK)','비율 관련 윈도우 함수 3종에 대한 설명으로 가장 부적절한 것은?','-- 4개 행의 값: (100, 200, 200, 500), 합계 = 1000','["RATIO_TO_REPORT(SAL) OVER () 는 파티션 내 전체 합계(1000) 대비 현재 행 급여의 비율을 구하므로 ORDER BY 절을 함께 사용할 수 없다.", "CUME_DIST() OVER (ORDER BY SAL) 은 현재 행 이하의 누적 행 수 비율을 반환하며 결과 범위는 0 < 값 <= 1 이다.", "PERCENT_RANK() OVER (ORDER BY SAL) 은 (순위 - 1) / (전체행수 - 1) 로 계산되며 첫 번째 행은 항상 0, 결과 범위는 0 <= 값 <= 1 이다.", "SQL Server와 Oracle 모두 RATIO_TO_REPORT 함수를 표준으로 동일하게 제공한다."]',3,'④ SQL Server와 Oracle 모두 RATIO_TO_REPORT 함수를 표준으로 동일하게 제공한다.','','RATIO_TO_REPORT, CUME_DIST, PERCENT_RANK, 비율 함수','RATIO_TO_REPORT는 Oracle에서 제공하는 함수이며 SQL Server에서는 지원하지 않습니다(SQL Server에서는 `SAL / SUM(SAL) OVER()`로 계산). 또한 CUME_DIST와 PERCENT_RANK는 ORDER BY가 필수이고, RATIO_TO_REPORT는 ORDER BY를 사용할 수 없습니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','CUME_DIST(0 초과~1 이하) vs PERCENT_RANK(0 이상~1 이하, 첫 행=0) | RATIO_TO_REPORT는 ORDER BY 금지!');
INSERT INTO "questions" VALUES(89,3,89,2,5,1,'계층형 질의 START WITH · CONNECT BY PRIOR 순방향/역방향 전개','사원(사원번호, 사원명, 관리자사번) 테이블에서 최상위 관리자(관리자사번 IS NULL)부터 시작하여 하위 사원으로 내려가는 **순방향 전개**를 수행하는 올바른 계층형 질의 구문은?','사원(사원번호, 사원명, 관리자사번)
• (100, 사장, NULL)
• (200, 부장, 100)
• (300, 대리, 200)','["START WITH 관리자사번 IS NULL CONNECT BY PRIOR 사원번호 = 관리자사번", "START WITH 관리자사번 IS NULL CONNECT BY PRIOR 관리자사번 = 사원번호", "START WITH 사원번호 = 300 CONNECT BY PRIOR 사원번호 = 관리자사번", "START WITH 관리자사번 IS NOT NULL CONNECT BY PRIOR 사원번호 = 관리자사번"]',0,'① START WITH 관리자사번 IS NULL CONNECT BY PRIOR 사원번호 = 관리자사번','','계층형 질의, START WITH, CONNECT BY PRIOR, 순방향 전개','`PRIOR` 키워드는 "직전(이전) 단계에서 읽은 행의 컬럼"을 의미합니다. 루트(100, 사장)에서 시작해 자식으로 내려가려면 이전 행의 `사원번호`(100)가 다음 행의 `관리자사번`(100)과 같아야 하므로 `CONNECT BY PRIOR 사원번호 = 관리자사번`이 순방향(Top-Down) 전개입니다. 반대로 `PRIOR 관리자사번 = 사원번호`는 자식이 부모를 찾는 역방향(Bottom-Up) 전개입니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','순방향 암기: `PRIOR 자식키 = 부모참조키` (예: `PRIOR 사원 = 관리자`) — PRIOR 쪽이 먼저 결정되는 부모 값!');
INSERT INTO "questions" VALUES(90,3,90,2,5,1,'계층형 질의 가상 컬럼 (LEVEL · CONNECT_BY_ISLEAF) 결과 추론','아래 계층 데이터를 대상으로 순방향 계층형 질의를 실행했을 때, 각 노드의 (LEVEL, CONNECT_BY_ISLEAF) 값으로 올바른 것은?','DEPT_HIER (DCODE, DNAME, PDEPT)
(1, ''사장실'', NULL)
(2, ''경영본부'', 1)
(3, ''개발본부'', 1)
(4, ''개발1팀'', 3)

SELECT DCODE, LEVEL, CONNECT_BY_ISLEAF AS ISLEAF
FROM DEPT_HIER
START WITH PDEPT IS NULL
CONNECT BY PRIOR DCODE = PDEPT;','["DCODE=2: (LEVEL=2, ISLEAF=1) / DCODE=3: (LEVEL=2, ISLEAF=0)", "DCODE=2: (LEVEL=2, ISLEAF=0) / DCODE=3: (LEVEL=2, ISLEAF=1)", "DCODE=1: (LEVEL=0, ISLEAF=0) / DCODE=4: (LEVEL=2, ISLEAF=1)", "DCODE=2: (LEVEL=1, ISLEAF=1) / DCODE=4: (LEVEL=3, ISLEAF=0)"]',0,'① DCODE=2: (LEVEL=2, ISLEAF=1) / DCODE=3: (LEVEL=2, ISLEAF=0)','','LEVEL, CONNECT_BY_ISLEAF, 리프 노드, 루트 레벨 1','루트(사장실, DCODE=1)의 LEVEL은 1부터 시작합니다. 경영본부(2)와 개발본부(3)는 LEVEL=2이며, 경영본부(2)는 하위에 자식 부서가 없는 최하위 노드이므로 CONNECT_BY_ISLEAF=1, 개발본부(3)는 개발1팀(4)을 자식으로 가지므로 CONNECT_BY_ISLEAF=0이 됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','루트 LEVEL = 1 | 최하위 리프 노드이면 CONNECT_BY_ISLEAF = 1, 자식이 있으면 0.');
INSERT INTO "questions" VALUES(91,4,91,2,5,1,'계층형 질의 함수 (CONNECT_BY_ROOT · SYS_CONNECT_BY_PATH · ORDER SIBLINGS BY)','Oracle 계층형 질의에서 제공하는 가상 함수 및 정렬 구문에 대한 설명으로 가장 부적절한 것은?','SELECT LEVEL, DNAME,
       CONNECT_BY_ROOT DNAME AS ROOT_NAME,
       SYS_CONNECT_BY_PATH(DNAME, ''>'') AS PATH
FROM DEPT_HIER
START WITH PDEPT IS NULL
CONNECT BY PRIOR DCODE = PDEPT
ORDER SIBLINGS BY DNAME ASC;','["CONNECT_BY_ROOT 컬럼명은 현재 행의 최상위 루트 노드에 해당하는 컬럼 값을 반환한다.", "SYS_CONNECT_BY_PATH(DNAME, ''>'')는 루트부터 현재 노드까지의 전개 경로를 구분자(''>'')로 연결하여 문자열로 반환한다.", "ORDER SIBLINGS BY는 계층 구조를 깨뜨리지 않으면서 같은 부모를 가진 형제(동일 레벨) 노드들 사이에서만 정렬을 수행한다.", "일반 ORDER BY 절을 사용하더라도 계층형 트리의 부모-자식 출력 순서는 절대로 깨지지 않는다."]',3,'④ 일반 ORDER BY 절을 사용하더라도 계층형 트리의 부모-자식 출력 순서는 절대로 깨지지 않는다.','','CONNECT_BY_ROOT, SYS_CONNECT_BY_PATH, ORDER SIBLINGS BY','계층형 질의 결과에 일반 `ORDER BY`를 사용하면 계층 트리 구조가 모두 무시되고 전체 행이 해당 컬럼 기준으로 재정렬됩니다. 계층 트리를 유지한 채 형제 노드 간 정렬을 하려면 반드시 `ORDER SIBLINGS BY`를 사용해야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','계층 유지 정렬 = `ORDER SIBLINGS BY`!');
INSERT INTO "questions" VALUES(92,5,92,2,5,2,'계층형 질의 WHERE 절 vs CONNECT BY 절 조건 필터링 차이 (단답)','계층형 질의에서 특정 노드(예: 개발본부)와 그 하위 자식 노드들 전체를 아예 전개하지 않고 가지치기(Pruning)로 제외하려면 `WHERE` 절이 아니라 어느 절에 조건을 추가해야 하는지 쓰시오. (예: OOO OO)','-- ''개발본부''뿐만 아니라 그 하위 부서(개발1팀 등)까지 전부 전개에서 제외하려면?
START WITH PDEPT IS NULL
(          ) PRIOR DCODE = PDEPT AND DNAME <> ''개발본부'';','[]',-1,'CONNECT BY','CONNECT BY|connect by|CONNECT BY 절|CONNECT BY절','CONNECT BY, 가지치기, WHERE 필터링 차이','WHERE 절에 조건을 쓰면 계층 전개를 모두 끝낸 뒤 해당 노드만 결과에서 제거하므로 하위 자식 노드는 살아남습니다. 반면 CONNECT BY 절에 추가 조건을 두면 연결 조건 자체가 성립하지 않아 해당 노드와 그 하위 서브트리 전체가 전개에서 제외됩니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','서브트리 전체 제외 = CONNECT BY 절 조건 | 해당 노드 1개만 제외 = WHERE 절 조건.');
INSERT INTO "questions" VALUES(93,5,93,2,5,2,'소계와 총계 출력 결과를 보고 GROUP BY 그룹함수 채우기 (단답)','아래 BUY_HIST 조회 결과에서 (AA, 월별), (AA, 소계), (BB, 월별), (BB, 소계), ..., 마지막 행 전체 총계(16건, 1200)가 출력되었다. SQL의 빈칸 ( )에 들어갈 알맞은 그룹 함수명을 대문자로 쓰시오.','CUST_ID | MONTH  | TOTAL_CNT | TOTAL_AMT
AA      | 202001 | 1         | 234
AA      | 202002 | 2         | 54
AA      | NULL   | 3         | 288
BB      | 202001 | 3         | 65
BB      | NULL   | 3         | 65
NULL    | NULL   | 6         | 353

[SQL]
SELECT CUST_ID, MONTH, COUNT(*) "TOTAL_CNT", SUM(AMOUNT) "TOTAL_AMT"
FROM BUY_HIST
GROUP BY (        ) (CUST_ID, MONTH);','[]',-1,'ROLLUP','ROLLUP|rollup','ROLLUP, 소계, 총계, GROUP BY','결과를 보면 (CUST_ID, MONTH)별 집계, CUST_ID별 소계(MONTH=NULL), 그리고 전체 총계(둘 다 NULL)만 출력되고 MONTH별 소계(CUST_ID=NULL, MONTH=202001)는 없으므로 `ROLLUP`이 사용되었습니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','CUBE였다면 (NULL, 202001) 같은 두 번째 컬럼 기준 소계 행도 함께 출력되었을 것입니다.');
INSERT INTO "questions" VALUES(94,5,94,2,5,2,'윈도우 함수 동점자 개별 행 누적합 프레임 키워드 (단답)','윈도우 함수에서 정렬 기준 컬럼(SAL)에 동일한 값이 존재할 때, 동점자를 한꺼번에 합산하지 않고 물리적인 행 순서대로 한 행씩 누적 합계를 계산하기 위해 빈칸에 들어가야 할 키워드를 대문자로 쓰시오.','SELECT ENAME, SAL,
       SUM(SAL) OVER (ORDER BY SAL (    ) BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS CUM_SAL
FROM EMP;','[]',-1,'ROWS','ROWS|rows','ROWS, RANGE, 누적합, 물리적 행 단위','RANGE는 동일한 값을 하나의 범위로 묶어 동시에 연산하고, `ROWS`는 값이 같더라도 물리적인 각 행 단위로 순차 연산을 수행합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','물리 행 단위 = `ROWS` | 논리 값 범위 = `RANGE` (기본값).');
INSERT INTO "questions" VALUES(95,1,95,2,6,1,'Oracle ROWNUM 동작 원리와 잘못된 조건식 판별','Oracle에서 제공하는 의사 컬럼(Pseudo Column)인 ROWNUM의 동작 원리에 대한 설명으로 가장 부적절한 것은?','SQL1) SELECT * FROM EMP WHERE ROWNUM <= 5;
SQL2) SELECT * FROM EMP WHERE ROWNUM = 1;
SQL3) SELECT * FROM EMP WHERE ROWNUM = 2;
SQL4) SELECT * FROM EMP WHERE ROWNUM > 3;','["ROWNUM은 테이블에서 조건을 만족하며 출력되는 행에 대해 1부터 순차적으로 부여되는 가상의 번호이다.", "SQL1과 SQL2는 첫 번째 행부터 ROWNUM=1이 할당되므로 정상적으로 결과를 반환한다.", "SQL3(ROWNUM = 2)과 SQL4(ROWNUM > 3)는 1번 행이 WHERE 조건에서 탈락하여 번호가 2 이상으로 증가하지 못하므로 항상 0건을 반환한다.", "EMP 테이블에서 ROWNUM >= 10 과 같이 10 이상 조건을 주면 10번째 행부터 끝까지 정상 출력된다."]',3,'④ EMP 테이블에서 ROWNUM >= 10 과 같이 10 이상 조건을 주면 10번째 행부터 끝까지 정상 출력된다.','','ROWNUM, 의사 컬럼, 0건 반환, 인라인뷰 페이징','ROWNUM은 행이 WHERE 절을 통과해 결과 집합에 포함될 때 비로소 1, 2, 3... 순으로 카운트됩니다. 따라서 `ROWNUM >= 10`이나 `ROWNUM = 2`는 첫 번째 후보 행(ROWNUM=1)이 조건에 불합격해 버려지므로 계속 ROWNUM=1만 반복 검사하다 결국 0건이 반환됩니다. 10번째 이후를 얻으려면 인라인 뷰에서 ROWNUM에 별칭(RN)을 붙여 바깥 쿼리에서 `WHERE RN >= 10`으로 걸러야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','ROWNUM은 `<`, `<=`, `= 1`만 직접 사용 가능! `>`, `>= 2`, `= 2`는 반드시 인라인뷰 별칭으로 감싸야 합니다.');
INSERT INTO "questions" VALUES(96,1,96,2,6,1,'급여 상위 5명 추출 Top-N 쿼리 오류 판별 (ROWNUM vs FETCH)','EMP 테이블에서 급여(SAL)가 높은 순서대로 상위 5명을 추출하는 SQL 문장으로 가장 **적절하지 않은** 것은?','EMP(EMPNO, ENAME, DEPTNO, SAL)','["SELECT * FROM EMP ORDER BY SAL DESC FETCH FIRST 5 ROWS ONLY;", "SELECT * FROM EMP ORDER BY SAL DESC FETCH NEXT 5 ROW ONLY;", "SELECT * FROM (SELECT EMPNO, ENAME, DEPTNO, SAL, RANK() OVER(ORDER BY SAL DESC) AS SAL_RANK FROM EMP) WHERE SAL_RANK <= 5;", "SELECT * FROM (SELECT E.*, ROWNUM AS SAL_RANK FROM EMP E ORDER BY SAL DESC) WHERE SAL_RANK <= 5;"]',3,'④ SELECT * FROM (SELECT E.*, ROWNUM AS SAL_RANK FROM EMP E ORDER BY SAL DESC) WHERE SAL_RANK <= 5;','','Top-N 쿼리, ROWNUM 정렬 순서, FETCH FIRST, 인라인뷰','④의 인라인 뷰 내부를 보면 `SELECT E.*, ROWNUM ... ORDER BY SAL DESC`이므로, SQL 실행 순서상 ORDER BY보다 SELECT 절이 먼저 실행되면서 정렬되기 전 임의 순서대로 ROWNUM이 먼저 부여되고 그 뒤에 급여 순으로 정렬됩니다. 따라서 바깥에서 `SAL_RANK <= 5`를 걸면 급여 상위 5명이 아니라 테이블에서 무작위 5명이 추출됩니다. 올바른 ROWNUM 방식은 먼저 인라인 뷰에서 `ORDER BY SAL DESC`만 수행하고 바깥 쿼리에서 `WHERE ROWNUM <= 5`를 걸어야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','2024 신유형 단골! `FETCH FIRST`와 `FETCH NEXT`, `ROW`와 `ROWS`는 SQL에서 동일하게 동작합니다.');
INSERT INTO "questions" VALUES(97,1,97,2,6,1,'급여 낮은 순 6~8번째 행 추출 SQL 비교 (OFFSET · FETCH · 윈도우함수)','EMP 테이블에서 급여(SAL)가 낮은 순서대로 6~8번째에 해당하는 사원을 추출하는 SQL 문장으로 가장 **부적절한** 것은? (단, 급여에 중복 값이 있다고 가정할 때 1~5위에 5명이 배치된 상황)','EMP(EMPNO, ENAME, DEPTNO, SAL)','["SELECT EMPNO, ENAME, DEPTNO, SAL FROM (SELECT E.*, RANK() OVER(ORDER BY SAL) AS SAL_RANK FROM EMP E) WHERE SAL_RANK BETWEEN 6 AND 8;", "SELECT EMPNO, ENAME, DEPTNO, SAL FROM (SELECT E.*, DENSE_RANK() OVER(ORDER BY SAL) AS SAL_RANK FROM EMP E) WHERE SAL_RANK BETWEEN 5 AND 7;", "SELECT EMPNO, ENAME, DEPTNO, SAL FROM (SELECT E.*, ROWNUM AS SAL_RANK FROM EMP E ORDER BY SAL) WHERE SAL_RANK BETWEEN 6 AND 8;", "SELECT EMPNO, ENAME, DEPTNO, SAL FROM EMP ORDER BY SAL OFFSET 5 ROWS FETCH NEXT 3 ROWS ONLY;"]',2,'③ SELECT EMPNO, ENAME, DEPTNO, SAL FROM (SELECT E.*, ROWNUM AS SAL_RANK FROM EMP E ORDER BY SAL) WHERE SAL_RANK BETWEEN 6 AND 8;','','OFFSET, FETCH NEXT, ROWNUM 페이징 오류, RANK','③은 인라인 뷰에서 ORDER BY 정렬 전에 ROWNUM이 먼저 할당되므로 SAL 순서대로의 6~8번째 행을 추출할 수 없습니다. ④의 `OFFSET 5 ROWS FETCH NEXT 3 ROWS ONLY`는 앞 5개 행(1~5번째)을 건너뛰고 그 다음 3개 행(6, 7, 8번째)을 정확히 추출합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','OFFSET M ROWS FETCH NEXT N ROWS ONLY = M개 건너뛰고 N개 추출!');
INSERT INTO "questions" VALUES(98,1,98,2,6,1,'Top-N 쿼리 (ROWNUM · FETCH · OFFSET) 문법 진위 판별','2024 개정 출제기준에 추가된 Top-N Query에 대한 설명으로 가장 **틀린** 것은?','SELECT * FROM EMP ORDER BY SAL DESC OFFSET 3 ROWS FETCH NEXT 5 ROWS ONLY;','["ROW_NUMBER(), RANK() 등 윈도우 함수를 사용하여 상위 N개 값을 추출할 때는 인라인 뷰로 감싸야 한다.", "ROWNUM을 사용할 때는 먼저 인라인 뷰에서 ORDER BY로 데이터를 정렬한 뒤 바깥 쿼리에서 ROWNUM을 부여해 추출해야 한다.", "FETCH 절을 사용하면 인라인 뷰 없이 단일 SELECT 문장만으로도 정렬 순서대로의 상위 N개 행을 추출할 수 있다.", "OFFSET 절을 사용한 경우에는 FETCH 절에서 반드시 NEXT 키워드만 사용해야 하며 FIRST 키워드를 쓰면 구문 오류가 발생한다."]',3,'④ OFFSET 절을 사용한 경우에는 FETCH 절에서 반드시 NEXT 키워드만 사용해야 하며 FIRST 키워드를 쓰면 구문 오류가 발생한다.','','FETCH FIRST, FETCH NEXT, OFFSET, Top-N','ANSI SQL 및 Oracle 12c+ / SQL Server의 FETCH 절에서는 `FIRST`와 `NEXT` (그리고 `ROW`와 `ROWS`)가 의미적·문법적으로 완전히 호환되므로 OFFSET 유무와 관계없이 어느 쪽을 써도 오류가 발생하지 않습니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','FETCH FIRST/NEXT 및 ROW/ROWS는 서로 호환 가능하며, 동점자 포함 옵션은 `WITH TIES`입니다(ONLY 대신 WITH TIES 사용).');
INSERT INTO "questions" VALUES(99,1,99,2,6,1,'TOP (N) WITH TIES 및 FETCH ... WITH TIES 동점자 처리','아래 SCORE 테이블(총 5행)에 대해 Oracle의 `FETCH FIRST 2 ROWS WITH TIES` 또는 SQL Server의 `SELECT TOP (2) WITH TIES` 쿼리를 실행했을 때 출력되는 총 행의 수는?','SCORE_TBL (NAME, SCORE)
A | 95
B | 90
C | 90
D | 90
E | 80

[SQL]
SELECT NAME, SCORE FROM SCORE_TBL
ORDER BY SCORE DESC
FETCH FIRST 2 ROWS WITH TIES;','["2행", "3행", "4행", "5행"]',2,'③ 4행','','WITH TIES, 동점자 포함, Top-N, FETCH','ORDER BY SCORE DESC 기준 1번째는 A(95), 2번째는 B(90)입니다. `WITH TIES` 옵션을 지정하면 마지막 N번째(2번째) 행과 ORDER BY 기준 값이 동일한 동점자 행들(C 90, D 90)을 모두 추가로 포함하므로 A, B, C, D 총 4행이 출력됩니다.','SQLD 2024 개정 출제기준 핵심문제','WITH TIES는 반드시 ORDER BY 절과 함께 사용해야 하며, 마지막 행과 같은 값의 동점자를 모두 출력합니다.');
INSERT INTO "questions" VALUES(100,1,100,2,6,1,'LONG DATA(Tidy) vs WIDE DATA(Cross Table) 구조 비교','PIVOT과 UNPIVOT의 배경이 되는 LONG DATA 구조와 WIDE DATA 구조에 대한 설명으로 가장 부적절한 것은?','-- LONG DATA: (JOB, DEPTNO, CNT)  → 3개 컬럼이 행으로 누적
-- WIDE DATA: (JOB, "10", "20", "30") → DEPTNO 값이 컬럼 헤더로 전개','["LONG DATA는 하나의 속성이 하나의 컬럼으로 정의되어 값들이 여러 행으로 쌓이는 RDBMS의 기본 설계 방식이다.", "WIDE DATA는 행과 열의 교차표(Cross Table) 형태로 주로 데이터를 요약 보고할 목적으로 사용된다.", "WIDE DATA 구조에서는 새로운 분류 값(예: 부서 40)이 생길 때마다 테이블의 컬럼을 추가해야 하므로 RDBMS 설계에 비효율적이다.", "WIDE DATA는 LONG DATA에 비해 다른 정규화 테이블과의 조인(JOIN) 연산이 훨씬 자유롭고 유연하다."]',3,'④ WIDE DATA는 LONG DATA에 비해 다른 정규화 테이블과의 조인(JOIN) 연산이 훨씬 자유롭고 유연하다.','','LONG DATA, WIDE DATA, 교차표, PIVOT, UNPIVOT','WIDE DATA는 하나의 속성값이 여러 컬럼으로 흩어져 있어 다른 테이블과 조인 키로 연결하기 어렵고(조인 불가), 신규 값 추가 시 스키마 변경이 필요합니다. 반면 LONG DATA(Tidy Data)는 다른 테이블과의 조인 연산이 자연스럽게 가능합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','PIVOT = LONG → WIDE (UNSTACK) | UNPIVOT = WIDE → LONG (STACK).');
INSERT INTO "questions" VALUES(101,1,101,2,6,1,'PIVOT 구문에서 FROM 절 인라인 뷰 컬럼 제한의 중요성','EMP(EMPNO, ENAME, JOB, MGR, SAL, DEPTNO) 테이블에서 아래와 같은 교차표(행: JOB, 열: 부서번호 10/20/30, 값: 사원 수)를 만들기 위한 PIVOT 구문 중 결과 구조가 **적절하지 않은** 것은?','[원하는 결과 교차표]
JOB       | 10 | 20 | 30
CLERK     |  1 |  2 |  1
MANAGER   |  1 |  1 |  1
SALESMAN  |  0 |  0 |  4','["SELECT * FROM (SELECT EMPNO, JOB, DEPTNO FROM EMP) PIVOT (COUNT(EMPNO) FOR DEPTNO IN (10, 20, 30));", "SELECT * FROM (SELECT EMPNO, JOB, DEPTNO FROM EMP) PIVOT (COUNT(JOB) FOR DEPTNO IN (10, 20, 30));", "SELECT * FROM (SELECT JOB, DEPTNO FROM EMP) PIVOT (COUNT(DEPTNO) FOR DEPTNO IN (10, 20, 30));", "SELECT * FROM (SELECT ENAME, JOB, DEPTNO FROM EMP) PIVOT (COUNT(ENAME) FOR DEPTNO IN (10, 20, 30));"]',1,'② SELECT * FROM (SELECT EMPNO, JOB, DEPTNO FROM EMP) PIVOT (COUNT(JOB) FOR DEPTNO IN (10, 20, 30));','','PIVOT, STACK 컬럼, UNSTACK 컬럼, 인라인 뷰 제한','PIVOT은 FROM 절에 정의된 컬럼들 중 `PIVOT(...)` 내부의 집계 함수(VALUE)와 `FOR` 뒤의 컬럼(UNSTACK)을 **제외한 나머지 모든 컬럼**을 자동으로 그룹핑 기준(STACK 컬럼)으로 삼습니다. ②에서는 `COUNT(JOB)`과 `FOR DEPTNO`를 썼으므로 남아있는 `EMPNO`가 행 기준(STACK)이 되어 JOB별 집계가 아니라 EMPNO별 행으로 출력되어 버립니다!','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','PIVOT 핵심 암기: FROM 절 인라인뷰에는 반드시 [행기준(STACK) + 열기준(UNSTACK) + 집계값(VALUE)] 3종만 남기세요!');
INSERT INTO "questions" VALUES(102,1,102,2,6,1,'PIVOT 실행 결과 및 매칭 데이터 없음(NULL) 처리','아래 EMP_MINI 테이블을 대상으로 PIVOT 쿼리를 실행했을 때 출력되는 결과 값으로 올바른 것은?','EMP_MINI (JOB, DEPTNO, SAL)
CLERK   | 10 | 1300
CLERK   | 20 | 800
MANAGER | 10 | 2450
MANAGER | 30 | 2850

[SQL]
SELECT *
FROM EMP_MINI
PIVOT (SUM(SAL) FOR DEPTNO IN (10, 20, 30))
ORDER BY JOB;','["CLERK: (10=1300, 20=800, 30=NULL) / MANAGER: (10=2450, 20=NULL, 30=2850)", "CLERK: (10=1300, 20=800, 30=0) / MANAGER: (10=2450, 20=0, 30=2850)", "CLERK: (10=1300, 20=800, 30=NULL) / MANAGER 행은 20번이 없으므로 제외됨", "SUM 집계 함수 사용 시 FOR 뒤에 숫자 10, 20, 30을 쓰면 문법 오류가 발생한다."]',0,'① CLERK: (10=1300, 20=800, 30=NULL) / MANAGER: (10=2450, 20=NULL, 30=2850)','','PIVOT SUM, NULL 출력, IN 절 컬럼 생성','PIVOT 절의 `FOR DEPTNO IN (10, 20, 30)`은 IN에 나열된 순서대로 컬럼을 생성합니다. `SUM(SAL)`처럼 일반적으로 집계할 대상 행이 없는 교차 셀은 0이 아니라 `NULL`로 반환됩니다(COUNT의 경우 0 반환).','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','PIVOT 집계 시 데이터 없는 셀: SUM/MAX/AVG → NULL | COUNT → 0.');
INSERT INTO "questions" VALUES(103,1,103,2,6,1,'UNPIVOT 숫자형 컬럼명 쌍따옴표(" ") 및 컬럼 순서 규칙','아래 WIDE 구조의 TEST1 테이블을 LONG 구조(JOB, DEPTNO, CNT)로 변환하고자 할 때 올바른 UNPIVOT SQL 구문은?','TEST1 (JOB, "10", "20", "30")
CLERK   | 1 | 2 | 1
MANAGER | 1 | 1 | 1

[원하는 출력]
JOB | DEPTNO | CNT','["SELECT * FROM TEST1 UNPIVOT (CNT FOR DEPTNO IN (\"10\", \"20\", \"30\"));", "SELECT * FROM TEST1 UNPIVOT (DEPTNO FOR CNT IN (\"10\", \"20\", \"30\"));", "SELECT * FROM TEST1 UNPIVOT (CNT FOR DEPTNO IN (10, 20, 30));", "SELECT * FROM TEST1 UNPIVOT (DEPTNO FOR CNT IN (10, 20, 30));"]',0,'① SELECT * FROM TEST1 UNPIVOT (CNT FOR DEPTNO IN ("10", "20", "30"));','','UNPIVOT, 숫자 컬럼명 쌍따옴표, VALUE FOR STACK','UNPIVOT 문법은 `UNPIVOT (VALUE컬럼명 FOR STACK컬럼명 IN (기존컬럼1, 기존컬럼2, ...))` 순서입니다. 따라서 값(CNT)이 FOR 앞에, 기존 컬럼 헤더들이 쌓일 새 컬럼(DEPTNO)이 FOR 뒤에 옵니다. 또한 `10`, `20`, `30`은 숫자가 아니라 테이블의 **컬럼 이름(식별자)**이므로 반드시 큰따옴표(`"10", "20", "30"`)로 감싸야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','UNPIVOT(새값컬럼 FOR 새구분컬럼 IN (원본컬럼명들)) — 숫자 이름 컬럼은 `"10"` 큰따옴표 필수!');
INSERT INTO "questions" VALUES(104,1,104,2,6,1,'UNPIVOT 문자형 컬럼명(따옴표 생략) 및 집계함수 금지 규칙','아래 TEST2 테이블을 대상으로 JOB별 급여 합계(SUM_SAL) 컬럼을 세로(LONG) 형태로 변환하는 올바른 UNPIVOT SQL 문장은?','TEST2 (DEPTNO, CLERK, SALESMAN, ANALYST, MANAGER, PRESIDENT)
10 | 1300 | NULL | NULL | 2450 | 5000
20 | 1900 | NULL | 6000 | 2975 | NULL','["SELECT * FROM TEST2 UNPIVOT (SUM(SAL) FOR JOB IN (''CLERK'',''SALESMAN'',''ANALYST'',''MANAGER'',''PRESIDENT''));", "SELECT * FROM TEST2 UNPIVOT (SUM_SAL FOR JOB IN (''CLERK'',''SALESMAN'',''ANALYST'',''MANAGER'',''PRESIDENT''));", "SELECT * FROM TEST2 UNPIVOT (SUM(SAL) FOR JOB IN (CLERK, SALESMAN, ANALYST, MANAGER, PRESIDENT));", "SELECT * FROM TEST2 UNPIVOT (SUM_SAL FOR JOB IN (CLERK, SALESMAN, ANALYST, MANAGER, PRESIDENT));"]',3,'④ SELECT * FROM TEST2 UNPIVOT (SUM_SAL FOR JOB IN (CLERK, SALESMAN, ANALYST, MANAGER, PRESIDENT));','','UNPIVOT, 홑따옴표 금지, SUM_SAL, INCLUDE NULLS','①, ②처럼 IN 절 안에 홑따옴표(''CLERK'')를 쓰면 문자열 상수로 인식되어 오류가 발생합니다(컬럼 식별자이므로 따옴표 없이 `CLERK` 또는 큰따옴표 `"CLERK"`). 또한 UNPIVOT은 이미 존재하는 셀 값을 세로로 내리는 기능이지 집계하는 기능이 아니므로 FOR 앞에 `SUM(SAL)` 같은 집계 함수를 쓸 수 없고 새 컬럼명(`SUM_SAL`)을 지정해야 합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','참고: UNPIVOT은 기본적으로 NULL 셀을 결과에서 제외하며, NULL 행도 포함하려면 `UNPIVOT INCLUDE NULLS (...)` 옵션을 사용합니다.');
INSERT INTO "questions" VALUES(105,1,105,2,6,1,'REGEXP_SUBSTR 인수 6개 및 REGEXP_REPLACE 활용 비교','EMPLOYEES 테이블의 JOB_ID 컬럼 값이 `''IT_PROG''`, `''AD_PRES''`, `''SA_MAN''` 형태일 때, 언더바(`_`) 앞부분(`''IT''`, `''AD''`, `''SA''`)만 추출하기 위한 함수식으로 **적절하지 않은** 것은?','-- JOB_ID 예시: ''IT_PROG'', ''AD_VP'', ''SA_REP''
-- 목표 출력: ''IT'', ''AD'', ''SA''
-- 참고: REGEXP_SUBSTR(대상, 패턴, [검색위치], [발견횟수], [옵션], [추출그룹])','["REGEXP_SUBSTR(JOB_ID, ''[^_]+'', 1, 1)", "REGEXP_SUBSTR(JOB_ID, ''(\\D+)_(\\D+)'', 1, 1, NULL, 1)", "REGEXP_REPLACE(JOB_ID, ''_.+$'', '''')", "REGEXP_SUBSTR(JOB_ID, ''\\D+'', 4)"]',3,'④ REGEXP_SUBSTR(JOB_ID, ''\D+'', 4)','','REGEXP_SUBSTR, 추출그룹, 정규표현식, \D+','④의 `REGEXP_SUBSTR(JOB_ID, ''\D+'', 4)`는 4번째 글자부터 시작해 숫자가 아닌 연속 문자를 추출하므로 `''IT_PROG''`에서 `''PROG''`를 추출하게 되어 앞부분(`''IT''`)을 얻을 수 없습니다. ②는 `(\D+)_(\D+)` 패턴에서 6번째 인수 추출그룹 `1`을 지정해 첫 번째 괄호 그룹(`''IT''`)을 정확히 추출합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','REGEXP_SUBSTR 6번째 인수(subexpr) = 괄호`(...)`로 묶은 서브패턴 중 추출할 그룹 번호!');
INSERT INTO "questions" VALUES(106,1,106,2,6,1,'REGEXP_REPLACE(대상, 패턴, 치환값, 시작위치, 발견횟수) 결과 추론','아래 PHONE_NUMBER 문자열에 대하여 `REGEXP_REPLACE` 함수를 실행했을 때 출력되는 결과로 올바른 것은?','SELECT REGEXP_REPLACE(''515.123.4567'', ''\d+'', ''XXX'', 1, 2) AS MASKED
FROM DUAL;','["XXX.123.4567", "515.XXX.4567", "XXX.XXX.XXX", "515.123.XXX"]',1,'② 515.XXX.4567','','REGEXP_REPLACE, 발견횟수, \d+, 마스킹','`REGEXP_REPLACE(원본, ''\d+'', ''XXX'', 1, 2)`는 원본 문자열의 1번째 위치부터 연속된 숫자(`\d+`) 패턴을 찾아 **2번째로 발견되는 부분만** ''XXX''로 치환하라는 의미입니다. 1번째 숫자 그룹은 `515`, 2번째 숫자 그룹은 `123`이므로 결과는 `515.XXX.4567`이 됩니다(발견횟수를 0 또는 생략하면 모두 치환).','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','발견횟수 N: 0이면 전체 치환, 2면 2번째 일치 항목만 치환!');
INSERT INTO "questions" VALUES(107,1,107,2,6,1,'REGEXP_COUNT 대소문자 무시 옵션(''i'') 및 문자 클래스([ko])','아래 4개의 문자열에 대하여 `REGEXP_COUNT(TEXT, ''[ko]'', 1, ''i'')`를 각각 실행했을 때 출력되는 결과 값을 순서대로 바르게 나열한 것은?','1) ''Korea''   2) ''Oracle''   3) ''SQL''   4) ''Book''

SELECT REGEXP_COUNT(TEXT, ''[ko]'', 1, ''i'') FROM T_TEXT;','["2, 1, 0, 3", "1, 1, 0, 2", "2, 1, 1, 3", "0, 1, 0, 3"]',0,'① 2, 1, 0, 3','','REGEXP_COUNT, 대소문자 무시, i 옵션, 문자 클래스','`[ko]`는 문자 `''k''` 또는 `''o''` 중 한 글자를 의미하며, 4번째 인수 `''i''` 옵션은 대소문자를 구분하지 않습니다.
1) `''Korea''`: K, o → 2개
2) `''Oracle''`: O → 1개
3) `''SQL''`: 없음 → 0개
4) `''Book''`: o, o, k → 3개.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','정규표현식 옵션: `i` (대소문자 무시), `c` (대소문자 구분, 기본값), `m` (멀티라인 ^/$).');
INSERT INTO "questions" VALUES(108,1,108,2,6,1,'REGEXP_INSTR 시작 위치 및 부정 문자 클래스([^ ]+) 위치 계산','아래 SQL 문장을 실행했을 때 반환되는 위치 값으로 올바른 것은?','-- 위치: 123456789012345678
-- 문자: ''HELLO SQL EMP DEPT''
SELECT REGEXP_INSTR(''HELLO SQL EMP DEPT'', ''[^ ]+'', 7, 3) AS POS
FROM DUAL;','["0", "10", "15", "11"]',2,'③ 15','','REGEXP_INSTR, 부정 문자 클래스, [^ ], 시작 위치','`[^ ]+`는 공백이 아닌 문자가 1개 이상 연속되는 패턴(즉, 공백으로 구분된 한 단어)을 의미합니다. 시작 위치가 `7`이므로 7번째 글자(`S` in `SQL`)부터 스캔을 시작하여 1번째 단어 `SQL`(7), 2번째 단어 `EMP`(11), **3번째 단어 `DEPT`의 시작 위치인 `15`**를 반환합니다.','tpdlshdmlrkfmcla/SQLD_SQLP 공개 자료 기반','문자열 인덱스는 1부터 시작! `[^ ]+` = 공백 제외 연속 문자열(단어).');
INSERT INTO "questions" VALUES(109,5,109,2,6,2,'WHERE 절 전용 정규표현식 필터 함수명 작성 (단답)','주어진 문자열이 정규표현식 패턴과 일치하는지 여부를 판단하여 참인 행만 필터링할 목적으로 주로 `WHERE` 절에서 사용하는 Oracle 정규표현식 함수명을 대문자로 쓰시오.','-- ID가 영문자로 시작하고 숫자로 끝나는 사원만 조회
SELECT * FROM PROFESSOR
WHERE (             )(ID, ''^[A-Za-z].*[0-9]$'');','[]',-1,'REGEXP_LIKE','REGEXP_LIKE|regexp_like','REGEXP_LIKE, 정규표현식, WHERE 절, ^, $','Oracle의 `REGEXP_LIKE(원본, 패턴, [옵션])`은 LIKE 연산자처럼 조건식(주로 WHERE 절)에서 사용되며 시작 위치나 발견 횟수 인수를 받지 않습니다. `^`는 문자열 시작, `$`는 문자열 끝을 의미합니다.','SQLD 2024 개정 출제기준 핵심문제','정규식 5대 함수: REGEXP_LIKE(조건판별), REGEXP_REPLACE(치환), REGEXP_SUBSTR(추출), REGEXP_INSTR(위치), REGEXP_COUNT(횟수).');
INSERT INTO "questions" VALUES(110,5,110,2,6,2,'교차표(WIDE)를 세로(LONG) 데이터로 변환하는 연산 키워드 (단답)','열 방향으로 펼쳐져 있는 교차표(Wide Data) 형태의 여러 컬럼들을 세로 방향의 행(Long/Tidy Data)으로 스택(Stack) 처리하여 변환할 때 사용하는 SQL 연산 키워드를 대문자로 쓰시오.','SELECT *
FROM SALES_WIDE
(        ) (AMT FOR MONTH IN ("01", "02", "03"));','[]',-1,'UNPIVOT','UNPIVOT|unpivot','UNPIVOT, WIDE to LONG, STACK','LONG → WIDE(행 데이터를 열 헤더로 펼침)는 `PIVOT`, WIDE → LONG(열 헤더를 행 데이터로 쌓음)은 `UNPIVOT`을 사용합니다.','SQLD 2024 개정 출제기준 핵심문제','2024 신유형 3대장: Top-N(FETCH/OFFSET), PIVOT/UNPIVOT, REGEXP_* 함수!');
INSERT INTO "questions" VALUES(111,6,111,1,1,1,'식별자 구분: 주식별자 4대 특징(유·최·불·존)과 인조식별자','데이터 모델링의 주식별자 특징 중 ''주식별자의 속성 값은 한 번 지정되면 변하지 않아야 한다''는 특징과, 순수 업무 의미는 없으나 조인 성능·단순화를 위해 일련번호(SEQ) 등으로 부여하는 식별자 명칭으로 옳은 것은?','','["유일성 — 대체식별자", "불변성 — 인조식별자(Artificial Identifier)", "최소성 — 본질식별자", "존재성 — 외부식별자"]',1,'② 불변성 — 인조식별자(Artificial Identifier)','','주식별자 특징, 불변성, 인조식별자','주식별자 4특징은 유일성·최소성·불변성·존재성이며, 관리 편의를 위해 새로 부여하는 일련번호는 인조식별자입니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','1과목 10문항 과락(4개 미만) 방지!');
INSERT INTO "questions" VALUES(112,6,112,1,1,1,'식별 관계 vs 비식별 관계 SQL 조인 영향','부모 엔터티의 주식별자를 자식 엔터티의 일반 속성(FK)으로만 상속받는 비식별 관계(Non-Identifying Relationship)의 장점으로 가장 적절한 것은?','','["자식 테이블 PK 길이가 계속 비대해지는 것을 막고 결합도를 낮춰 유지보수가 유연함", "항상 부모 없이 자식 데이터를 INSERT 가능(NOT NULL인 경우 제외)", "SQL 조인 조건의 개수가 기하급수적으로 늘어남", "제1정규형을 위반하게 됨"]',0,'① 자식 테이블 PK 길이가 계속 비대해지는 것을 막고 결합도를 낮춰 유지보수가 유연함','','비식별 관계, 식별 관계, FK, PK 비대화','식별 관계가 중첩되면 PK 컬럼 수가 계속 증가하므로, 약한 종속이나 계층 깊이가 깊은 경우 비식별 관계로 설계해 결합도를 낮춥니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','식별(실선)=자식PK포함 vs 비식별(점선)=자식일반속성');
INSERT INTO "questions" VALUES(113,6,113,1,2,1,'BCNF와 제3정규형(3NF) 구분 사례','어느 릴레이션에서 기본키가 복합키 `(학번, 과목)`이고 `(학번, 과목) → 교수`가 성립하며 동시에 기본키가 아닌 `교수` 속성이 복합키의 일부인 `과목`을 함수적으로 결정(`교수 → 과목`)할 때 위반한 정규형과 해결책은?','','["제1정규형 위반 — 원자값 분리", "BCNF(보이스-코드 정규형) 위반 — 결정자(`교수`)가 후보키가 되도록 `(교수, 과목)`과 `(학번, 교수)`로 분해", "제2정규형 위반 — 완전함수종속화", "제5정규형 위반 — 조인종속 제거"]',1,'② BCNF(보이스-코드 정규형) 위반 — 결정자(`교수`)가 후보키가 되도록 `(교수, 과목)`과 `(학번, 교수)`로 분해','','BCNF, 결정자 후보키, 3NF 비교','3NF까지는 만족하지만 결정자(`교수`)가 후보키가 아닌 경우 BCNF를 위반하므로 결정자를 후보키로 분리해야 합니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','정규화 두문자: 도(1)-부(2)-이(3)-결(BCNF)-다(4)-조(5)');
INSERT INTO "questions" VALUES(114,6,114,1,2,1,'슈퍼/서브타입 데이터 모델 변환(All-in-One vs One-to-One vs Plus Type)','공통 속성과 개별 속성 간 데이터량 차이가 크고, 전체 통합 조회가 빈번할 때 슈퍼타입과 서브타입을 하나의 테이블로 합치는 변환 방식(A)과 이에 따른 주의점은?','','["Single Type(All-in-One) — 조인은 감소하나 개별 속성 NULL 발생 증가 및 테이블 블록 I/O 증가 가능", "Plus Type — 슈퍼+서브 각각 조인", "One-to-One Type — 개별 테이블 분리로 조인 0회", "Horizontal Partitioning — 행 분할"]',0,'① Single Type(All-in-One) — 조인은 감소하나 개별 속성 NULL 발생 증가 및 테이블 블록 I/O 증가 가능','','슈퍼타입 서브타입, All-in-One, 반정규화','All-in-One(Single Type)은 조인 제거에 유리하지만 해당 유형에 속하지 않는 컬럼이 NULL로 남아 공간/I/O 효율이 떨어질 수 있습니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','트랜잭션 유형(통합 vs 개별조회)이 변환 기준!');
INSERT INTO "questions" VALUES(115,6,115,2,3,1,'COUNT(*) vs COUNT(컬럼) vs NULL 산술·집계 연산','다음 SQL 실행 결과로 올바른 값은? (단, `TAB`에 행 4개 `[NULL, 10, NULL, 20]`이 존재)','SELECT COUNT(*), COUNT(VAL), AVG(VAL) FROM TAB;','["`3`, `2`, `15`", "`4`, `2`, `15`", "`4`, `4`, `7.5`", "`2`, `2`, `NULL`"]',1,'② `4`, `2`, `15`','','COUNT(*), COUNT(col), AVG NULL 제외','COUNT(*)는 NULL 포함 전체 행 4를 반환, COUNT(VAL)은 NULL 제외한 2를 반환, AVG(VAL)은 `(10+20)/2 = 15`를 반환합니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','다중행 집계 함수는 COUNT(*) 빼고 전부 NULL을 무시하고 계산합니다.');
INSERT INTO "questions" VALUES(116,6,116,2,3,1,'NVL2 · COALESCE · NULLIF 함수 실행 결과','아래 SQL의 출력 결과는?','SELECT COALESCE(NULL, 100, 200) AS R1,
       NULLIF(''A'', ''B'') AS R2
FROM DUAL;','["`0`, `B`", "`100`, `A`", "`NULL`, `B`", "`100`, `C`"]',1,'② `100`, `A`','','COALESCE, NULLIF, NVL2','`NULLIF(''A'',''A'')`는 두 인자가 같으므로 `NULL`을 반환하고, `COALESCE(NULL, ''B'', ''C'')`는 첫 NULL이 아닌 `''B''`를 반환합니다. 반면 `COALESCE(NULL, 100, 200)`은 `100`, `NULLIF(''A'',''B'')`는 첫 인자 `''A''`를 반환합니다!','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','COALESCE: 첫 Non-NULL / NULLIF(a,b): a==b면 NULL, 다르면 a!');
INSERT INTO "questions" VALUES(117,6,117,2,3,1,'TCL: SAVEPOINT와 DDL 자동 커밋(Auto-Commit) 주의','Oracle 기준 아래 트랜잭션 순서에서 최종 `ROLLBACK;` 실행 후 `T1` 테이블에 남아 있는 행 수는?','INSERT INTO T1 VALUES (10);
CREATE TABLE T2 (ID INT);
INSERT INTO T1 VALUES (20);
ROLLBACK;','["0행", "1행", "2행", "오류 발생 후 테이블 삭제"]',1,'② 1행','','TCL, Auto Commit, DDL, CREATE TABLE, ROLLBACK','`INSERT 10` 직후 `CREATE TABLE T2` 같은 **DDL 문장이 실행되면 그 즉시 묵시적 COMMIT**이 발생하므로 `10`은 영구 확정됩니다. 이후 `INSERT 20`만 `ROLLBACK`으로 취소되어 최종 1행이 남습니다!','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','DDL(CREATE/ALTER/DROP/TRUNCATE) 실행 = 즉시 COMMIT!');
INSERT INTO "questions" VALUES(118,6,118,2,4,1,'NOT IN vs NOT EXISTS 서브쿼리 내 NULL 함정','서브쿼리 `(SELECT MGR_ID FROM EMP)` 결과 집합에 `NULL`이 1개라도 포함되어 있을 때 아래 두 쿼리의 결과 차이는?','','["(1)은 0건 반환, (2)는 NULL이 아닌 매칭 행 정상 반환", "두 쿼리 모두 동일한 행 수를 반환", "(1)이 (2)보다 항상 더 많은 행을 반환", "두 쿼리 모두 구문 오류 발생"]',0,'① (1)은 0건 반환, (2)는 NULL이 아닌 매칭 행 정상 반환','','NOT IN, NOT EXISTS, NULL 함정, Unknown','`NOT IN`은 내부적으로 `!= val1 AND != val2 AND != NULL`을 평가하므로 `NULL` 비교 결과가 UNKNOWN이 되어 단 한 건도 참이 되지 못해 **0건**이 반환됩니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','실전 단골 1순위: NOT IN + NULL = 0 rows!');
INSERT INTO "questions" VALUES(119,6,119,2,4,1,'NATURAL JOIN · USING 조인 문법 오류 포인트','ANSI 표준 `NATURAL JOIN` 또는 `JOIN ... USING(DEPTNO)` 사용 시 SELECT 절이나 ON 절에서 자주 발생하는 SQL 오류 원인은?','','["조인 기준 컬럼(`DEPTNO`)에 테이블 별칭(`E.DEPTNO`)을 붙이면 식별자 오류 발생", "조인 기준 컬럼이 반드시 2개 이상이어야 함", "항상 RIGHT OUTER JOIN으로만 동작함", "집계 함수와 함께 쓸 수 없음"]',0,'① 조인 기준 컬럼(`DEPTNO`)에 테이블 별칭(`E.DEPTNO`)을 붙이면 식별자 오류 발생','','NATURAL JOIN, USING, 테이블 별칭 금지','`NATURAL JOIN`과 `USING` 절에서 공통 조인 컬럼은 하나의 공유 컬럼으로 취급되므로 `E.DEPTNO`처럼 테이블 접두사/별칭을 붙일 수 없습니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','NATURAL/USING 조인 컬럼에는 별칭 절대 금지!');
INSERT INTO "questions" VALUES(120,6,120,2,4,1,'집합연산자(UNION / INTERSECT / MINUS)와 ORDER BY 규칙','다음 집합 연산 SQL 중 문법적으로 올바르게 작성된 것은?','','["첫 번째 SELECT 절에 `ORDER BY`를 적고 UNION 뒤 두 번째 SELECT에는 생략한 경우", "전체 `UNION ALL`의 맨 마지막 줄에만 `ORDER BY 1`을 지정하고 첫 SELECT 별칭으로 정렬한 경우", "첫 SELECT(컬럼 3개)와 두 번째 SELECT(컬럼 2개)를 UNION한 경우", "두 번째 SELECT의 별칭만을 사용해 맨 마지막에 ORDER BY한 경우"]',1,'② 전체 `UNION ALL`의 맨 마지막 줄에만 `ORDER BY 1`을 지정하고 첫 SELECT 별칭으로 정렬한 경우','','UNION, UNION ALL, ORDER BY 위치, 컬럼 개수 일치','집합 연산 시 SELECT 컬럼 수와 대응 데이터 타입이 같아야 하며, `ORDER BY`는 전체 쿼리의 맨 마지막에 1회만(첫 번째 SELECT의 컬럼명/별칭 또는 순번 기준) 기술합니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','집합연산 ORDER BY는 맨 끝 + 첫 번째 SELECT 기준!');
INSERT INTO "questions" VALUES(121,6,121,2,5,1,'GROUPING(col) 함수와 ROLLUP 소계·총계 판별','`GROUP BY ROLLUP(DEPTNO, JOB)` 쿼리에서 `GROUPING(DEPTNO)=0`이고 `GROUPING(JOB)=1`인 행이 의미하는 것은?','','["부서와 직무별 세부 행", "특정 부서(`DEPTNO`)별 소계(Subtotal) 행", "전체 총계(Grand Total) 행", "모든 값이 NULL인 오류 행"]',1,'② 특정 부서(`DEPTNO`)별 소계(Subtotal) 행','','ROLLUP, GROUPING 함수, 소계 판별','`GROUPING(col)`은 해당 컬럼이 소계/총계 집계를 위해 NULL로 생성된 경우 `1`, 실제 데이터 그룹이면 `0`을 반환합니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','GROUPING=1이면 집계 행(소계/총계)!');
INSERT INTO "questions" VALUES(122,6,122,2,5,1,'윈도우 함수 RANK vs DENSE_RANK vs ROW_NUMBER 및 ROWS vs RANGE','동일 값 `[100, 100, 90]`이 내림차순 정렬될 때 `RANK / DENSE_RANK / ROW_NUMBER` 결과와, 윈도우 프레임 기본값(ORDER BY 명시 시)의 차이로 옳은 것은?','','["RANK `(1,1,3)` · DENSE_RANK `(1,1,2)` · ROW_NUMBER `(1,2,3)` / ORDER BY만 쓸 때 기본 프레임은 `RANGE UNBOUNDED PRECEDING AND CURRENT ROW`", "RANK `(1,2,3)` · DENSE_RANK `(1,1,3)` / 기본 프레임 `ROWS`", "세 함수 모두 `(1,1,2)` 반환", "기본 프레임은 항상 전체 테이블 마지막 행까지"]',0,'① RANK `(1,1,3)` · DENSE_RANK `(1,1,2)` · ROW_NUMBER `(1,2,3)` / ORDER BY만 쓸 때 기본 프레임은 `RANGE UNBOUNDED PRECEDING AND CURRENT ROW`','','RANK, DENSE_RANK, ROW_NUMBER, RANGE vs ROWS','`ORDER BY`가 들어간 윈도우 함수는 프레임을 생략하면 `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`가 기본 적용되어 동점 행(peer)을 한꺼번에 누적 합산합니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','동점 누적합 차이(ROWS vs RANGE) 매년 출제!');
INSERT INTO "questions" VALUES(123,6,123,2,5,1,'계층형 질의(CONNECT BY · PRIOR 위치 · ORDER SIBLINGS BY)','Oracle 계층형 질의에서 `START WITH MGR IS NULL CONNECT BY PRIOR EMPNO = MGR`일 때 전개 방향과 동일 부모 아래 형제 노드끼리만 급여 내림차순 정렬하는 절은?','','["순방향 전개(Top-Down) · `ORDER SIBLINGS BY SAL DESC`", "역방향 전개(Bottom-Up) · `ORDER BY SAL DESC`", "순방향 전개 · `GROUP BY SAL DESC`", "레벨 무작위 전개 · `HAVING SAL DESC`"]',0,'① 순방향 전개(Top-Down) · `ORDER SIBLINGS BY SAL DESC`','','CONNECT BY PRIOR, 계층형 질의, ORDER SIBLINGS BY','`PRIOR 자식참조부모키(EMPNO) = 부모컬럼`? 주의! `PRIOR EMPNO = MGR`은 직전 행의 `EMPNO`가 다음 행의 `MGR`인 부하를 찾는 **순방향(Top-Down)**입니다. 계층 트리를 유지하며 정렬하려면 `ORDER SIBLINGS BY`를 사용합니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','PRIOR 내 키 = 다음 MGR → 위에서 아래(순방향)!');
INSERT INTO "questions" VALUES(124,6,124,2,6,1,'2024~2026 신유형: OFFSET / FETCH NEXT WITH TIES Top-N 페이징','2024년 이후 SQLD 2과목에 추가된 ANSI Top-N 구문 `SELECT ENAME, SAL FROM EMP ORDER BY SAL DESC OFFSET 2 ROWS FETCH NEXT 3 ROWS WITH TIES;` 실행 결과 설명으로 옳은 것은?','','["상위 2행을 건너뛴 뒤 3번째 행부터 3개 행을 가져오며, 마지막 5번째 행과 SAL이 같은 동점자가 있으면 함께 포함해 반환한다", "무조건 처음 3행만 반환하고 OFFSET은 무시한다", "SAL 오름차순으로 마지막 2행만 삭제한다", "Oracle에서만 지원되고 ANSI SQL 표준이 아니다"]',0,'① 상위 2행을 건너뛴 뒤 3번째 행부터 3개 행을 가져오며, 마지막 5번째 행과 SAL이 같은 동점자가 있으면 함께 포함해 반환한다','','OFFSET, FETCH NEXT, WITH TIES, Top-N','`OFFSET n ROWS`는 n행 건너뛰기, `FETCH NEXT m ROWS WITH TIES`는 m번째 행과 ORDER BY 기준 값이 같은 동점 행까지 모두 포함해 반환하는 ANSI 표준입니다.','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','WITH TIES는 ORDER BY 필수!');
INSERT INTO "questions" VALUES(125,6,125,2,6,1,'2024~2026 신유형: REGEXP_SUBSTR / REGEXP_COUNT 정규표현식 결과','`SELECT REGEXP_SUBSTR(''A12-B345-C6'', ''[0-9]+'', 1, 2), REGEXP_COUNT(''SQLD_2026_52'', ''[0-9]'') FROM DUAL;` 실행 결과로 옳은 것은?','','["`''12''`, `4`", "`''345''`, `6`", "`''345''`, `2`", "`''6''`, `8`"]',1,'② `''345''`, `6`','','REGEXP_SUBSTR, REGEXP_COUNT, 정규표현식','`REGEXP_SUBSTR(..., ''[0-9]+'', 1, 2)`는 1번째 문자부터 탐색해 **2번째** 숫자 덩어리 `''345''`를 추출하며, `REGEXP_COUNT(..., ''[0-9]'')`는 개별 숫자 문자(`2,0,2,6,5,2`) 개수 **6**을 반환합니다!','SQLD 최신 50문항 객관식 출제기준 (2025~2026)','`+`(덩어리) 유무와 occurrence(몇 번째 매치) 인자 정확히 읽기!');
INSERT INTO "questions" VALUES(126,7,1,1,1,1,'데이터 모델링의 유의점 중 비유연성(Inflexibility)에 해당하는 설명은?','데이터 모델링의 유의점 중 비유연성(Inflexibility)에 해당하는 설명은?','','["수정된 값과 안 된 값이 서로 어긋난다", "복잡한 현실을 핵심 위주로 단순화한다", "작은 업무 변화에도 모델을 크게 고친다", "같은 정보를 여러 엔터티에 반복 저장한다"]',2,'③ 작은 업무 변화에도 모델을 크게 고친다','','Inflexibility','비유연성은 데이터 정의를 프로세스와 분리하지 못해 작은 업무 변화에도 모델을 크게 고쳐야 하는 상태를 말한다.
모델링 유의점은 중복(Duplication)·비유연성·비일관성(Inconsistency) 세 가지이며, 단순화·추상화·명확화는 모델링의 특징에 해당한다.
• 같은 정보를 여러 곳에 반복 저장하는 것은 중복이다.
• 수정된 값과 그렇지 않은 값이 어긋나는 것은 비일관성이다.
• 현실을 핵심 위주로 단순화하는 것은 유의점이 아니라 모델링의 특징이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(127,7,3,1,1,1,'[주문] 엔터티의 속성을 분류한 것으로 적절하지 않은 것은?','[주문] 엔터티의 속성을 분류한 것으로 적절하지 않은 것은?','','["배송주소 - 더 나눌 수 없는 단일 속성", "주문번호 - 식별용으로 만든 설계 속성", "주문일자 - 업무에서 나온 기본 속성", "총주문금액 - 계산으로 얻는 파생 속성"]',0,'① 배송주소 - 더 나눌 수 없는 단일 속성','','SQLD','시·구·동·상세주소로 나눌 수 있는 배송주소는 복합 속성(Composite Attribute)이므로 단일 속성으로 본 분류가 잘못되었다.
속성은 특성에 따라 기본·설계·파생 속성으로, 분해 여부에 따라 단일·복합 속성으로, 값의 개수에 따라 단일값·다중값 속성으로 나뉜다.
• 주문일자는 업무에서 바로 도출되는 기본 속성이다.
• 일련번호인 주문번호는 식별을 위해 새로 만든 설계 속성이다.
• 상세 금액을 합산해 얻는 총주문금액은 파생 속성이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(128,7,4,1,1,1,'관계를 ''각각의 고객은 때때로 여러 건의 주문을 한다''처럼 읽을 때, ''때때로''를 결정하는 관계 표기 요소는?','관계를 ''각각의 고객은 때때로 여러 건의 주문을 한다''처럼 읽을 때, ''때때로''를 결정하는 관계 표기 요소는?','','["관계차수", "관계선택사양", "관계명", "식별/비식별 구분"]',1,'② 관계선택사양','','SQLD','''반드시/때때로''는 관계에 참여하는 쪽이 필수인지 선택인지를 나타내는 관계선택사양(Optionality)이 결정한다.
관계는 관계명(Membership)·관계차수(Cardinality)·관계선택사양으로 표기하며, ''하나 또는 여러''는 차수에, ''반드시·때때로''는 필수(|)·선택(○) 표기에 대응한다.
• 관계명은 ''주문한다''처럼 관계의 이름을 나타낸다.
• 관계차수는 1:1·1:M처럼 참여하는 건수를 나타낸다.
• 식별/비식별 구분은 부모 식별자를 상속하는 방식이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(129,7,6,1,2,1,'제1정규형을 만족하는 엔터티를 제2정규형(2NF)으로 정규화할 때 제거하는 종속은?','제1정규형을 만족하는 엔터티를 제2정규형(2NF)으로 정규화할 때 제거하는 종속은?','','["이행 함수 종속", "조인 종속", "다치 종속", "부분 함수 종속"]',3,'④ 부분 함수 종속','','SQLD','주식별자 일부에만 종속되는 부분 함수 종속을 제거하는 단계는 제2정규형(2NF)이다.
예를 들어 (주문번호, 상품코드)가 주식별자인데 상품명이 상품코드에만 종속되면, 상품명을 상품 엔터티로 분리해야 한다.
• 일반 속성 사이의 이행 함수 종속은 제3정규형에서 제거한다.
• 다치 종속은 제4정규형에서 제거한다.
• 조인 종속은 제5정규형에서 제거한다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(130,7,8,1,1,1,'주문 1건을 등록할 때 주문과 주문상세가 반드시 함께 생성되어야 한다. 이를 데이터 모델에 표현하는 방법으로 가장 적절한 …','주문 1건을 등록할 때 주문과 주문상세가 반드시 함께 생성되어야 한다. 이를 데이터 모델에 표현하는 방법으로 가장 적절한 것은?','','["상세를 주문의 다중값 속성으로 둔다", "두 엔터티를 별도 트랜잭션으로 나눈다", "주문상세 참여를 선택(○)으로 표기한다", "두 엔터티 관계를 양쪽 필수로 표기한다"]',3,'④ 두 엔터티 관계를 양쪽 필수로 표기한다','','SQLD','주문과 주문상세가 한 단위로 함께 생성되어야 한다면 두 엔터티의 관계를 양쪽 필수로 표기해 하나의 트랜잭션으로 처리됨을 드러낸다.
이 표기는 주문 없는 상세나 상세 없는 주문이 생기지 않도록 두 INSERT를 한 트랜잭션으로 묶어야 한다는 것을 알려 준다.
• 주문상세 참여를 선택으로 두면 상세 없는 주문을 허용하는 모델이 된다.
• 별도 트랜잭션으로 나누면 한쪽만 저장되는 불일치가 생길 수 있다.
• 상세를 다중값 속성으로 두면 제1정규형을 위반한다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(131,7,9,1,1,1,'다음 [직원] 테이블에 SQL을 실행했을 때 A, B, C, D 값을 순서대로 나열한 것은?','다음 [직원] 테이블에 SQL을 실행했을 때 A, B, C, D 값을 순서대로 나열한 것은?
[직원]
사번이름급여수당
1윤서30060
2도윤250(null)
3하준4000
4시우350(null)
5지호20030
SELECT COUNT(*) AS A, COUNT(수당) AS B, AVG(수당) AS C,
SUM(급여 + 수당) AS D
FROM 직원;','','["5, 3, 18, 1590", "5, 5, 18, 990", "3, 3, 30, 990", "5, 3, 30, 990"]',3,'④ 5, 3, 30, 990','','COUNT, AVG, SUM','COUNT(수당)·AVG(수당)는 NULL을 제외하고 계산하고, 급여+수당처럼 NULL이 섞인 산술 연산은 결과가 NULL이 되어 SUM에서 빠진다.
A는 전체 5행, B는 0을 포함해 수당이 있는 3행, C는 (60+0+30)/3=30, D는 360+400+230=990이다.
• 평균 18은 NULL을 0으로 보고 5행으로 나눈 값이다.
• 1590은 NULL을 0으로 본 SUM(급여)+SUM(수당)의 값이다.
• COUNT(*)는 NULL 여부와 관계없이 모든 행을 세므로 3이 아니다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(132,7,10,1,1,1,'본질식별자 대신 인조식별자(일련번호)를 주식별자로 쓸 때의 단점으로 옳은 것은?','본질식별자 대신 인조식별자(일련번호)를 주식별자로 쓸 때의 단점으로 옳은 것은?','','["자식으로 갈수록 PK 속성 수가 늘어난다", "조인 조건이 여러 속성으로 복잡해진다", "업무 규칙이 바뀌면 PK 값을 고쳐야 한다", "같은 업무 데이터의 중복 입력을 막기 어렵다"]',3,'④ 같은 업무 데이터의 중복 입력을 막기 어렵다','','SQLD','인조식별자는 업무와 무관한 일련번호라서 본질 속성에 유니크 제약이 없으면 같은 데이터가 중복 입력될 수 있고, 이를 막으려면 추가 인덱스가 필요하다.
반대로 본질식별자는 업무 의미를 그대로 담아 정합성 확인에 유리하지만 PK가 길고 복잡해지기 쉽다.
• 자식으로 내려갈수록 PK 속성이 늘어나는 것은 본질식별자의 단점이다.
• 복합 PK로 조인 조건이 복잡해지는 것도 본질식별자 쪽 문제이다.
• 업무 의미가 담긴 PK 값이 바뀌는 위험은 본질식별자에 해당한다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(133,7,11,2,3,1,'SQL 명령어를 종류별로 묶었을 때 DCL(Data Control Language)에 해당하는 것은?','SQL 명령어를 종류별로 묶었을 때 DCL(Data Control Language)에 해당하는 것은?','','["COMMIT, ROLLBACK", "INSERT, MERGE", "GRANT, REVOKE", "CREATE, ALTER"]',2,'③ GRANT, REVOKE','','SQL, DCL, Data, Control, Language','DCL은 사용자에게 권한을 부여하고 회수하는 명령어로 GRANT·REVOKE가 해당한다.
SQL은 데이터 조작(DML), 구조 정의(DDL), 권한 제어(DCL), 트랜잭션 제어(TCL)로 나뉜다.
• COMMIT·ROLLBACK은 트랜잭션을 확정·취소하는 TCL이다.
• CREATE·ALTER는 객체 구조를 정의·변경하는 DDL이다.
• INSERT·MERGE는 데이터를 조작하는 DML이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(134,7,12,2,3,1,'SELECT 절의 표현에 대한 설명으로 적절하지 않은 것은?','SELECT 절의 표현에 대한 설명으로 적절하지 않은 것은?','','["+, -가 *, /보다 먼저 계산된다", "DISTINCT는 열 조합 전체로 중복을 없앤다", "Oracle은 ||로 문자열을 연결한다", "공백이 든 별칭은 큰따옴표로 감싼다"]',0,'① +, -가 *, /보다 먼저 계산된다','','SQLD','산술 연산은 곱셈·나눗셈이 덧셈·뺄셈보다 먼저 계산되므로, 순서를 바꾸려면 괄호를 써야 한다.
예를 들어 100 + 20 * 3은 160이고 (100 + 20) * 3은 360이며, 우선순위가 같으면 왼쪽부터 계산한다.
• DISTINCT는 SELECT 목록 전체 조합이 같은 행만 하나로 줄인다.
• 공백이나 특수문자가 든 별칭은 큰따옴표로 감싼다.
• Oracle은 ||, SQL Server는 +로 문자열을 잇는다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(135,7,13,2,3,1,'SELECT 문의 논리적 처리 순서에서 HAVING 절 바로 다음에 처리되는 절은?','SELECT 문의 논리적 처리 순서에서 HAVING 절 바로 다음에 처리되는 절은?','','["GROUP BY 절", "SELECT 절", "ORDER BY 절", "WHERE 절"]',1,'② SELECT 절','','HAVING','논리적 처리 순서는 FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY이므로 HAVING 다음은 SELECT 절이다.
SELECT가 ORDER BY보다 먼저 처리되기 때문에 ORDER BY에서는 SELECT 별칭을 쓸 수 있지만 WHERE·HAVING에서는 쓸 수 없다.
• ORDER BY는 SELECT 다음, 맨 마지막에 처리된다.
• GROUP BY는 HAVING보다 먼저 행을 그룹으로 묶는다.
• WHERE는 FROM 직후, 그룹화 전에 행을 거른다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(136,7,14,2,3,1,'Oracle 기준으로 다음 SQL을 실행한 결과로 옳은 것은?','Oracle 기준으로 다음 SQL을 실행한 결과로 옳은 것은?
[상품]
상품코드가격
KR-100115480
US-229950
JP-3051205
SELECT LPAD(상품코드, 6, ''#'') AS 코드,
ROUND(가격, -2) AS 반올림,
MOD(가격, 100) AS 나머지
FROM 상품
ORDER BY 가격 DESC;','','["코드반올림나머지\nKR-1001540080\n#US-22990050\nJP-30512005", "코드반올림나머지\nKR-1001550080\n#US-221000050\nJP-30512005", "코드반올림나머지\nKR-10011550080\n#US-221000050\nJP-30512005", "코드반올림나머지\nKR-1001550080\nUS-22#1000050\nJP-30512005"]',1,'② 코드반올림나머지
KR-1001550080
#US-221000050
JP-30512005','','Oracle, KR-100115480, US-229950, JP-3051205, LPAD','LPAD는 원본이 지정 길이보다 길면 잘라서 KR-1001이 KR-100이 되고, ROUND(가격, -2)는 십의 자리에서 반올림해 9950을 10000으로 만든다.
MOD(가격, 100)은 100으로 나눈 나머지라 80·50·5가 되며, 행은 가격 내림차순으로 정렬된다.
• KR-1001을 그대로 둔 표는 LPAD의 잘림을 놓쳤다.
• 15400·9900은 반올림이 아니라 TRUNC로 버린 결과이다.
• US-22#은 오른쪽을 채우는 RPAD의 결과이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(137,7,15,2,3,1,'Oracle 기준으로 다음 SQL을 실행한 결과로 옳은 것은?','Oracle 기준으로 다음 SQL을 실행한 결과로 옳은 것은?
[예약]
예약번호인원할인율
14(null)
2210
3(null)0
435
SELECT 예약번호, NVL(인원, 1) AS 인원수,
NVL2(할인율, ''할인'', ''정가'') AS 구분,
NULLIF(할인율, 0) AS 할인
FROM 예약
ORDER BY 예약번호;','','["예약번호인원수구분할인\n14정가(null)\n22할인10\n31할인(null)\n43할인5", "예약번호인원수구분할인\n14정가(null)\n22할인10\n31할인0\n43할인5", "예약번호인원수구분할인\n14정가0\n22할인10\n31할인(null)\n43할인5", "예약번호인원수구분할인\n14정가(null)\n22할인10\n31정가(null)\n43할인5"]',0,'① 예약번호인원수구분할인
14정가(null)
22할인10
31할인(null)
43할인5','','Oracle, NVL, NVL2, NULLIF, ORDER','NVL2는 0도 NULL이 아닌 값으로 보므로 예약번호 3의 구분은 ''할인''이고, NULLIF(할인율, 0)은 두 값이 같으면 NULL을 돌려주어 그 행의 할인이 NULL이 된다.
NVL(인원, 1)은 인원이 NULL인 예약번호 3만 1로 바꾸며, 할인율이 NULL인 예약번호 1은 NULLIF 결과도 NULL로 남는다.
• 예약번호 3을 ''정가''로 둔 표는 0을 NULL로 착각했다.
• 예약번호 3의 할인을 0으로 둔 표는 NULLIF의 동작을 놓쳤다.
• 예약번호 1의 할인을 0으로 둔 표는 NULLIF가 NULL을 0으로 바꾼다고 보았다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(138,7,16,2,3,1,'Oracle 기준으로 다음 결과를 얻기 위해 ㉠에 공통으로 들어갈 식으로 옳은 것은?','Oracle 기준으로 다음 결과를 얻기 위해 ㉠에 공통으로 들어갈 식으로 옳은 것은?
[주문]
주문번호고객번호주문일자금액
1102026-03-0530000
2112026-03-2812000
3102026-03-3145000
4122026-04-308000
5112026-05-0120000
6132026-05-3115000
SELECT ( ㉠ ) AS 주문월, COUNT(*) AS 건수, SUM(금액) AS 합계
FROM 주문
GROUP BY ( ㉠ )
ORDER BY 주문월;주문월건수합계
2026-03387000
2026-0418000
2026-05235000','','["TO_DATE(주문일자, ''MM'')", "TO_CHAR(주문일자, ''YYYY-MM'')", "EXTRACT(MONTH FROM 주문일자)", "TRUNC(주문일자, ''MONTH'')"]',1,'② TO_CHAR(주문일자, ''YYYY-MM'')','','Oracle, COUNT, SUM, GROUP, ORDER','결과의 주문월이 ''2026-03'' 같은 문자열이므로 날짜를 지정 형식의 문자로 바꾸는 TO_CHAR(날짜, ''YYYY-MM'')가 들어가야 한다.
같은 식으로 GROUP BY 하면 3월 3건·4월 1건·5월 2건이 월별로 묶이고 금액이 합산된다.
• EXTRACT(MONTH ...)는 연도 없이 3 같은 숫자 월만 돌려준다.
• TRUNC(날짜, ''MONTH'')는 2026-03-01 같은 월초 날짜를 돌려준다.
• TO_DATE는 문자를 날짜로 바꾸는 함수라 결과가 문자열이 되지 않는다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(139,7,17,2,3,1,'다음 SQL을 실행한 결과로 옳은 것은?','다음 SQL을 실행한 결과로 옳은 것은?
[도서]
도서번호분류가격
1IT18000
2경제25000
3IT32000
4경제15000
5소설27000
6IT9000
7경제20000
SELECT 도서번호
FROM 도서
WHERE 분류 = ''IT'' OR 분류 = ''경제'' AND 가격 >= 20000
ORDER BY 도서번호;','','["도서번호\n1\n2\n3\n6", "도서번호\n1\n2\n3\n6\n7", "도서번호\n1\n2\n3\n4\n6\n7", "도서번호\n2\n3\n7"]',1,'② 도서번호
1
2
3
6
7','','ORDER','AND가 OR보다 먼저 평가되므로 조건은 분류 = ''IT'' OR (분류 = ''경제'' AND 가격 >= 20000)으로 해석된다.
IT 도서 1·3·6은 가격과 무관하게 모두 나오고, 경제 도서는 가격이 20000 이상인 2·7만 남아 도서번호 1, 2, 3, 6, 7이 조회된다.
• 2, 3, 7만 남은 표는 OR를 먼저 묶은 (IT OR 경제) AND 가격 조건의 결과이다.
• 7이 빠진 표는 경계값 20000을 포함하는 >=를 놓쳤다.
• 4까지 나온 표는 가격 조건을 아예 무시한 결과이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(140,7,18,2,3,1,'WHERE 절 연산자에 대한 설명으로 옳은 것은?','WHERE 절 연산자에 대한 설명으로 옳은 것은?','','["IN 목록의 값들은 AND로 연결된다", "= NULL로 NULL인 행을 찾을 수 있다", "LIKE ''_A%''는 A로 시작하는 값이다", "BETWEEN은 양 끝값을 포함한다"]',3,'④ BETWEEN은 양 끝값을 포함한다','','SQLD','BETWEEN a AND b는 a 이상 b 이하, 즉 양 끝값을 포함하는 범위 조건이다.
LIKE의 _는 정확히 한 글자, %는 0글자 이상을 뜻하며, NULL 비교는 반드시 IS NULL로 한다.
• ''_A%''는 두 번째 글자가 A인 값을 찾는다.
• = NULL 비교는 참이 되지 않아 어떤 행도 반환하지 않는다.
• IN 목록은 OR로 연결된 등호 조건과 같다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(141,7,19,2,3,1,'Oracle 기준으로 다음 SQL을 실행한 결과로 옳은 것은?','Oracle 기준으로 다음 SQL을 실행한 결과로 옳은 것은?
[수강]
학번강의코드점수
101DB80
102DB(null)
103DB100
101OS(null)
104OS(null)
105(null)70
SELECT 강의코드, COUNT(*) AS 인원, COUNT(점수) AS 응시,
SUM(점수) AS 합계, AVG(점수) AS 평균
FROM 수강
GROUP BY 강의코드
ORDER BY 강의코드;','','["강의코드인원응시합계평균\nDB3218090\nOS20(null)(null)\n(null)117070", "강의코드인원응시합계평균\nDB3218060\nOS20(null)(null)\n(null)117070", "강의코드인원응시합계평균\nDB3218090\nOS20(null)(null)", "강의코드인원응시합계평균\nDB3218090\nOS2000\n(null)117070"]',0,'① 강의코드인원응시합계평균
DB3218090
OS20(null)(null)
(null)117070','','Oracle, COUNT, SUM, AVG, GROUP','집계 함수는 NULL을 제외하므로 DB의 평균은 180/2=90이고, 점수가 모두 NULL인 OS는 COUNT(점수)가 0, SUM·AVG가 NULL이다.
그룹 기준 열의 NULL도 하나의 그룹이 되어 강의코드가 NULL인 행이 따로 나오고, Oracle 오름차순에서는 맨 뒤에 정렬된다.
• DB 평균을 60으로 둔 표는 NULL을 0으로 보고 3으로 나눴다.
• OS의 합계·평균을 0으로 둔 표는 값이 없는 SUM을 0으로 착각했다.
• NULL 그룹을 뺀 표는 GROUP BY가 NULL 키도 묶는다는 점을 놓쳤다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(142,7,20,2,3,1,'다음 SQL을 실행한 결과로 옳은 것은?','다음 SQL을 실행한 결과로 옳은 것은?
[주문]
주문번호지점금액
1서울12000
2대전(null)
3서울8000
4(null)5000
5대전7000
SELECT COUNT(*) AS 건수, SUM(금액) AS 합계,
COALESCE(MAX(금액), 0) AS 최대
FROM 주문
WHERE 지점 = ''부산'';','','["건수합계최대\n(null)(null)0", "건수합계최대\n000", "건수합계최대", "건수합계최대\n0(null)0"]',3,'④ 건수합계최대
0(null)0','','COUNT, SUM, COALESCE, MAX','GROUP BY 없이 집계 함수만 쓰면 조건에 맞는 행이 없어도 결과는 항상 1행이며, 이때 COUNT(*)는 0, SUM은 NULL이다.
MAX도 NULL이지만 COALESCE가 0으로 바꾸어 최대는 0이 되고, 같은 쿼리에 GROUP BY를 붙이면 만들어질 그룹이 없어 0행이 된다.
• 행이 없는 표는 GROUP BY가 있을 때의 동작이다.
• 합계를 0으로 둔 표는 빈 집합의 SUM을 0으로 착각했다.
• 건수를 NULL로 둔 표는 COUNT가 빈 집합에서 0을 돌려준다는 점을 놓쳤다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(143,7,21,2,3,1,'Oracle 기준으로 다음 SQL 중 오류가 발생하는 것을 모두 고른 것은?','Oracle 기준으로 다음 SQL 중 오류가 발생하는 것을 모두 고른 것은?
[매출]
지점월금액
강남1120
강남280
잠실160
판교1200
판교230
㉠ SELECT 지점 FROM 매출 GROUP BY 지점 HAVING COUNT(*) >= 2;
㉡ SELECT 지점, SUM(금액) FROM 매출 WHERE SUM(금액) > 100 GROUP BY 지점;
㉢ SELECT 지점, 금액 FROM 매출 GROUP BY 지점;
㉣ SELECT COUNT(*) FROM 매출 HAVING COUNT(*) > 3;','','["㉠, ㉢, ㉣", "㉡", "㉡, ㉢", "㉡, ㉣"]',2,'③ ㉡, ㉢','','Oracle, SQL, GROUP, HAVING, COUNT','집계 함수는 그룹이 만들어진 뒤 평가되므로 WHERE 절에 쓸 수 없고, GROUP BY에 없는 일반 열은 집계 없이 SELECT 절에 올 수 없다.
따라서 WHERE에 SUM을 쓴 ㉡과 그룹 기준이 아닌 금액을 그대로 조회한 ㉢이 오류를 일으킨다.
• ㉠은 SELECT에 없는 집계를 HAVING에 써도 되므로 정상 실행된다.
• ㉣은 GROUP BY 없이 테이블 전체를 한 그룹으로 보고 HAVING을 적용한다.
• ㉡만 고르면 GROUP BY 열 제약을 어긴 ㉢을 놓친 것이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(144,7,22,2,3,1,'Oracle 기준으로 다음 SQL을 실행한 결과로 옳은 것은?','Oracle 기준으로 다음 SQL을 실행한 결과로 옳은 것은?
[사원]
사번이름부서코드급여
1김민D20300
2이준D10400
3박서D20250
4최유(null)350
5정하D10380
6한결D30280
SELECT 이름, 부서코드 AS 부서, 급여 * 12 AS 연봉
FROM 사원
ORDER BY 2 DESC, 연봉;','','["이름부서연봉\n최유(null)4200\n한결D303360\n박서D203000\n김민D203600\n정하D104560\n이준D104800", "이름부서연봉\n최유(null)4200\n한결D303360\n김민D203600\n박서D203000\n이준D104800\n정하D104560", "이름부서연봉\n정하D104560\n이준D104800\n박서D203000\n김민D203600\n한결D303360\n최유(null)4200", "이름부서연봉\n한결D303360\n박서D203000\n김민D203600\n정하D104560\n이준D104800\n최유(null)4200"]',0,'① 이름부서연봉
최유(null)4200
한결D303360
박서D203000
김민D203600
정하D104560
이준D104800','','Oracle, ORDER, DESC','ORDER BY 2 DESC는 두 번째 열인 부서를 내림차순으로 정렬하며, Oracle은 NULL을 가장 큰 값으로 보아 DESC에서 NULL이 맨 앞에 온다.
DESC는 바로 앞 키에만 적용되므로 같은 부서 안에서는 별칭 연봉 기준 오름차순이 되어 D20은 박서·김민, D10은 정하·이준 순이다.
• 최유를 맨 뒤에 둔 표는 NULL을 가장 작은 값으로 보았다.
• 같은 부서에서 연봉이 큰 사원을 먼저 둔 표는 DESC가 모든 키에 적용된다고 보았다.
• D10부터 나열한 표는 부서를 오름차순으로 정렬했다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(145,7,23,2,4,1,'다음 SQL을 실행한 결과로 옳은 것은?','다음 SQL을 실행한 결과로 옳은 것은?
[고객]
고객번호고객명누적금액
1가람50000
2나무100000
3다솜299999
4라온300000
5마음(null)
6보람1200000
[등급]
등급명하한상한
일반0100000
실버100000300000
골드3000001000000
SELECT C.고객명, G.등급명
FROM 고객 C
JOIN 등급 G
ON C.누적금액 BETWEEN G.하한 AND G.상한
ORDER BY C.고객번호, G.하한;','','["고객명등급명\n가람일반\n나무실버\n다솜실버\n라온골드", "고객명등급명\n가람일반\n나무일반\n나무실버\n다솜실버\n라온실버\n라온골드", "고객명등급명\n가람일반\n나무일반\n다솜실버\n라온실버", "고객명등급명\n가람일반\n나무일반\n나무실버\n다솜실버\n라온실버\n라온골드\n마음(null)\n보람(null)"]',1,'② 고객명등급명
가람일반
나무일반
나무실버
다솜실버
라온실버
라온골드','','JOIN, BETWEEN, ORDER','비등가 조인(Non-Equi Join)은 BETWEEN 조건을 만족하는 등급마다 행을 만들므로, 경계값 100000과 300000은 두 등급에 동시에 걸려 각각 2행이 된다.
50000·299999는 1행씩이고, 누적금액이 NULL인 마음과 범위를 벗어난 보람은 조건이 참이 아니어서 빠지므로 2+2+1+1=6행이다.
• 나무를 실버에만 둔 표는 BETWEEN이 하한만 포함한다고 보았다.
• 라온을 실버에만 둔 표는 BETWEEN이 상한만 포함한다고 보았다.
• 마음·보람이 있는 표는 OUTER JOIN처럼 짝 없는 행을 남겼다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(146,7,24,2,3,1,'[고객] 테이블이 5행, [상품] 테이블이 8행일 때 다음 SQL의 결과 행 수는?','[고객] 테이블이 5행, [상품] 테이블이 8행일 때 다음 SQL의 결과 행 수는?
SELECT 고객.고객명, 상품.상품명
FROM 고객, 상품;','','["8행", "13행", "40행", "5행"]',2,'③ 40행','','SQLD','FROM 절에 두 테이블을 나열하고 조인 조건을 주지 않으면 모든 행이 서로 짝지어지는 카티션 곱(Cartesian Product)이 되어 5×8=40행이 나온다.
ANSI 표준의 CROSS JOIN과 같은 결과이며, 조인 조건을 빠뜨리면 의도치 않게 행이 크게 늘어나므로 주의해야 한다.
• 5행은 고객 테이블만 조회한 행 수이다.
• 8행은 상품 테이블만 조회한 행 수이다.
• 13행은 두 테이블을 UNION ALL로 이어 붙인 경우의 행 수이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(147,7,25,2,4,1,'다음 SQL을 실행한 결과로 옳은 것은?','다음 SQL을 실행한 결과로 옳은 것은?
[부서]
부서코드부서명
D1기획
D2영업
D3개발
D4총무
[사원]
사번이름부서코드직급
1가윤D1대리
2나래D1과장
3다온D2과장
4라희D3대리
5마루D3대리
6사랑(null)대리
SELECT D.부서명, E.이름
FROM 부서 D
LEFT OUTER JOIN 사원 E
ON D.부서코드 = E.부서코드
AND E.직급 = ''대리''
ORDER BY D.부서코드, E.사번;','','["부서명이름\n기획가윤\n영업(null)\n개발라희\n개발마루\n총무(null)", "부서명이름\n기획가윤\n영업(null)\n개발라희\n개발마루\n총무(null)\n(null)사랑", "부서명이름\n기획가윤\n개발라희\n개발마루", "부서명이름\n기획가윤\n기획나래\n영업다온\n개발라희\n개발마루\n총무(null)"]',0,'① 부서명이름
기획가윤
영업(null)
개발라희
개발마루
총무(null)','','LEFT, OUTER, JOIN, ORDER','ON 절의 직급 조건은 조인 대상만 제한하므로 LEFT OUTER JOIN의 왼쪽인 부서 4개는 모두 남고, 대리가 없는 영업·총무는 이름이 NULL로 나온다.
기획에는 대리인 가윤만, 개발에는 라희·마루가 붙어 모두 5행이며, 부서코드가 없는 사랑은 왼쪽 테이블에 짝이 없어 나오지 않는다.
• 3행 표는 직급 조건을 WHERE에 둔 것처럼 NULL 행을 지웠다.
• 나래·다온이 붙은 표는 ON 절의 직급 조건을 무시했다.
• 부서명이 NULL인 행이 있는 표는 FULL OUTER JOIN의 결과이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(148,7,26,2,4,1,'다음 SQL을 실행했을 때 결과 행 수와, 그중 주문번호가 NULL인 행의 수를 순서대로 나열한 것은?','다음 SQL을 실행했을 때 결과 행 수와, 그중 주문번호가 NULL인 행의 수를 순서대로 나열한 것은?
[고객]
고객번호고객명
1김하늘
2박도윤
3이서준
4최유나
[주문]
주문번호고객번호금액상태
101130000완료
102115000취소
103220000취소
104312000완료
10538000완료
106(null)5000완료
SELECT C.고객명, O.주문번호
FROM 고객 C LEFT OUTER JOIN 주문 O
ON C.고객번호 = O.고객번호
AND O.상태 = ''완료''
ORDER BY C.고객명, O.주문번호;','','["3, 0", "4, 1", "5, 2", "6, 1"]',2,'③ 5, 2','','LEFT, OUTER, JOIN, ORDER','ON 절의 상태 조건은 조인 매칭 조건으로만 쓰이므로, 완료 주문이 없는 고객도 LEFT OUTER JOIN에 의해 주문번호 NULL 행으로 남아 5행이 된다.
김하늘 101, 이서준 104·105가 매칭되고 취소 주문만 있는 박도윤과 주문이 없는 최유나는 NULL 로 1행씩 보존된다. 고객번호가 NULL 인 106 주문은 기준 테이블에 짝이 없어 나오지 않는다.
• 상태 조건을 WHERE 절에 둔 경우라야 NULL 행이 걸러져 3행이 된다.
• 상태 조건을 무시하면 취소 주문까지 붙어 6행이 된다.
• 박도윤을 빼는 것은 매칭 실패 행을 보존하는 외부 조인 규칙에 어긋난다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(149,7,27,2,3,1,'다음 [결과]가 나오도록 SQL의 ( ㉠ )에 들어갈 구문으로 옳은 것은?','다음 [결과]가 나오도록 SQL의 ( ㉠ )에 들어갈 구문으로 옳은 것은?
[사원]
사원번호사원명부서코드지역
1강민서D1서울
2윤재희D2부산
3서도현D1부산
4임채원D3서울
5조하린(null)서울
[부서]
부서코드부서명지역
D1영업서울
D2개발부산
D3인사대전
SELECT 부서코드, E.사원명, D.부서명
FROM 사원 E ( ㉠ )
ORDER BY 부서코드, E.사원명;[결과]
부서코드사원명부서명
D1강민서영업
D1서도현영업
D2윤재희개발
D3임채원인사','','["NATURAL JOIN 부서 D", "CROSS JOIN 부서 D", "JOIN 부서 D ON E.부서코드 = D.부서코드", "JOIN 부서 D USING (부서코드)"]',3,'④ JOIN 부서 D USING (부서코드)','','ORDER','USING (부서코드)는 지정한 열만 등가 조인하고 그 열을 하나로 합쳐 주므로, 접두어 없는 부서코드를 SELECT·ORDER BY 에 쓸 수 있다.
부서코드만으로 묶이면 서도현(부산)도 D1 영업과 연결되어 4행이 된다. 부서코드가 NULL 인 조하린은 등가 조건을 만족하지 못해 빠진다.
• NATURAL JOIN 은 동명 열인 지역까지 비교해 강민서·윤재희 2행만 남는다.
• ON 조인은 양쪽 부서코드가 모두 남아 접두어 없는 부서코드가 모호하다는 오류가 난다.
• CROSS JOIN 도 부서코드가 두 테이블에 있어 같은 모호성 오류가 난다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(150,7,28,2,3,1,'다음 SQL의 실행 결과에서 건수와 최저가를 순서대로 나열한 것은?','다음 SQL의 실행 결과에서 건수와 최저가를 순서대로 나열한 것은?
[상품]
상품코드분류가격
P1A3000
P2A5000
P3B2000
P4B4000
P5C4500
P6C1500
SELECT COUNT(*) AS 건수, MIN(가격) AS 최저가
FROM 상품
WHERE 가격 > ALL (SELECT 가격
FROM 상품
WHERE 분류 = ''B'');','','["3, 4000", "2, 4500", "2, 2000", "4, 3000"]',1,'② 2, 4500','','P1A3000, P2A5000, P3B2000, P4B4000, P5C4500','> ALL은 서브쿼리가 돌려준 모든 값보다 커야 하므로 B 분류 가격 2000·4000 중 최댓값 4000을 넘는 행만 남는다.
4000을 넘는 상품은 P2(5000)와 P5(4500) 두 행이므로 건수는 2, 최저가는 4500이다.
• 4건·3000은 최솟값 2000만 넘으면 되는 ANY 로 읽은 결과다.
• 3건·4000은 같은 값도 포함하는 >= ALL 로 읽은 결과다.
• 2건·2000은 서브쿼리 값과 같은 행을 고르는 IN 의 결과다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(151,7,29,2,3,1,'각 강의에서 그 강의 평균 점수를 넘는 수강 행만 다음 [결과]처럼 조회하려 한다. ( ㉠ )에 들어갈 조건으로 옳은 것은…','각 강의에서 그 강의 평균 점수를 넘는 수강 행만 다음 [결과]처럼 조회하려 한다. ( ㉠ )에 들어갈 조건으로 옳은 것은?
[수강]
학생번호강의코드점수
S1DB80
S2DB60
S3DB70
S1OS90
S2OS50
S4OS85
S3NW62
S4NW58
SELECT A.학생번호, A.강의코드, A.점수
FROM 수강 A
WHERE A.점수 > (SELECT AVG(B.점수)
FROM 수강 B
WHERE ( ㉠ ))
ORDER BY A.강의코드, A.학생번호;[결과]
학생번호강의코드점수
S1DB80
S3NW62
S1OS90
S4OS85','','["B.학생번호 = A.학생번호", "A.강의코드 IS NOT NULL", "B.강의코드 = A.강의코드", "B.점수 >= A.점수"]',2,'③ B.강의코드 = A.강의코드','','S1DB80, S2DB60, S3DB70, S1OS90, S2OS50','바깥 행의 강의코드로 서브쿼리를 묶는 연관 서브쿼리 조건 B.강의코드 = A.강의코드를 써야 행마다 그 강의의 평균과 비교한다.
DB 평균 70, OS 평균 75, NW 평균 60이므로 S1(DB 80), S3(NW 62), S1(OS 90), S4(OS 85) 4행이 남고 평균과 같은 S3(DB 70)은 빠진다.
• 학생번호 로 묶으면 학생별 평균과 비교해 S2 의 DB 60 같은 행이 섞인다.
• 자기 점수 이상인 점수의 평균은 자기 점수 미만일 수 없어 결과가 0행이다.
• 바깥 열의 NULL 여부만 보면 전체 평균 69.375 와 비교하게 되어 S3 의 DB 70 이 들어온다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(152,7,30,2,4,1,'서브쿼리와 뷰(View)에 대한 설명으로 적절하지 않은 것은?','서브쿼리와 뷰(View)에 대한 설명으로 적절하지 않은 것은?','','["인라인 뷰는 FROM 절에 쓰는 서브쿼리다", "스칼라 서브쿼리는 값 하나만 반환해야 한다", "뷰는 조회 결과 데이터를 따로 저장한다", "뷰로 테이블 구조 변경의 영향을 줄인다"]',2,'③ 뷰는 조회 결과 데이터를 따로 저장한다','','View','뷰는 SELECT 문 정의만 저장하는 가상 테이블이고, 조회할 때마다 기반 테이블에서 데이터를 가져오므로 결과를 따로 저장하지 않는다.
결과를 물리적으로 저장하는 것은 구체화 뷰(Materialized View) 같은 별도 객체의 특징이다.
• 스칼라 서브쿼리는 한 행 한 열의 값 하나를 돌려주어야 한다.
• FROM 절 서브쿼리를 인라인 뷰라 부른다.
• 뷰는 논리적 독립성을 주어 기반 구조 변경의 영향을 줄인다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(153,7,31,2,4,1,'다음 ㉠, ㉡ SQL의 결과 행 수를 순서대로 나열한 것은?','다음 ㉠, ㉡ SQL의 결과 행 수를 순서대로 나열한 것은?
[온라인주문]
고객번호
1
2
2
3
(null)
[매장주문]
고객번호
3
4
4
(null)
㉠ SELECT 고객번호 FROM 온라인주문
UNION
SELECT 고객번호 FROM 매장주문;
㉡ SELECT 고객번호 FROM 온라인주문
UNION ALL
SELECT 고객번호 FROM 매장주문;','','["5, 9", "7, 9", "4, 7", "4, 9"]',0,'① 5, 9','','UNION','UNION은 두 결과를 합친 뒤 전체 중복을 제거하므로 1, 2, 3, 4, NULL 의 5행이고, UNION ALL 은 중복을 그대로 두어 5+4=9행이다.
집합 연산의 중복 판정에서 NULL 은 서로 같은 값으로 취급되어 한 행으로 남는다.
• 4행은 NULL 을 결과에서 빼 버린 계산이다.
• 7행은 두 테이블에 걸친 중복만 지우고 한 테이블 안의 2·4 중복을 남긴 계산이다.
• UNION ALL 도 NULL 행을 지우지 않으므로 7행이 될 수 없다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(154,7,32,2,4,1,'다음 SQL의 [집합 연산자] 자리에 연산자를 바꿔 넣어 실행한 결과에 대한 설명으로 옳은 것은? (MINUS 는 Orac…','다음 SQL의 [집합 연산자] 자리에 연산자를 바꿔 넣어 실행한 결과에 대한 설명으로 옳은 것은? (MINUS 는 Oracle 의 차집합 연산자로 EXCEPT 와 같다)
[봄학기]
학번
10
20
20
30
(null)
[가을학기]
학번
20
40
(null)
SELECT 학번 FROM 봄학기
[집합 연산자]
SELECT 학번 FROM 가을학기;','','["MINUS 결과는 3행이다", "INTERSECT 결과는 2행이다", "UNION 결과에 NULL 행은 없다", "UNION ALL 결과는 7행이다"]',1,'② INTERSECT 결과는 2행이다','','MINUS, Oracle, EXCEPT','INTERSECT는 양쪽에 모두 있는 값을 중복 없이 돌려주는데, 집합 연산은 NULL 을 같은 값으로 비교하므로 20과 NULL 의 2행이 된다.
MINUS 는 봄학기에만 있는 10, 30을 중복 제거해 돌려준다.
• MINUS 결과는 20의 중복과 무관하게 10·30 의 2행이다.
• UNION 결과에는 NULL 이 한 행 포함된다.
• UNION ALL 은 5행과 3행을 그대로 이어 8행이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(155,7,33,2,5,1,'다음 SQL의 결과 행 수는?','다음 SQL의 결과 행 수는?
[매출]
지점분기금액
강남Q1100
강남Q2200
강남Q150
판교Q1300
성수Q280
성수Q3120
SELECT 지점, 분기, SUM(금액) AS 합계
FROM 매출
GROUP BY ROLLUP(지점, 분기)
ORDER BY 지점, 분기;','','["9행", "6행", "12행", "8행"]',0,'① 9행','','SUM, GROUP, ROLLUP, ORDER','ROLLUP(지점, 분기)는 (지점, 분기) 그룹, 지점별 소계, 전체 총계를 차례로 만든다.
(지점, 분기) 조합은 강남 Q1·Q2, 판교 Q1, 성수 Q2·Q3 의 5행이고 강남 Q1 두 건은 한 행으로 합쳐진다. 여기에 지점 소계 3행과 총계 1행을 더해 9행이다.
• 8행은 마지막 총계 행을 빠뜨린 계산이다.
• 12행은 분기별 소계까지 만드는 CUBE 의 결과다.
• 6행은 지점 소계 없이 총계만 더한 계산이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(156,7,34,2,5,1,'다음 SQL의 결과에서 객실유형 열이 NULL 로 표시되는 행은 모두 몇 개인가?','다음 SQL의 결과에서 객실유형 열이 NULL 로 표시되는 행은 모두 몇 개인가?
[예약]
지점객실유형인원
서울스탠다드2
서울디럭스3
서울스탠다드1
부산디럭스2
부산(null)4
제주스탠다드2
SELECT 지점, 객실유형, SUM(인원) AS 합계
FROM 예약
GROUP BY CUBE(지점, 객실유형);','','["4개", "6개", "3개", "5개"]',1,'② 6개','','SUM, GROUP, CUBE','CUBE는 (지점, 객실유형)·지점·객실유형·전체의 네 수준을 모두 만들며, 객실유형이 NULL 로 보이는 행은 지점 소계, 총계, 그리고 원래 NULL 값을 가진 그룹이다.
지점 소계 3행과 총계 1행에 원본 NULL 인 부산 상세 행 1행, 객실유형별 소계 중 NULL 그룹 1행이 더해져 6개다.
• 4개는 원본 데이터의 NULL 그룹 두 행을 모두 놓친 계산이다.
• 5개는 객실유형별 소계에도 NULL 그룹이 생기는 점을 놓친 계산이다.
• 3개는 지점 소계만 센 계산으로 총계를 빠뜨렸다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(157,7,35,2,5,1,'다음 [결과]가 나오도록 ( ㉠ )에 들어갈 구문으로 옳은 것은?','다음 [결과]가 나오도록 ( ㉠ )에 들어갈 구문으로 옳은 것은?
[판매]
지점상품수량
강남커피3
강남라떼2
판교커피4
판교(null)1
성수라떼6
SELECT 지점, 상품,
GROUPING(지점) AS G1,
GROUPING(상품) AS G2,
SUM(수량) AS 합계
FROM 판매
GROUP BY ( ㉠ )
ORDER BY G1, 지점, 상품;[결과]
지점상품G1G2합계
강남(null)015
성수(null)016
판교(null)015
(null)라떼108
(null)커피107
(null)(null)101','','["ROLLUP (지점, 상품)", "지점, 상품", "GROUPING SETS (지점, 상품)", "CUBE (지점, 상품)"]',2,'③ GROUPING SETS (지점, 상품)','','GROUPING, SUM, GROUP, ORDER','결과에는 지점별 합계와 상품별 합계만 있고 상세 행과 총계가 없으므로 GROUPING SETS (지점, 상품)이다.
상품별 집계에서 지점이 집계로 사라진 행은 G1=1 이고, 판교의 원본 NULL 상품 그룹은 GROUPING 값이 0이라 집계 NULL 과 구분된다.
• ROLLUP 은 지점·상품 상세 행과 총계를 함께 만든다.
• CUBE 는 상세 행, 두 소계, 총계를 모두 만든다.
• 단순 GROUP BY 는 상세 행만 만들고 G1·G2 가 모두 0이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(158,7,36,2,5,1,'다음 SQL의 결과로 나오는 RNK, DRNK, RN 값을 순서대로 나열한 것은?','다음 SQL의 결과로 나오는 RNK, DRNK, RN 값을 순서대로 나열한 것은?
[게시글]
글번호조회수
A190
A2120
A390
A4150
A5120
A660
SELECT RNK, DRNK, RN
FROM (SELECT 글번호,
RANK() OVER (ORDER BY 조회수 DESC) AS RNK,
DENSE_RANK() OVER (ORDER BY 조회수 DESC) AS DRNK,
ROW_NUMBER() OVER (ORDER BY 조회수 DESC, 글번호) AS RN
FROM 게시글) T
WHERE 글번호 = ''A3''
ORDER BY RN;','','["3, 3, 5", "4, 3, 4", "4, 4, 5", "4, 3, 5"]',3,'④ 4, 3, 5','','RNK, DRNK, A190, A2120, A390','조회수 내림차순은 150, 120, 120, 90, 90, 60 이고 A3 은 90 동점 그룹이므로 RANK는 앞선 3행을 건너뛴 4, DENSE_RANK는 세 번째 값이라 3이다.
ROW_NUMBER 는 동점을 글번호로 다시 정렬해 A1 이 4, A3 이 5를 받는다.
• RANK 를 3으로 보는 것은 DENSE_RANK 처럼 순위를 이어 붙인 것이다.
• DRNK 를 4로 보는 것은 DENSE_RANK 도 순위를 건너뛴다고 본 것이다.
• RN 을 4로 보는 것은 동점 안 정렬 기준인 글번호를 무시한 것이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(159,7,37,2,5,1,'다음 SQL의 결과에서 누적 열 값을 위에서부터 차례로 나열한 것은?','다음 SQL의 결과에서 누적 열 값을 위에서부터 차례로 나열한 것은?
[일매출]
지점일자금액
강남2026-03-0110
강남2026-03-0220
강남2026-03-025
강남2026-03-037
판교2026-03-0130
판교2026-03-0310
SELECT 지점, 일자, 금액,
SUM(금액) OVER (PARTITION BY 지점
ORDER BY 일자) AS 누적
FROM 일매출
ORDER BY 지점, 일자, 금액;','','["10, 35, 35, 42, 30, 40", "10, 15, 35, 42, 30, 40", "10, 35, 35, 42, 72, 82", "40, 65, 65, 82, 40, 82"]',0,'① 10, 35, 35, 42, 30, 40','','SUM, OVER, PARTITION, ORDER','윈도우 절 없이 ORDER BY 만 주면 기본 프레임이 RANGE UNBOUNDED PRECEDING이라, 강남 3월 2일 두 행은 같은 일자 전체를 포함한 35를 함께 받는다.
강남은 10, 35, 35, 42 로 누적되고 PARTITION BY 지점 때문에 판교에서 다시 시작해 30, 40 이 된다.
• 10, 15 로 이어지는 값은 행 단위 ROWS 프레임으로 계산한 것이다.
• 40, 65 로 시작하는 값은 지점 구분 없이 일자로만 누적한 것이다.
• 판교가 72, 82 가 되는 것은 파티션에서 누적이 초기화되는 점을 놓친 것이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(160,7,38,2,5,1,'다음 [결과]가 나오도록 ( ㉠ )에 들어갈 함수로 옳은 것은?','다음 [결과]가 나오도록 ( ㉠ )에 들어갈 함수로 옳은 것은?
[지점주문]
지점일자금액
강남2026-04-01100
강남2026-04-02300
강남2026-04-03200
판교2026-04-01500
판교2026-04-02400
SELECT 지점, 일자, 금액,
( ㉠ ) OVER (PARTITION BY 지점
ORDER BY 일자) AS 비교값
FROM 지점주문
ORDER BY 지점, 일자;[결과]
지점일자금액비교값
강남2026-04-01100(null)
강남2026-04-02300100
강남2026-04-03200300
판교2026-04-01500(null)
판교2026-04-02400500','','["LEAD(금액, 1, 0)", "LAG(금액)", "FIRST_VALUE(금액)", "MAX(금액)"]',1,'② LAG(금액)','','OVER, PARTITION, ORDER','결과의 비교값은 같은 지점에서 바로 앞 일자의 금액이고 지점별 첫 행이 NULL 이므로 LAG(금액)이다.
강남은 NULL, 100, 300, 판교는 NULL, 500 이 되어 PARTITION BY 경계에서 이전 값이 끊긴다.
• LEAD 는 다음 행 값을 가져와 강남이 300, 200, 0 이 된다.
• FIRST_VALUE 는 기본 프레임의 첫 행이라 강남이 모두 100 이다.
• MAX 는 누적 최댓값이라 강남이 100, 300, 300 이 된다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(161,7,39,2,5,1,'다음 SQL의 결과로 나오는 조와 백분위 값을 순서대로 나열한 것은?','다음 SQL의 결과로 나오는 조와 백분위 값을 순서대로 나열한 것은?
[영업실적]
사원명실적
가람95
나래88
다온81
라희74
마루67
바다60
SELECT 조, 백분위
FROM (SELECT 사원명,
NTILE(4) OVER (ORDER BY 실적 DESC) AS 조,
PERCENT_RANK() OVER (ORDER BY 실적 DESC) AS 백분위
FROM 영업실적) T
WHERE 사원명 = ''마루''
ORDER BY 조;','','["4, 0.8", "3, 0.8", "4, 0.83", "3, 0.83"]',1,'② 3, 0.8','','NTILE, OVER, ORDER, DESC, PERCENT_RANK','6행을 NTILE(4)로 나누면 나머지 2행을 앞 그룹부터 1개씩 더 주어 2, 2, 1, 1행이 되므로 다섯 번째인 마루는 3조다.
PERCENT_RANK는 (순위-1)/(전체 행 수-1)이므로 순위 5인 마루는 4/5 = 0.8 이다.
• 4조는 나머지 행을 뒤쪽 그룹에 몰아 1, 1, 2, 3, 4, 4 로 나눈 것이다.
• 0.83 은 순위를 전체 행 수로 나눈 CUME_DIST 식 계산이다.
• 4조와 0.83 은 두 계산을 모두 잘못 적용한 값이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(162,7,40,2,6,1,'Oracle 에서 다음 SQL을 실행했을 때 결과의 상품명을 출력 순서대로 나열한 것은? (상품판매 테이블은 표의 순서대로…','Oracle 에서 다음 SQL을 실행했을 때 결과의 상품명을 출력 순서대로 나열한 것은? (상품판매 테이블은 표의 순서대로 입력되었다)
[상품판매]
상품명판매량
노트북120
스피커180
키보드(null)
마우스300
책상90
모니터250
SELECT 상품명, 판매량
FROM (SELECT 상품명, 판매량
FROM 상품판매
ORDER BY 판매량 DESC, 상품명)
WHERE ROWNUM <= 3;','','["노트북, 스피커, 키보드", "책상, 노트북, 스피커", "마우스, 모니터, 스피커", "키보드, 마우스, 모니터"]',3,'④ 키보드, 마우스, 모니터','','Oracle, ORDER, DESC, ROWNUM','인라인 뷰에서 먼저 정렬한 뒤 ROWNUM을 매기므로 정렬 순서의 앞 3행이 나오는데, Oracle 은 NULL 을 최댓값으로 취급해 DESC 정렬 맨 앞에 둔다.
그래서 판매량이 NULL 인 키보드가 첫 행이 되고 마우스(300), 모니터(250)가 뒤따른다.
• 마우스부터 시작하는 것은 DESC 에서도 NULL 이 뒤로 간다고 본 것이다.
• 입력 순서 앞 3건이 나오는 것은 정렬 전에 ROWNUM 을 매기는 경우다.
• 책상부터 시작하는 것은 오름차순 정렬로 잘못 읽은 것이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(163,7,41,2,3,1,'SQL Server 에서 실행할 때 오류가 발생하는 SQL은? (상품 테이블에 상품명, 판매량 열이 있다)','SQL Server 에서 실행할 때 오류가 발생하는 SQL은? (상품 테이블에 상품명, 판매량 열이 있다)','','["SELECT TOP(50) PERCENT 상품명 FROM 상품", "SELECT 상품명 FROM 상품 ORDER BY 1 OFFSET 2 ROWS", "SELECT TOP(2) 상품명 FROM 상품 ORDER BY 판매량 DESC", "SELECT TOP(3) WITH TIES 상품명, 판매량 FROM 상품"]',3,'④ SELECT TOP(3) WITH TIES 상품명, 판매량 FROM 상품','','SQL, Server','WITH TIES는 마지막 순위와 같은 값을 가진 행을 함께 돌려주는 옵션이라 동점 기준이 되는 ORDER BY 절이 반드시 있어야 하며, 없으면 오류가 난다.
TOP 만 단독으로 쓰거나 PERCENT 를 붙인 경우는 ORDER BY 없이도 실행되며 다만 어떤 행이 나올지 보장되지 않는다.
• TOP(2)와 ORDER BY 를 함께 쓴 상위 2건 조회는 정상이다.
• TOP(50) PERCENT 는 전체의 절반 행을 돌려주는 정상 구문이다.
• ORDER BY 뒤 OFFSET 만 쓴 구문은 앞 2행을 건너뛰는 정상 구문이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(164,7,42,2,5,1,'Oracle 에서 다음 SQL을 실행했을 때 결과의 이름을 단계 순서대로 나열한 것은?','Oracle 에서 다음 SQL을 실행했을 때 결과의 이름을 단계 순서대로 나열한 것은?
[직원]
사번이름상사사번
1한서진(null)
2오지훈1
3정다인1
4배수아2
5노태윤4
6문가은4
7유하람3
SELECT LEVEL AS 단계, 이름
FROM 직원
START WITH 사번 = 4
CONNECT BY PRIOR 상사사번 = 사번
ORDER BY 단계;','','["배수아, 노태윤, 문가은", "배수아, 오지훈", "배수아, 오지훈, 한서진", "한서진, 오지훈, 배수아"]',2,'③ 배수아, 오지훈, 한서진','','Oracle, LEVEL, START, CONNECT, PRIOR','PRIOR 상사사번 = 사번은 이전 행의 상사사번을 사번으로 갖는 행, 곧 상사 쪽으로 올라가는 역방향 전개다.
시작 행 배수아가 LEVEL 1이고 그 상사 오지훈이 2, 루트 한서진이 3이 되며, 루트의 상사사번이 NULL 이라 전개가 끝난다.
• 부하 노태윤·문가은으로 내려가는 것은 PRIOR 사번 = 상사사번 인 순방향이다.
• 한서진을 1단계로 보는 것은 LEVEL 이 시작 행에서 1부터 매겨지는 점을 놓친 것이다.
• 루트도 연결 조건을 만족해 포함되므로 오지훈에서 끝나지 않는다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(165,7,43,2,5,1,'Oracle 에서 다음 SQL을 실행한 결과에 대한 설명으로 옳은 것은?','Oracle 에서 다음 SQL을 실행한 결과에 대한 설명으로 옳은 것은?
[카테고리]
코드이름상위코드
C1가전(null)
C2컴퓨터C1
C3노트북C2
C4주방C1
C5도서(null)
SELECT 이름,
CONNECT_BY_ROOT 이름 AS 루트,
CONNECT_BY_ISLEAF AS 리프,
SYS_CONNECT_BY_PATH(이름, ''/'') AS 경로
FROM 카테고리
START WITH 상위코드 IS NULL
CONNECT BY PRIOR 코드 = 상위코드;','','["도서 행의 경로 값은 /도서 이다", "노트북 행의 루트 값은 컴퓨터이다", "주방 행의 리프 값은 0이다", "컴퓨터 행의 리프 값은 1이다"]',0,'① 도서 행의 경로 값은 /도서 이다','','Oracle, CONNECT_BY_ROOT, CONNECT_BY_ISLEAF, SYS_CONNECT_BY_PATH, START','SYS_CONNECT_BY_PATH는 루트부터 현재 행까지 값을 구분자로 이어 붙이되 맨 앞에도 구분자를 두므로, 단독 루트인 도서 행의 경로는 /도서 이다.
CONNECT_BY_ROOT는 그 행이 속한 트리의 루트 값을, CONNECT_BY_ISLEAF 는 자식이 없으면 1, 있으면 0을 돌려준다.
• 노트북의 루트는 시작 행인 가전이며 컴퓨터는 바로 위 상위일 뿐이다.
• 주방은 하위 행이 없는 말단이라 리프 값이 1이다.
• 컴퓨터는 하위에 노트북이 있어 리프 값이 0이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(166,7,44,2,6,1,'Oracle 에서 [예약] 테이블에 다음 SQL 을 실행한 결과로 옳은 것은?','Oracle 에서 [예약] 테이블에 다음 SQL 을 실행한 결과로 옳은 것은?
[예약]
예약번호객실요일인원
1A토2
2A일3
3A토1
4B토4
5C금2
6C금3
7D일2
SELECT *
FROM (SELECT 객실, 요일, 인원 FROM 예약)
PIVOT (SUM(인원)
FOR 요일 IN (''토'' AS 토, ''일'' AS 일))
ORDER BY 객실;','','["객실토일\nA33\nB4(null)\nD(null)2", "객실토일\nA33\nB40\nC00\nD02", "객실토일금\nA33(null)\nB4(null)(null)\nC(null)(null)5\nD(null)2(null)", "객실토일\nA33\nB4(null)\nC(null)(null)\nD(null)2"]',3,'④ 객실토일
A33
B4(null)
C(null)(null)
D(null)2','','Oracle, SQL, PIVOT, SUM, ORDER','PIVOT은 IN 목록에 적은 ''토''·''일''만 열로 만들고, 인라인 뷰에 남은 객실로 묶으므로 객실 A·B·C·D 네 행이 나온다.
객실 C 는 금요일 예약뿐이라 두 피벗 열이 모두 NULL 인 행으로 남고, 값이 없는 칸은 SUM 대상이 없어 0 이 아닌 NULL 로 표시된다.
• 객실 C 가 빠진 표는 IN 목록 밖 값만 가진 그룹이 사라진다고 본 것이다.
• 빈 칸을 0 으로 채운 표는 집계 대상이 없는 SUM 이 0 을 돌려준다고 본 것이다.
• 금 열이 생긴 표는 IN 목록에 없는 값도 열로 펼쳐진다고 본 것이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(167,7,45,2,6,1,'Oracle 에서 다음 SQL을 실행했을 때 결과에 포함되는 아이디는? (대소문자 구분은 기본 설정을 따른다)','Oracle 에서 다음 SQL을 실행했을 때 결과에 포함되는 아이디는? (대소문자 구분은 기본 설정을 따른다)
[회원]
아이디가입일
kim012026-01-05
lee72026-01-09
park1232026-02-11
Choi222026-02-20
han_092026-03-02
yoon992026-03-15
jo12x2026-03-28
SELECT 아이디
FROM 회원
WHERE REGEXP_LIKE(아이디, ''^[a-z]+[0-9]{2}$'')
ORDER BY 아이디;','','["han_09", "park123", "yoon99", "Choi22"]',2,'③ yoon99','','Oracle, kim012026-01-05, lee72026-01-09, park1232026-02-11, Choi222026-02-20','패턴은 처음부터 소문자 1개 이상, 이어서 숫자 정확히 2개로 끝나야 하므로 yoon99 가 일치하고 결과는 kim01, yoon99 두 행이다.
REGEXP_LIKE 는 기본 설정에서 대소문자를 구분하며 ^ 와 $ 가 문자열 전체를 감싸 중간 일치를 허용하지 않는다.
• park123 은 숫자가 3개라 $ 앞의 {2} 를 만족하지 못한다.
• Choi22 는 첫 글자 C 가 대문자라 [a-z] 에 맞지 않는다.
• han_09 는 밑줄이 문자 클래스에 없어 일치하지 않는다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(168,7,46,2,3,1,'다음 UPDATE 문을 실행했을 때 수정되는 행의 수는?','다음 UPDATE 문을 실행했을 때 수정되는 행의 수는?
[재고]
상품코드수량
A5
B20
C(null)
D15
E30
UPDATE 재고
SET 수량 = 수량 + 10
WHERE 수량 < 20;','','["1건", "3건", "2건", "4건"]',2,'③ 2건','','UPDATE, B20, D15, E30, SET','UPDATE 는 WHERE 조건이 참인 행만 바꾸며, 수량이 NULL 인 C 는 비교 결과가 UNKNOWN이라 대상에서 빠진다.
조건을 만족하는 행은 A(5)와 D(15)뿐이므로 2건이 수정되고, 20인 B 는 미만 조건의 경계라 제외된다.
• 3건은 NULL 인 C 까지 조건을 만족한다고 본 계산이다.
• 4건은 경계값 20과 NULL 을 모두 포함한 계산이다.
• 1건은 A 만 조건에 맞는다고 본 계산으로 D 를 놓쳤다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(169,7,47,2,3,1,'빈 예약 테이블에 대해 Oracle 에서 다음 문장을 차례로 실행했다. 마지막 SELECT 결과로 나오는 예약번호는?','빈 예약 테이블에 대해 Oracle 에서 다음 문장을 차례로 실행했다. 마지막 SELECT 결과로 나오는 예약번호는?
INSERT INTO 예약 VALUES (10, ''하윤'');
SAVEPOINT SP1;
INSERT INTO 예약 VALUES (20, ''시우'');
SAVEPOINT SP2;
DELETE FROM 예약 WHERE 예약번호 = 10;
ROLLBACK TO SAVEPOINT SP1;
INSERT INTO 예약 VALUES (30, ''지아'');
COMMIT;
SELECT 예약번호 FROM 예약 ORDER BY 예약번호;','','["10, 20, 30", "30", "10, 30", "20, 30"]',2,'③ 10, 30','','Oracle, INSERT, VALUES, SAVEPOINT, SP1','ROLLBACK TO SAVEPOINT SP1은 SP1 이후의 작업만 취소하므로 20 입력과 10 삭제가 모두 되돌려지고, SP1 이전의 10 입력은 남는다.
이어서 30을 입력하고 COMMIT으로 확정하므로 10과 30이 남는다.
• 10, 20, 30이 남는 것은 SP2 까지만 되돌려 20 입력이 살아 있다고 본 결과다.
• 30만 남는 것은 20 입력은 취소되고 10 삭제는 그대로라고 본 것이다.
• 20과 30이 남는 것은 롤백이 10 삭제를 되돌리지 않는다고 본 것이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(170,7,48,2,3,1,'다음 테이블을 만든 뒤 ㉠~㉣을 각각 실행할 때 제약조건 위반으로 실패하는 것은?','다음 테이블을 만든 뒤 ㉠~㉣을 각각 실행할 때 제약조건 위반으로 실패하는 것은?
CREATE TABLE 회원 (
회원번호 INT PRIMARY KEY,
이메일 VARCHAR(50) UNIQUE,
이름 VARCHAR(20) NOT NULL,
나이 INT CHECK (나이 >= 14)
);
INSERT INTO 회원 VALUES (1, ''a@mail.com'', ''서윤'', 20);
㉠ INSERT INTO 회원 VALUES (2, NULL, ''도하'', 30);
㉡ INSERT INTO 회원 VALUES (3, ''b@mail.com'', ''이안'', 14);
㉢ INSERT INTO 회원 VALUES (4, ''c@mail.com'', NULL, 25);
㉣ INSERT INTO 회원 VALUES (5, ''d@mail.com'', ''나린'', NULL);','','["㉠", "㉢", "㉡", "㉣"]',1,'② ㉢','','CREATE, TABLE, INT, PRIMARY, KEY','이름 열에 NOT NULL 제약이 있으므로 이름에 NULL 을 넣는 ㉢은 실패한다.
UNIQUE 열에는 NULL 을 넣을 수 있고, CHECK 조건은 결과가 거짓일 때만 거부하므로 NULL 처럼 판단할 수 없는 값은 통과한다.
• ㉠은 이메일이 NULL 이지만 UNIQUE 는 NULL 입력을 막지 않는다.
• ㉡은 나이 14가 이상 조건의 경계값이라 CHECK 를 만족한다.
• ㉣은 나이가 NULL 이라 CHECK 결과가 UNKNOWN 으로 통과된다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(171,7,49,2,3,1,'Oracle 에서 상품 테이블(상품명, 단가, 비고 열 보유)에 실행할 때 문법 오류가 발생하는 것은?','Oracle 에서 상품 테이블(상품명, 단가, 비고 열 보유)에 실행할 때 문법 오류가 발생하는 것은?','','["ALTER TABLE 상품 DROP COLUMN 비고", "ALTER TABLE 상품 ADD (원산지 VARCHAR2(20))", "ALTER TABLE 상품 MODIFY (상품명 VARCHAR2(100))", "ALTER TABLE 상품 RENAME 단가 TO 판매가"]',3,'④ ALTER TABLE 상품 RENAME 단가 TO 판매가','','Oracle','Oracle 에서 열 이름을 바꾸려면 ALTER TABLE 상품 RENAME COLUMN 단가 TO 판매가처럼 RENAME COLUMN 키워드가 있어야 하므로 COLUMN 을 빠뜨린 구문은 오류다.
테이블 이름 변경은 RENAME 옛이름 TO 새이름 또는 ALTER TABLE … RENAME TO 로 쓴다.
• ADD 는 괄호 안에 새 열 정의를 적어 열을 추가하는 정상 구문이다.
• MODIFY 는 기존 열의 길이·타입을 바꾸는 Oracle 정상 구문이다.
• DROP COLUMN 은 지정한 열을 삭제하는 정상 구문이다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(172,7,50,2,3,1,'Oracle 에서 다음 문장을 차례로 실행한 뒤의 상태로 옳은 것은?','Oracle 에서 다음 문장을 차례로 실행한 뒤의 상태로 옳은 것은?
-- 관리자
GRANT SELECT ON 주문 TO U1 WITH GRANT OPTION;
-- U1
GRANT SELECT ON 주문 TO U2;
-- 관리자
REVOKE SELECT ON 주문 FROM U1;','','["U1, U2 모두 권한을 잃는다", "어느 쪽 권한도 회수되지 않는다", "U2 때문에 REVOKE 가 실패한다", "U1 만 권한을 잃는다"]',0,'① U1, U2 모두 권한을 잃는다','','Oracle, GRANT, OPTION, REVOKE','WITH GRANT OPTION으로 받은 객체 권한을 회수하면 그 사용자가 다른 사용자에게 넘겨준 권한까지 연쇄적으로 회수되므로 U1 과 U2 모두 SELECT 권한을 잃는다.
연쇄 회수가 일어나지 않는 것은 시스템 권한을 WITH ADMIN OPTION 으로 넘긴 경우다.
• U1 만 잃는 것은 WITH ADMIN OPTION 의 동작과 혼동한 것이다.
• 재부여한 권한이 있어도 REVOKE 는 실패하지 않는다.
• REVOKE 를 실행했으므로 U1 의 권한은 확실히 회수된다.','모두CBT SQLD 기출유형 (exam=111926)','');
INSERT INTO "questions" VALUES(173,8,1,1,1,1,'데이터 모델링 단계 중 논리적 모델링에서 수행하는 작업으로 가장 적절한 것은?','데이터 모델링 단계 중 논리적 모델링에서 수행하는 작업으로 가장 적절한 것은?','','["DBMS별 데이터 타입과 용량을 정한다", "정규화로 속성과 관계를 정제한다", "테이블스페이스와 인덱스를 정의한다", "핵심 엔터티만 추려 전사 관점을 잡는다"]',1,'② 정규화로 속성과 관계를 정제한다','','SQLD','논리적 모델링은 개념 모델을 업무 규칙에 맞게 구체화하며 정규화로 속성과 관계를 정제하는 단계이다.
특정 DBMS 와 무관하게 키·속성·관계를 확정하므로 재사용성이 가장 높은 산출물이 나온다.
• 테이블스페이스·인덱스 정의는 물리적 모델링에서 한다.
• 핵심 엔터티로 전사 관점을 잡는 일은 개념적 모델링이다.
• DBMS별 데이터 타입·용량 결정도 물리적 모델링이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(174,8,3,1,1,1,'속성(Attribute)에 대한 설명으로 가장 적절한 것은?','속성(Attribute)에 대한 설명으로 가장 적절한 것은?','','["하나의 속성에 여러 값을 묶어 저장한다", "한 인스턴스는 속성마다 값을 하나 가진다", "한 속성은 여러 엔터티에 동시에 속한다", "속성은 엔터티 없이 단독으로 존재한다"]',1,'② 한 인스턴스는 속성마다 값을 하나 가진다','','Attribute','속성은 엔터티를 설명하는 더 이상 쪼갤 수 없는 단위이며, 한 인스턴스는 각 속성에 대해 하나의 값만 가진다.
값이 여러 개라면 별도 엔터티로 분리하거나 속성을 나누어 원자성을 지켜야 한다.
• 여러 값을 한 속성에 묶으면 제1정규형을 위반한다.
• 속성은 반드시 어떤 엔터티에 소속되어야 의미를 가진다.
• 하나의 속성은 하나의 엔터티에만 소속된다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(175,8,4,1,1,1,'도서관에서 한 회원은 여러 도서를 대출하고, 한 도서도 여러 회원에게 대출된다. 이 관계를 논리 모델에서 처리하는 방법으로…','도서관에서 한 회원은 여러 도서를 대출하고, 한 도서도 여러 회원에게 대출된다. 이 관계를 논리 모델에서 처리하는 방법으로 가장 적절한 것은?','','["도서에 회원번호 속성 하나를 추가한다", "회원에 도서번호를 반복 속성으로 둔다", "대출 엔터티를 두어 1:M 둘로 푼다", "두 엔터티를 하나로 통합해 관리한다"]',2,'③ 대출 엔터티를 두어 1:M 둘로 푼다','','SQLD','회원과 도서는 M:N 관계이므로 논리 모델에서는 대출이라는 교차 엔터티를 두어 회원–대출, 도서–대출의 1:M 관계 둘로 해소한다.
대출에는 회원번호·도서번호가 FK 로 상속되고 대출일·반납일 같은 관계 고유 속성이 함께 놓인다.
• 도서에 회원번호 하나만 두면 여러 회원의 대출 이력을 담지 못한다.
• 회원에 도서번호를 반복해 두면 제1정규형을 어긴다.
• 두 엔터티를 통합하면 회원·도서 정보가 중복된다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(176,8,5,1,1,1,'주식별자의 특성에 대한 설명으로 적절하지 않은 것은?','주식별자의 특성에 대한 설명으로 적절하지 않은 것은?','','["유일성: 인스턴스를 유일하게 구분한다", "최소성: 여유 있게 속성을 더 포함한다", "존재성: 지정되면 반드시 값이 있다", "불변성: 지정된 값이 자주 바뀌지 않는다"]',1,'② 최소성: 여유 있게 속성을 더 포함한다','','SQLD','최소성은 유일성을 만족하는 데 필요한 최소한의 속성으로만 주식별자를 구성해야 한다는 뜻이므로, 속성을 여유 있게 더 넣는 것은 반대 방향이다.
예를 들어 환자번호만으로 유일하다면 환자번호+환자명은 최소성을 어긴 식별자가 된다.
• 유일성은 주식별자로 모든 인스턴스를 유일하게 구분하는 특성이다.
• 불변성은 한번 지정된 값이 자주 변하지 않아야 한다는 특성이다.
• 존재성은 주식별자에 반드시 값이 들어가 NULL 이 없다는 특성이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(177,8,6,1,1,1,'BCNF(Boyce-Codd 정규형)를 만족하는 조건으로 옳은 것은?','BCNF(Boyce-Codd 정규형)를 만족하는 조건으로 옳은 것은?','','["키가 아닌 속성 사이 종속만 없애면 된다", "모든 속성 값이 원자값이면 된다", "기본키에 대한 부분 종속을 없애면 된다", "모든 결정자가 후보키가 되어야 한다"]',3,'④ 모든 결정자가 후보키가 되어야 한다','','BCNF, Boyce-Codd','BCNF 는 함수 종속의 모든 결정자가 후보키여야 한다는 조건으로, 제3정규형보다 강한 정규형이다.
후보키가 아닌 속성이 다른 속성을 결정하면 3NF 를 만족해도 BCNF 위반이므로 그 결정자를 기준으로 테이블을 분해한다.
• 모든 속성 값이 원자값인 것은 제1정규형 조건이다.
• 기본키에 대한 부분 종속 제거는 제2정규형 조건이다.
• 키가 아닌 속성 사이의 이행 종속 제거는 제3정규형 조건이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(178,8,8,1,1,1,'숙박 예약 모델의 다음 관계 중 두 엔터티의 인스턴스를 반드시 하나의 트랜잭션으로 함께 입력해야 하는 구조는?','숙박 예약 모델의 다음 관계 중 두 엔터티의 인스턴스를 반드시 하나의 트랜잭션으로 함께 입력해야 하는 구조는?','','["리뷰는 예약이 있을 때만 작성된다", "예약과 결제가 서로 필수로 참여한다", "회원은 예약 없이도 존재할 수 있다", "객실은 예약과 무관하게 등록된다"]',1,'② 예약과 결제가 서로 필수로 참여한다','','SQLD','예약과 결제가 서로 필수 참여라면 어느 한쪽만 저장된 상태는 업무 규칙 위반이므로 두 인스턴스를 하나의 트랜잭션으로 함께 입력·커밋해야 한다.
한쪽만 필수인 관계는 부모를 먼저 입력해 두고 자식을 나중에 별도 트랜잭션으로 넣어도 정합성이 깨지지 않는다.
• 예약이 없는 회원은 단독으로 입력할 수 있다.
• 객실은 예약과 별개로 먼저 등록해 둘 수 있다.
• 리뷰는 예약이 이미 있으면 나중에 따로 입력해도 된다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(179,8,9,1,1,1,'진료 엔터티의 속성 중 NULL 허용으로 설계하는 것이 가장 타당한 것은?','진료 엔터티의 속성 중 NULL 허용으로 설계하는 것이 가장 타당한 것은?','','["환자번호(필수 관계의 FK)", "진료번호(주식별자)", "재진예약일(다음 방문 날짜)", "진료일시(진료 시작 시각)"]',2,'③ 재진예약일(다음 방문 날짜)','','SQLD','재진예약일은 다음 방문이 정해지지 않은 진료에서는 값이 없을 수 있으므로 NULL 허용이 업무 규칙에 맞다.
반대로 식별자·필수 관계의 FK·업무상 반드시 생기는 값은 NOT NULL로 두어야 데이터 누락을 막는다.
• 진료번호는 주식별자라 존재성에 따라 NULL 이 될 수 없다.
• 진료일시는 진료가 생기는 순간 반드시 정해지는 값이다.
• 필수 관계의 FK 인 환자번호가 NULL 이면 관계가 깨진다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(180,8,10,1,1,1,'다음 수강신청 테이블은 시퀀스로 부여한 인조식별자 신청ID 를 기본키로 쓴다. 한 학생은 같은 강좌를 한 번만 신청할 수 …','다음 수강신청 테이블은 시퀀스로 부여한 인조식별자 신청ID 를 기본키로 쓴다. 한 학생은 같은 강좌를 한 번만 신청할 수 있을 때, 이 설계를 보완하는 방법으로 가장 적절한 것은?
수강신청
신청ID학번강좌코드신청일
12026001C102026-03-02
22026002C102026-03-02
32026001C202026-03-03
42026001C102026-03-04','','["학번+강좌코드에 유니크 제약을 둔다", "신청ID 에 NOT NULL 제약을 추가한다", "신청일을 기본키로 바꾸어 사용한다", "학번 단독으로 유니크 제약을 건다"]',0,'① 학번+강좌코드에 유니크 제약을 둔다','','SQLD','인조식별자만 기본키로 두면 같은 학생의 같은 강좌 신청이 신청ID 만 달리해 중복 입력되며, 실제로 2026001·C10 신청이 두 행 저장되었다.
본질식별자인 (학번, 강좌코드)에 유니크 제약을 걸면 인조식별자를 유지하면서도 업무상 중복을 막을 수 있다.
• 신청일은 여러 신청이 같은 날 생기므로 유일성이 없다.
• 신청ID 는 기본키라 이미 NOT NULL 이며 중복을 막지 못한다.
• 학번 단독 유니크는 한 학생의 여러 강좌 신청까지 막는다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(181,8,11,2,3,1,'관계형 데이터베이스의 테이블에 대한 설명으로 적절하지 않은 것은?','관계형 데이터베이스의 테이블에 대한 설명으로 적절하지 않은 것은?','','["기본키로 각 행을 유일하게 식별한다", "하나의 행은 하나의 인스턴스를 뜻한다", "행 저장 순서가 조회 순서를 보장한다", "같은 열의 값은 같은 도메인을 갖는다"]',2,'③ 행 저장 순서가 조회 순서를 보장한다','','SQLD','관계형 모델에서 테이블의 행은 순서 개념이 없는 집합이므로 저장된 순서대로 조회된다는 보장이 없고, 순서가 필요하면 ORDER BY를 써야 한다.
열은 하나의 속성으로 같은 도메인의 값을 갖고, 행은 하나의 인스턴스를 나타내며 기본키로 구분된다.
• 같은 열의 값이 같은 도메인을 갖는 것은 테이블의 기본 성질이다.
• 기본키는 각 행을 유일하게 식별하는 열 집합이다.
• 행 하나는 엔터티의 인스턴스 하나에 대응한다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(182,8,12,2,3,1,'다음 SQL 에서 네 번째로 처리되는 절은?','다음 SQL 에서 네 번째로 처리되는 절은?
SELECT 회원번호, COUNT(*) AS 대출건수
FROM 대출
WHERE 반납일 IS NULL
GROUP BY 회원번호
HAVING COUNT(*) >= 2
ORDER BY 대출건수 DESC;','','["GROUP BY 절", "HAVING 절", "SELECT 절", "WHERE 절"]',1,'② HAVING 절','','SQL, COUNT, GROUP, HAVING, ORDER','SELECT 문은 FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY 순으로 처리되므로 네 번째는 HAVING 절이다.
그래서 SELECT 절의 별칭 대출건수는 HAVING 에서 쓸 수 없고 마지막에 처리되는 ORDER BY 에서만 쓸 수 있다.
• WHERE 절은 FROM 다음 두 번째로 처리된다.
• GROUP BY 절은 세 번째로 처리된다.
• SELECT 절은 HAVING 다음 다섯 번째로 처리된다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(183,8,13,2,3,1,'진료비 테이블에 대해 다음 SQL 을 실행한 결과로 옳은 것은?','진료비 테이블에 대해 다음 SQL 을 실행한 결과로 옳은 것은?
진료비
진료번호기본료검사료
1100005000
28000(null)
3(null)3000
4120002000
59000(null)
SELECT SUM(기본료 + 검사료) AS A,
SUM(기본료) + SUM(검사료) AS B,
COUNT(검사료) AS C
FROM 진료비;','','["ABC\n49000490003", "ABC\n29000290003", "ABC\n29000490005", "ABC\n29000490003"]',3,'④ ABC
29000490003','','SQL, SUM, COUNT','행 단위 덧셈은 한쪽이 NULL 이면 결과가 NULL이 되어 SUM 에서 빠지므로 A 는 두 값이 모두 있는 행의 합 15000+14000=29000이다.
B 는 열마다 NULL 을 제외하고 먼저 합한 39000+10000=49000이고, COUNT(열)은 NULL 이 아닌 3건만 센다.
• A 를 49000으로 본 것은 NULL 을 0처럼 더한 오해다.
• B 를 29000으로 본 것은 열별 집계가 NULL 을 먼저 제외한다는 점을 놓쳤다.
• C 를 5로 본 것은 COUNT(*)와 COUNT(열)을 혼동한 것이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(184,8,14,2,3,1,'예약 테이블에 대해 다음 SQL 을 실행한 결과로 옳은 것은?','예약 테이블에 대해 다음 SQL 을 실행한 결과로 옳은 것은?
예약
예약번호인원확정인원메모
144창가
23(null)(null)
3(null)(null)(null)
452유아
SELECT 예약번호,
COALESCE(확정인원, 인원, 0) AS P,
NULLIF(인원, 확정인원) AS Q,
CASE WHEN 메모 IS NULL THEN ''N'' ELSE ''Y'' END AS R
FROM 예약
ORDER BY 예약번호;','','["예약번호PQR\n14(null)Y\n233N\n30(null)N\n425Y", "예약번호PQR\n14(null)Y\n23(null)N\n30(null)N\n425Y", "예약번호PQR\n14(null)Y\n233N\n30(null)N\n455Y", "예약번호PQR\n144Y\n233N\n30(null)N\n425Y"]',0,'① 예약번호PQR
14(null)Y
233N
30(null)N
425Y','','SQL, COALESCE, NULLIF, CASE, WHEN','COALESCE는 왼쪽부터 처음 만나는 NULL 아닌 값을 돌려주어 예약번호 4 행은 확정인원 2, 두 값이 모두 NULL 인 예약번호 3 행은 0이 된다.
NULLIF(a, b)는 두 값이 같을 때만 NULL 이고 다르면 a 를 돌려주므로 4와 4가 같은 첫 행만 NULL, 확정인원이 NULL 인 둘째 행은 3이다.
• 첫 행의 Q 를 4로 본 것은 같을 때 NULL 이 된다는 규칙을 뒤집은 것이다.
• 둘째 행의 Q 를 NULL 로 본 것은 NULL 과의 비교를 같음으로 오해한 것이다.
• 마지막 행의 P 를 5로 본 것은 COALESCE 인자 순서를 놓친 것이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(185,8,15,2,3,1,'Oracle 기준으로, 대출일로부터 14일 뒤의 반납예정일을 다음 결과처럼 ''YYYY-MM-DD'' 형식 문자열로 출력하려 …','Oracle 기준으로, 대출일로부터 14일 뒤의 반납예정일을 다음 결과처럼 ''YYYY-MM-DD'' 형식 문자열로 출력하려 한다. ( ㉠ )에 들어갈 식으로 옳은 것은?
대출
대출번호회원번호대출일
1112026-03-02
2122026-03-20
3112026-04-25
SELECT 대출번호,
( ㉠ ) AS 반납예정일
FROM 대출
ORDER BY 대출번호;대출번호반납예정일
12026-03-16
22026-04-03
32026-05-09','','["ADD_MONTHS(대출일, 14)", "TO_CHAR(대출일, ''YYYY-MM'') || ''-14''", "TO_CHAR(대출일 + 14, ''YYYY-MM-DD'')", "TO_NUMBER(대출일) + 14"]',2,'③ TO_CHAR(대출일 + 14, ''YYYY-MM-DD'')','','Oracle, YYYY-MM-DD, ORDER','Oracle 에서 DATE + 숫자는 그 일수만큼 더한 날짜이므로 대출일 + 14 로 14일 뒤를 구한 다음 TO_CHAR로 ''YYYY-MM-DD'' 문자열을 만든다.
3월 20일은 4월 3일, 4월 25일은 5월 9일처럼 월이 바뀌는 경우도 날짜 연산이 자동으로 처리한다.
• ADD_MONTHS 는 일이 아니라 개월 수를 더하며 결과도 문자열이 아니다.
• 월 뒤에 ''-14''를 붙이면 대출일과 무관하게 모든 행이 14일이 된다.
• DATE 를 TO_NUMBER 로 바로 바꿀 수 없어 형변환 오류가 난다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(186,8,16,2,3,1,'Oracle 기준으로 다음 SQL 을 실행한 결과로 옳은 것은?','Oracle 기준으로 다음 SQL 을 실행한 결과로 옳은 것은?
수강
학번강좌코드등급
2026101K1A
2026102K1B
2026103K1(null)
2026104K1C
2026105K1B
SELECT 학번,
DECODE(등급, ''A'', ''우수'', ''B'', ''보통'', ''미흡'') AS 평가
FROM 수강
ORDER BY 학번;','','["학번평가\n2026101우수\n2026102보통\n2026103미흡\n2026104미흡\n2026105보통", "학번평가\n2026101우수\n2026102보통\n2026103(null)\n2026104(null)\n2026105보통", "학번평가\n2026101우수\n2026102보통\n2026103미흡\n2026104(null)\n2026105보통", "학번평가\n2026101우수\n2026102보통\n2026103(null)\n2026104미흡\n2026105보통"]',0,'① 학번평가
2026101우수
2026102보통
2026103미흡
2026104미흡
2026105보통','','Oracle, SQL, DECODE, ORDER','DECODE는 등급을 검색값과 차례로 비교해 일치하는 결과를 돌려주고, 어느 것과도 일치하지 않으면 마지막 기본값 ''미흡''을 돌려준다.
등급이 C 인 행과 NULL 인 행은 ''A''·''B'' 어느 쪽과도 일치하지 않으므로 둘 다 ''미흡''이 된다.
• NULL 행만 NULL 로 둔 것은 기본값이 NULL 에도 적용된다는 점을 놓쳤다.
• C 행만 NULL 로 둔 것은 기본값을 NULL 전용으로 오해했다.
• 두 행 모두 NULL 로 둔 것은 기본값 인자를 무시했다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(187,8,17,2,3,1,'WHERE 절 조건에 대한 설명으로 적절하지 않은 것은?','WHERE 절 조건에 대한 설명으로 적절하지 않은 것은?','','["= 비교에서 % 는 일반 문자로 본다", "ESCAPE 로 % 문자 자체를 찾을 수 있다", "IS NOT NULL 은 값이 있는 행을 찾는다", "NOT BETWEEN 은 양 끝값을 포함한다"]',3,'④ NOT BETWEEN 은 양 끝값을 포함한다','','SQLD','NOT BETWEEN a AND b는 BETWEEN 의 부정이므로 a 미만이거나 b 초과인 행만 찾고, 양 끝값 a·b 는 결과에서 빠진다.
와일드카드 % 와 _ 는 LIKE 에서만 패턴으로 해석되며, 그 문자 자체를 찾을 때는 ESCAPE 로 지정한 문자를 앞에 붙인다.
• LIKE ''%10\%%'' ESCAPE ''\'' 처럼 쓰면 % 기호 자체를 검색한다.
• IS NOT NULL 은 NULL 이 아닌, 값이 들어 있는 행을 고른다.
• = 연산자는 패턴 비교가 아니어서 % 를 글자 그대로 비교한다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(188,8,18,2,3,1,'[회원] 테이블에 다음 SQL 을 실행했을 때 조회되는 결과는?','[회원] 테이블에 다음 SQL 을 실행했을 때 조회되는 결과는?
[회원]
회원번호등급포인트
1VIP300
2일반450
3(null)200
4일반(null)
5(null)800
6VIP100
7일반500
8(null)(null)
SELECT 회원번호, 등급
FROM 회원
WHERE COALESCE(등급, ''일반'') <> ''VIP''
AND 포인트 < 500
ORDER BY 회원번호;','','["회원번호등급\n2일반\n3(null)", "회원번호등급\n2일반\n3일반", "회원번호등급\n2일반\n3(null)\n4일반\n8(null)", "회원번호등급\n2일반"]',0,'① 회원번호등급
2일반
3(null)','','SQL, COALESCE, VIP, ORDER','등급이 NULL 인 행은 COALESCE 로 ''일반''이 되어 첫 조건이 참이지만, 포인트가 NULL 이면 UNKNOWN 이라 AND 결과가 참이 되지 않아 회원 2·3 만 남는다.
회원 4·8 은 포인트 비교가 UNKNOWN 이라 빠지고 회원 5·7 은 포인트가 500 이상이며, SELECT 의 등급은 바꾸지 않았으므로 회원 3 의 등급은 NULL 그대로 출력된다.
• 회원 3 의 등급을 ''일반''으로 보인 표는 WHERE 의 COALESCE 가 출력값까지 바꾼다고 본 것이다.
• 회원 2 만 남긴 표는 등급 NULL 행을 COALESCE 없이 비교한 결과다.
• 회원 4·8 까지 넣은 표는 NULL 과의 비교를 참으로 계산한 것이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(189,8,19,2,3,1,'대출 테이블에 대해 다음 SQL 을 실행한 결과로 옳은 것은?','대출 테이블에 대해 다음 SQL 을 실행한 결과로 옳은 것은?
대출
대출번호회원번호연체일반납일
11102026-03-10
212352026-03-20
31310(null)
411(null)(null)
51425(null)
SELECT COUNT(*) AS CNT, SUM(연체일) AS S, MAX(연체일) AS M
FROM 대출
WHERE 반납일 IS NULL
AND 연체일 > 30;','','["CNTSM\n000", "CNTSM\n13535", "CNTSM\n0(null)(null)", "CNTSM"]',2,'③ CNTSM
0(null)(null)','','SQL, COUNT, CNT, SUM, MAX','GROUP BY 가 없는 집계 쿼리는 조건을 만족하는 행이 없어도 항상 한 행을 돌려주며, 이때 COUNT(*)는 0, SUM·MAX 는 NULL이다.
반납일이 NULL 인 대출은 연체일이 10, NULL, 25뿐이라 30 초과가 없고, 연체일 35인 대출은 이미 반납되어 WHERE 에서 제외된다.
• 결과 행이 없다고 본 것은 GROUP BY 가 있을 때의 동작과 혼동한 것이다.
• SUM·MAX 를 0으로 본 것은 빈 집합의 집계가 NULL 이라는 점을 놓쳤다.
• 연체일 35인 행을 센 것은 반납일 조건을 빠뜨린 것이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(190,8,20,2,3,1,'수강(학번, 강좌코드, 점수) 테이블에 대해 다음 SQL 을 실행할 때 오류가 발생하는 것을 모두 고른 것은?','수강(학번, 강좌코드, 점수) 테이블에 대해 다음 SQL 을 실행할 때 오류가 발생하는 것을 모두 고른 것은?
㉠ SELECT 강좌코드, AVG(점수) FROM 수강
GROUP BY 강좌코드 HAVING AVG(점수) >= 80;
㉡ SELECT 강좌코드, COUNT(*) FROM 수강
WHERE COUNT(*) >= 2 GROUP BY 강좌코드;
㉢ SELECT 강좌코드 FROM 수강 WHERE 점수 >= 60
GROUP BY 강좌코드 HAVING COUNT(*) >= 2;
㉣ SELECT 학번, MAX(점수) FROM 수강
GROUP BY 강좌코드;','','["㉡", "㉡, ㉣", "㉢, ㉣", "㉠, ㉡"]',1,'② ㉡, ㉣','','SQL, AVG, GROUP, HAVING, COUNT','WHERE 절은 그룹이 만들어지기 전에 행 단위로 처리되므로 집계 함수를 WHERE 에 쓸 수 없어 ㉡은 오류이며, 집계 조건은 HAVING 에 써야 한다.
㉣은 GROUP BY 에 없는 학번을 집계 없이 SELECT 해 그룹당 한 값을 정할 수 없으므로 오류가 난다.
• ㉠은 집계 조건을 HAVING 에 둔 올바른 구문이다.
• ㉢은 행 조건은 WHERE, 그룹 조건은 HAVING 에 둔 정상 구문이다.
• ㉡만 고르면 GROUP BY 열 규칙을 어긴 ㉣을 놓친다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(191,8,21,2,3,1,'예약 테이블에 대해 다음 SQL 을 실행했을 때 결과 행 수는?','예약 테이블에 대해 다음 SQL 을 실행했을 때 결과 행 수는?
예약
예약번호지점객실유형예약일
1강남디럭스2026-03-02
2강남디럭스2026-03-05
3강남(null)2026-03-07
4강남(null)2026-03-09
5홍대스탠다드2026-02-27
6홍대스탠다드2026-03-03
7홍대디럭스2026-03-04
8(null)디럭스2026-03-06
9홍대(null)2026-02-20
SELECT 지점, 객실유형, COUNT(*) AS 건수
FROM 예약
WHERE 예약일 >= DATE ''2026-03-01''
GROUP BY 지점, 객실유형
ORDER BY 지점, 객실유형;','','["4행", "5행", "6행", "3행"]',1,'② 5행','','SQL, COUNT, DATE, GROUP, ORDER','WHERE 로 3월 1일 이전 예약 두 건을 먼저 제외한 뒤 (지점, 객실유형) 조합으로 묶으며, GROUP BY 는 NULL 도 하나의 그룹으로 만든다.
남는 그룹은 (강남, 디럭스), (강남, NULL), (홍대, 스탠다드), (홍대, 디럭스), (NULL, 디럭스)로 5개이다.
• 4개는 NULL 그룹 하나를 빠뜨린 계산이다.
• 3개는 NULL 이 들어간 그룹을 모두 제외한 계산이다.
• 6개는 WHERE 를 무시해 (홍대, NULL) 그룹까지 센 계산이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(192,8,22,2,3,1,'NULL 값의 정렬 위치에 대한 설명으로 옳은 것은?','NULL 값의 정렬 위치에 대한 설명으로 옳은 것은?','','["DESC 정렬에서도 NULL 은 항상 마지막이다", "Oracle 오름차순은 NULL 이 맨 뒤다", "NULLS FIRST 는 DESC 에만 쓴다", "SQL Server 는 NULL 을 최댓값으로 본다"]',1,'② Oracle 오름차순은 NULL 이 맨 뒤다','','SQLD','Oracle 은 NULL 을 가장 큰 값처럼 다루어 오름차순이면 맨 뒤, 내림차순이면 맨 앞에 둔다.
SQL Server 는 반대로 NULL 을 가장 작은 값으로 보아 오름차순에서 맨 앞에 오며, Oracle 은 NULLS FIRST/LAST로 위치를 직접 정할 수 있다.
• SQL Server 는 NULL 을 최솟값으로 취급한다.
• NULLS FIRST 는 오름차순·내림차순 모두에 쓸 수 있다.
• Oracle 내림차순에서는 NULL 이 맨 앞에 온다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(193,8,23,2,4,1,'등가 조인(EQUI JOIN)에 대한 설명으로 옳은 것은?','등가 조인(EQUI JOIN)에 대한 설명으로 옳은 것은?','','["= 연산자로 두 테이블의 값을 비교한다", "BETWEEN 으로 범위를 비교한다", "PK 와 FK 사이에서만 조인할 수 있다", "조인 키가 NULL 인 행도 결과에 남는다"]',0,'① = 연산자로 두 테이블의 값을 비교한다','','EQUI, JOIN','등가 조인은 두 테이블의 조인 열을 = 연산자로 비교해 값이 같은 행끼리만 결합하는 방식이다.
NULL 은 어떤 값과도 같지 않으므로 조인 키가 NULL 인 행은 짝을 찾지 못해 결과에서 빠진다.
• 조인 키가 NULL 인 행을 남기려면 OUTER JOIN 을 써야 한다.
• 값만 비교할 수 있으면 PK·FK 관계가 없어도 조인할 수 있다.
• BETWEEN 처럼 범위로 비교하는 것은 비등가 조인이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(194,8,24,2,3,1,'다음 SQL 은 세 테이블을 조인하면서 대출과 도서 사이의 조인 조건을 빠뜨렸다. 실행 결과의 행 수는?','다음 SQL 은 세 테이블을 조인하면서 대출과 도서 사이의 조인 조건을 빠뜨렸다. 실행 결과의 행 수는?
회원
회원번호이름
1한지수
2오민재
3서가은
대출
대출번호회원번호도서번호
1011B1
1021B2
1032B3
1043B1
1059B4
도서
도서번호제목분류
B1SQL 입문IT
B2봄날소설
B3파이썬 기초IT
B4고려사역사
SELECT M.이름, B.제목
FROM 회원 M, 대출 L, 도서 B
WHERE M.회원번호 = L.회원번호
AND B.분류 = ''IT''
ORDER BY M.이름, B.제목;','','["16행", "10행", "3행", "8행"]',3,'④ 8행','','SQL, B1SQL, ORDER','세 테이블 조인에는 조인 조건이 최소 2개(N−1) 필요한데 대출–도서 조건이 빠져 도서와는 카티션 곱이 생긴다.
회원과 짝이 맞는 대출은 회원번호 9 를 뺀 4건이고, 이 4건이 IT 도서 2권과 모두 짝지어 4 × 2 = 8행이 된다.
• 3행은 대출–도서 조건까지 있을 때의 정상 조인 결과이다.
• 10행은 회원이 없는 대출까지 IT 도서 2권과 곱한 값이다.
• 16행은 분류 조건을 무시하고 도서 4권과 곱한 값이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(195,8,25,2,4,1,'다음 SQL 의 실행 결과로 옳은 것은?','다음 SQL 의 실행 결과로 옳은 것은?
강좌
강좌코드강좌명
K1SQL기초
K2모델링
K3튜닝
K4파이썬
수강
학번강좌코드상태
S1K1승인
S2K1대기
S3K1승인
S1K2대기
S4K3승인
S2K3취소
SELECT C.강좌코드, COUNT(E.학번) AS 인원
FROM 강좌 C
LEFT OUTER JOIN 수강 E
ON C.강좌코드 = E.강좌코드
AND E.상태 = ''승인''
GROUP BY C.강좌코드
ORDER BY C.강좌코드;','','["강좌코드인원\nK12\nK20\nK31\nK40", "강좌코드인원\nK13\nK21\nK32\nK40", "강좌코드인원\nK12\nK21\nK31\nK41", "강좌코드인원\nK12\nK31"]',0,'① 강좌코드인원
K12
K20
K31
K40','','SQL, COUNT, LEFT, OUTER, JOIN','LEFT OUTER JOIN 에서 ON 절에 둔 상태 조건은 조인할 수강 행만 거를 뿐 왼쪽 강좌 행은 모두 남기므로 K2·K4 도 결과에 나타난다.
K2·K4 는 짝이 없어 수강 열이 NULL 이 되고, COUNT(E.학번)은 NULL 을 세지 않아 인원이 0이다.
• K1·K3 만 남은 표는 상태 조건을 WHERE 에 둔 결과이다.
• K2·K4 가 1인 표는 COUNT(*)로 NULL 행까지 센 결과이다.
• K1 이 3인 표는 승인 조건 없이 모든 수강을 센 결과이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(196,8,26,2,3,1,'다음 [결과]를 얻기 위해 ( ㉠ )에 들어갈 구문으로 옳은 것은?','다음 [결과]를 얻기 위해 ( ㉠ )에 들어갈 구문으로 옳은 것은?
[강의]
강의코드강의명강의실
C1자료구조A101
C2운영체제B201
C3네트워크A102
[시험]
강의코드강의실시험일
C1A1012026-06-15
C2B3012026-06-16
C3A1022026-06-17
C4A1012026-06-18
SELECT 강의코드, 강의명, 시험일
FROM 강의 ( ㉠ )
ORDER BY 강의코드;[결과]
강의코드강의명시험일
C1자료구조2026-06-15
C2운영체제2026-06-16
C3네트워크2026-06-17','','["JOIN 시험 USING (강의코드)", "CROSS JOIN 시험", "NATURAL JOIN 시험", "JOIN 시험 ON 강의.강의실 = 시험.강의실"]',0,'① JOIN 시험 USING (강의코드)','','C1A1012026-06-15, C2B3012026-06-16, C3A1022026-06-17, C4A1012026-06-18, ORDER','결과에 C2(시험 강의실 B301)까지 시험일과 함께 나오려면 강의코드만 조인 조건으로 써야 하므로 USING (강의코드)가 맞다.
NATURAL JOIN은 이름이 같은 강의코드·강의실 두 열을 모두 같게 비교해 강의실이 다른 C2를 버린다. USING 에 쓴 열은 하나로 합쳐져 접두어 없이 조회한다.
• NATURAL JOIN 시험: C2가 빠져 2행이 된다.
• 강의실로 ON 조인: 강의코드가 양쪽 열로 남아 모호하다는 오류가 난다.
• CROSS JOIN 시험: 조인 조건이 없고 강의코드도 모호해 오류가 난다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(197,8,27,2,3,1,'Oracle 에서 다음 SQL 을 실행한 결과로 옳은 것은?','Oracle 에서 다음 SQL 을 실행한 결과로 옳은 것은?
[도서]
도서번호제목
B1데이터베이스 입문
B2SQL 활용
B3모델링 기초
B4통계 개론
[대출]
대출번호도서번호대출일
1B12026-02-20
2B12026-03-05
3B22026-02-10
4B32026-03-02
5B32026-03-15
6B32026-03-20
SELECT B.도서번호, COUNT(L.대출번호) AS 대출건수
FROM 도서 B, 대출 L
WHERE B.도서번호 = L.도서번호(+)
AND L.대출일(+) >= DATE ''2026-03-01''
GROUP BY B.도서번호
ORDER BY B.도서번호;','','["도서번호대출건수\nB11\nB21\nB33\nB41", "도서번호대출건수\nB11\nB20\nB33\nB40", "도서번호대출건수\nB11\nB33", "도서번호대출건수\nB12\nB21\nB33\nB40"]',1,'② 도서번호대출건수
B11
B20
B33
B40','','Oracle, SQL, B2SQL, COUNT, DATE','대출일 조건에도 (+)가 붙어 있어 이 조건은 ANSI 의 LEFT OUTER JOIN … ON 안 조건과 같고, 도서 4권이 모두 남는다.
3월 이후 대출만 짝지어져 B1은 1건, B3은 3건이고 B2·B4는 NULL 확장 행이라 COUNT(열)이 0을 센다.
• B1·B3 두 행만 있는 표는 대출일 조건의 (+)를 빼 WHERE 필터가 된 경우다.
• B2·B4가 1인 표는 NULL 확장 행까지 세는 COUNT(*)의 결과다.
• B1이 2인 표는 날짜 조건을 무시하고 모든 대출을 센 경우다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(198,8,28,2,3,1,'각 의사의 평균 진료비보다 진료비가 큰 진료만 조회해 다음 [결과]를 얻으려 한다. ( ㉠ )에 들어갈 조건으로 옳은 것은…','각 의사의 평균 진료비보다 진료비가 큰 진료만 조회해 다음 [결과]를 얻으려 한다. ( ㉠ )에 들어갈 조건으로 옳은 것은?
[진료]
진료번호의사번호환자번호진료비
1D1P130000
2D1P250000
3D1P340000
4D2P120000
5D2P426000
6D3P270000
7D3P590000
SELECT A.진료번호, A.의사번호, A.진료비
FROM 진료 A
WHERE A.진료비 > (SELECT AVG(B.진료비)
FROM 진료 B
WHERE ( ㉠ ))
ORDER BY A.진료번호;[결과]
진료번호의사번호진료비
2D150000
5D226000
7D390000','','["B.진료번호 = A.진료번호", "B.환자번호 = A.환자번호", "B.의사번호 = A.의사번호", "A.의사번호 IS NOT NULL"]',2,'③ B.의사번호 = A.의사번호','','AVG, ORDER','바깥 행의 의사번호를 안쪽에서 참조해야 행마다 같은 의사의 평균이 계산되므로 B.의사번호 = A.의사번호가 맞다.
연관 서브쿼리는 메인쿼리 행마다 다시 실행되어 D1 평균 40000, D2 23000, D3 80000과 비교하고 2·5·7번만 남는다.
• 환자번호 상관: 환자별 평균과 비교해 1·6번이 나온다.
• 진료번호 상관: 자기 자신의 평균과 같아 0행이다.
• A.의사번호 IS NOT NULL: 전체 평균(약 46571)과 비교해 2·6·7번이 나온다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(199,8,29,2,4,1,'서브쿼리(Subquery)와 뷰에 대한 설명으로 옳은 것은?','서브쿼리(Subquery)와 뷰에 대한 설명으로 옳은 것은?','','["인라인 뷰는 WHERE 절에만 쓰는 서브쿼리다", "스칼라 서브쿼리는 한 행 한 열만 반환한다", "뷰를 만들면 데이터가 별도로 복제된다", "연관 서브쿼리는 메인쿼리 전 한 번 돈다"]',1,'② 스칼라 서브쿼리는 한 행 한 열만 반환한다','','Subquery','스칼라 서브쿼리는 SELECT 절 등에서 값 하나처럼 쓰이므로 한 행 한 열만 돌려줘야 하고, 여러 행이면 오류가 난다.
인라인 뷰는 FROM 절에 두어 테이블처럼 쓰는 서브쿼리이고, 뷰는 SQL 정의만 저장하는 가상 테이블이다.
• 인라인 뷰는 WHERE 절이 아니라 FROM 절에 쓰는 서브쿼리다.
• 뷰는 정의(SQL)만 저장하는 가상 테이블이라 데이터를 복제하지 않는다.
• 연관 서브쿼리는 메인쿼리 행마다 반복 실행된다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(200,8,30,2,4,1,'다음 두 SQL 의 결과 행 수를 (㉠, ㉡) 순서로 바르게 나열한 것은?','다음 두 SQL 의 결과 행 수를 (㉠, ㉡) 순서로 바르게 나열한 것은?
[직원]
직원번호이름지점코드
101김하늘S1
102이도윤S1
103박서연S2
104최민준S2
105정예린S3
[지점]
지점코드지점명관리자번호
S1강남101
S2판교103
S3분당(null)
㉠ SELECT 이름 FROM 직원
WHERE 직원번호 NOT IN (SELECT 관리자번호 FROM 지점);
㉡ SELECT 이름 FROM 직원 E
WHERE NOT EXISTS (SELECT 1 FROM 지점 J
WHERE J.관리자번호 = E.직원번호);','','["3, 3", "3, 0", "0, 3", "0, 0"]',2,'③ 0, 3','','SQL, EXISTS','㉠은 목록에 NULL이 섞여 직원번호 <> NULL이 UNKNOWN이 되므로 어떤 행도 참이 되지 않아 0행이다.
㉡의 NOT EXISTS는 짝이 되는 행의 존재만 따지고 NULL 관리자번호는 어느 직원과도 같지 않아 102·104·105번 3행이 나온다.
• 둘 다 3행이라 보면 NOT IN의 NULL 비교를 놓친 것이다.
• ㉠ 3행·㉡ 0행은 두 연산의 NULL 처리를 뒤바꾼 것이다.
• 둘 다 0행이라 보면 NOT EXISTS도 NULL에 막힌다고 오해한 것이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(201,8,31,2,3,1,'다음 두 테이블에 집합 연산자를 적용한 결과 행 수로 옳은 것은? (각 연산은 SELECT 과목 FROM 상반기수강 ○ S…','다음 두 테이블에 집합 연산자를 적용한 결과 행 수로 옳은 것은? (각 연산은 SELECT 과목 FROM 상반기수강 ○ SELECT 과목 FROM 하반기수강 형태)
[상반기수강]
과목
DB
DB
통계
파이썬
(null)
[하반기수강]
과목
통계
(null)
자바','','["UNION: 4행", "UNION ALL: 7행", "EXCEPT: 3행", "INTERSECT: 2행"]',3,'④ INTERSECT: 2행','','SQLD','집합 연산자는 중복을 비교할 때 NULL끼리 같은 값으로 보므로 INTERSECT 결과는 통계와 NULL, 2행이다.
UNION·INTERSECT·EXCEPT(MINUS)는 중복을 제거하고 UNION ALL만 모든 행을 그대로 이어 붙인다.
• UNION은 DB·통계·파이썬·NULL·자바로 5행이다.
• EXCEPT는 DB 중복이 제거돼 DB·파이썬 2행이다.
• UNION ALL은 NULL 행도 포함해 5+3=8행이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(202,8,32,2,4,1,'다음 SQL 의 실행 결과로 옳은 것은?','다음 SQL 의 실행 결과로 옳은 것은?
[정회원]
회원번호이름등급
1한지우A
2서준호B
3윤채원A
[준회원]
회원번호이름등급
11서준호B
12강다은C
13윤채원B
SELECT 이름 AS 성명, 등급 FROM 정회원
UNION
SELECT 이름, 등급 FROM 준회원
ORDER BY 성명, 등급;','','["성명등급\n강다은C\n서준호B\n서준호B\n윤채원A\n윤채원B\n한지우A", "성명등급\n강다은C\n서준호B\n윤채원A\n윤채원B\n한지우A", "성명등급\n한지우A\n서준호B\n윤채원A\n강다은C\n윤채원B", "성명등급\n강다은C\n서준호B\n윤채원A\n한지우A"]',1,'② 성명등급
강다은C
서준호B
윤채원A
윤채원B
한지우A','','SQL, UNION, ORDER','UNION은 이름과 등급이 모두 같은 행만 하나로 합치므로 서준호 B는 한 번, 등급이 다른 윤채원은 두 행으로 남아 5행이다.
결과 열 이름은 첫 SELECT의 별칭 성명을 따르고, 맨 끝 ORDER BY는 합쳐진 전체 결과를 정렬한다.
• 윤채원이 한 행인 표는 이름만으로 중복을 판단한 경우다.
• 정렬되지 않은 표는 ORDER BY가 마지막 SELECT에만 적용된다고 본 것이다.
• 서준호 B가 두 번인 표는 UNION ALL의 결과다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(203,8,33,2,5,1,'다음 SQL 결과에서 채널이 NULL 이고 결제수단이 ''카드''인 행의 합계는?','다음 SQL 결과에서 채널이 NULL 이고 결제수단이 ''카드''인 행의 합계는?
[주문]
주문번호채널결제수단금액
1앱카드100
2앱현금40
3웹카드70
4웹카드30
5매장현금50
6매장카드(null)
SELECT 채널, 결제수단, SUM(금액) AS 합계
FROM 주문
GROUP BY CUBE(채널, 결제수단)
ORDER BY 채널, 결제수단;','','["100", "140", "200", "290"]',2,'③ 200','','SQL, SUM, GROUP, CUBE, ORDER','CUBE(채널, 결제수단)는 채널별 소계뿐 아니라 채널을 NULL 로 둔 결제수단별 소계도 만들므로, 카드 소계는 100+70+30=200 이다.
매장의 카드 주문은 금액이 NULL 이라 SUM 에서 제외되며, 채널과 결제수단이 모두 NULL 인 총계 행은 290 이다.
• 140 은 결제수단이 NULL 인 앱 채널 소계와 혼동한 값이다.
• 290 은 두 열이 모두 NULL 인 총계 행의 값이다.
• 100 은 앱 채널의 카드 상세 행 값이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(204,8,34,2,5,1,'다음 [결과]를 얻기 위해 ( ㉠ )에 들어갈 구문으로 옳은 것은?','다음 [결과]를 얻기 위해 ( ㉠ )에 들어갈 구문으로 옳은 것은?
[학생]
학번학과학년
1경영1
2경영2
3컴공1
4컴공1
5컴공3
6통계2
SELECT 학과, 학년, GROUPING(학과) AS G, COUNT(*) AS 인원
FROM 학생
GROUP BY ( ㉠ )
ORDER BY 3, 1, 2;[결과]
학과학년G인원
경영(null)02
컴공(null)03
통계(null)01
(null)113
(null)212
(null)311
(null)(null)16','','["GROUPING SETS (학과, 학년, ())", "학과, 학년", "CUBE (학과, 학년)", "ROLLUP (학과, 학년)"]',0,'① GROUPING SETS (학과, 학년, ())','','GROUPING, COUNT, GROUP, ORDER','결과에 학과별 소계, 학년별 소계, 총계만 있고 학과·학년 상세 행이 없으므로 GROUPING SETS (학과, 학년, ())가 맞다.
GROUPING(학과)는 학과가 집계로 생긴 NULL일 때 1이어서 학년 소계와 총계 행에서 1, 학과 소계 행에서 0이다.
• ROLLUP은 학과·학년 상세 행이 생기고 학년별 소계가 없다.
• CUBE는 원하는 소계 외에 상세 행까지 만든다.
• 일반 GROUP BY 학과, 학년은 상세 행만 만들고 소계가 없다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(205,8,35,2,5,1,'다음 SQL 의 실행 결과로 옳은 것은? (오름차순 정렬에서 NULL 은 마지막)','다음 SQL 의 실행 결과로 옳은 것은? (오름차순 정렬에서 NULL 은 마지막)
[진료실적]
월진료과건수
3내과10
3외과20
4내과30
SELECT 월, 진료과, SUM(건수) AS 합계
FROM 진료실적
GROUP BY ROLLUP(월, 진료과)
ORDER BY 월, 진료과;','','["월진료과합계\n3내과10\n3외과20\n3(null)30\n4내과30\n4(null)30", "월진료과합계\n3내과10\n3외과20\n3(null)30\n4내과30\n4(null)30\n(null)내과40\n(null)외과20\n(null)(null)60", "월진료과합계\n3내과10\n3외과20\n4내과30\n(null)내과40\n(null)외과20\n(null)(null)60", "월진료과합계\n3내과10\n3외과20\n3(null)30\n4내과30\n4(null)30\n(null)(null)60"]',3,'④ 월진료과합계
3내과10
3외과20
3(null)30
4내과30
4(null)30
(null)(null)60','','SQL, SUM, GROUP, ROLLUP, ORDER','ROLLUP(월, 진료과)는 (월, 진료과)·(월)·() 세 단계만 만들어 월별 소계 2행과 총계 1행이 상세 3행에 더해진 6행이다.
인수 순서가 계층이 되므로 앞 열인 월 기준 소계만 생기고 진료과별 소계는 나오지 않는다.
• 진료과 소계가 있고 월 소계가 없는 표는 인수 순서를 뒤집은 ROLLUP(진료과, 월)의 결과다.
• 총계가 없는 표는 마지막 () 단계를 빠뜨린 것이다.
• 양쪽 소계가 다 있는 8행 표는 CUBE의 결과다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(206,8,36,2,5,1,'다음 SQL 의 실행 결과로 옳은 것은?','다음 SQL 의 실행 결과로 옳은 것은?
[배송]
기사배송일건수
K12026-04-015
K12026-04-023
K12026-04-034
K22026-04-016
K22026-04-022
SELECT 기사, 배송일, 건수,
SUM(건수) OVER (PARTITION BY 기사
ORDER BY 배송일) AS 누적
FROM 배송
ORDER BY 기사, 배송일;','','["기사배송일건수누적\nK12026-04-0155\nK12026-04-0238\nK12026-04-03412\nK22026-04-01618\nK22026-04-02220", "기사배송일건수누적\nK12026-04-01512\nK12026-04-02312\nK12026-04-03412\nK22026-04-0168\nK22026-04-0228", "기사배송일건수누적\nK12026-04-0155\nK12026-04-0238\nK12026-04-03412\nK22026-04-0166\nK22026-04-0228", "기사배송일건수누적\nK12026-04-01512\nK12026-04-0237\nK12026-04-0344\nK22026-04-0168\nK22026-04-0222"]',2,'③ 기사배송일건수누적
K12026-04-0155
K12026-04-0238
K12026-04-03412
K22026-04-0166
K22026-04-0228','','SQL, K12026-04-015, K12026-04-023, K12026-04-034, K22026-04-016','PARTITION BY 기사로 기사마다 따로, ORDER BY 배송일 순으로 처음부터 현재 행까지 더하는 누적 합이라 K1은 5·8·12, K2는 6·8이다.
ORDER BY가 있으면 기본 프레임이 파티션 처음부터 현재 행까지여서 파티션이 바뀌는 K2 첫 행에서 다시 시작한다.
• 18·20으로 이어지는 표는 PARTITION BY를 무시하고 전체를 누적한 것이다.
• 12·8이 반복되는 표는 ORDER BY 없는 파티션 전체 합이다.
• 12·7·4로 줄어드는 표는 배송일 역순으로 누적한 것이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(207,8,37,2,5,1,'객실마다 가장 늦은 예약일의 금액을 모든 행에 붙여 다음 [결과]를 얻으려 한다. ( ㉠ )에 들어갈 식으로 옳은 것은?','객실마다 가장 늦은 예약일의 금액을 모든 행에 붙여 다음 [결과]를 얻으려 한다. ( ㉠ )에 들어갈 식으로 옳은 것은?
[예약]
예약번호객실예약일금액
1R12026-05-01120
2R12026-05-03150
3R12026-05-07130
4R22026-05-02200
5R22026-05-06180
SELECT 예약번호, 객실, 금액, ( ㉠ ) AS 마지막금액
FROM 예약
ORDER BY 예약번호;[결과]
예약번호객실금액마지막금액
1R1120130
2R1150130
3R1130130
4R2200180
5R2180180
[후보]
(가) LEAD(금액) OVER (PARTITION BY 객실 ORDER BY 예약일)
(나) LAST_VALUE(금액) OVER (PARTITION BY 객실 ORDER BY 예약일)
(다) LAST_VALUE(금액) OVER (PARTITION BY 객실 ORDER BY 예약일
ROWS BETWEEN CURRENT ROW AND 1 FOLLOWING)
(라) FIRST_VALUE(금액) OVER (PARTITION BY 객실 ORDER BY 예약일 DESC)','','["(다)", "(가)", "(나)", "(라)"]',3,'④ (라)','','ORDER, LEAD, OVER, PARTITION, LAST_VALUE','예약일 내림차순 파티션의 첫 값이 곧 가장 늦은 예약 금액이므로 FIRST_VALUE … ORDER BY 예약일 DESC가 R1 모든 행에 130, R2 모든 행에 180을 붙인다.
ORDER BY만 둔 윈도우의 기본 프레임은 현재 행까지라서 LAST_VALUE를 그대로 쓰면 자기 금액이 나온다.
• LEAD는 다음 예약 금액을 돌려주고 마지막 행은 NULL이다.
• 기본 프레임의 LAST_VALUE는 현재 행 금액과 같다.
• 1 FOLLOWING까지인 프레임은 다음 행 금액이라 예약번호 1·4가 150·180이 된다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(208,8,38,2,5,1,'다음 SQL 의 실행 결과로 옳은 것은?','다음 SQL 의 실행 결과로 옳은 것은?
[강의평가]
강의평점
SQL기초95
데이터분석88
모델링88
파이썬80
통계72
SELECT 강의, 평점,
NTILE(2) OVER (ORDER BY 평점 DESC, 강의) AS 조,
PERCENT_RANK() OVER (ORDER BY 평점 DESC) AS 백분위
FROM 강의평가
ORDER BY 평점 DESC, 강의;','','["강의평점조백분위\nSQL기초9510\n데이터분석8810.25\n모델링8810.25\n파이썬8020.75\n통계7221", "강의평점조백분위\nSQL기초9510\n데이터분석8810.25\n모델링8810.25\n파이썬8020.5\n통계7220.75", "강의평점조백분위\nSQL기초9510\n데이터분석8810.25\n모델링8820.25\n파이썬8020.75\n통계7221", "강의평점조백분위\nSQL기초9510.2\n데이터분석8810.6\n모델링8810.6\n파이썬8020.8\n통계7221"]',0,'① 강의평점조백분위
SQL기초9510
데이터분석8810.25
모델링8810.25
파이썬8020.75
통계7221','','SQL, NTILE, OVER, ORDER, DESC','5행을 NTILE(2)로 나누면 나머지 1행이 앞 조에 붙어 3행·2행이 되고, PERCENT_RANK는 (RANK−1)/(5−1)이라 0·0.25·0.25·0.75·1이다.
평점 88 동점 두 강의는 RANK가 모두 2이고 다음 파이썬은 RANK 4라서 0.75가 된다.
• 조가 1·1·2·2·2인 표는 나머지를 뒤 조에 준 것이다.
• 0.5·0.75로 끝나는 표는 DENSE_RANK처럼 순위를 건너뛰지 않은 경우다.
• 0.2·0.6으로 시작하는 표는 CUME_DIST의 값이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(209,8,39,2,5,1,'다음 세 SQL 의 결과 행 수를 (㉠, ㉡, ㉢) 순서로 바르게 나열한 것은?','다음 세 SQL 의 결과 행 수를 (㉠, ㉡, ㉢) 순서로 바르게 나열한 것은?
[게시글]
글번호게시판작성자
1공지관리자
2공지관리자
3자유민서
4자유도현
5자유민서
6질문하린
7질문도현
8(null)하린
㉠ SELECT 게시판, COUNT(*) FROM 게시글 GROUP BY 게시판;
㉡ SELECT 게시판, COUNT(*) OVER (PARTITION BY 게시판)
FROM 게시글;
㉢ SELECT DISTINCT 게시판,
COUNT(*) OVER (PARTITION BY 게시판)
FROM 게시글;','','["4, 4, 4", "4, 8, 8", "3, 8, 3", "4, 8, 4"]',3,'④ 4, 8, 4','','SQL, COUNT, GROUP, OVER, PARTITION','GROUP BY는 그룹당 한 행으로 줄이지만 윈도우 함수는 원래 행을 그대로 두고 값만 붙이므로 ㉠ 4행, ㉡ 8행, ㉢ 4행이다.
게시판이 NULL인 글도 GROUP BY와 PARTITION BY에서 하나의 그룹이 되어 공지·자유·질문과 함께 4개로 묶이고, ㉢은 DISTINCT로 같은 행을 줄인다.
• 3으로 센 것은 NULL 게시판을 그룹에서 뺀 경우다.
• ㉡을 4행으로 본 것은 윈도우 함수가 행을 줄인다고 오해한 것이다.
• ㉢을 8행으로 본 것은 DISTINCT의 중복 제거를 놓친 것이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(210,8,40,2,6,1,'SQL Server 에서 [랭킹] 테이블에 ㉠~㉣ 을 실행할 때 오류가 발생하는 것은?','SQL Server 에서 [랭킹] 테이블에 ㉠~㉣ 을 실행할 때 오류가 발생하는 것은?
[랭킹]
선수기록
하늘95
바다88
구름88
들꽃72
별빛60
㉠ SELECT 선수, 기록 FROM 랭킹
ORDER BY 기록 DESC
OFFSET 0 ROWS FETCH NEXT 3 ROWS ONLY;
㉡ SELECT 선수, 기록 FROM 랭킹
ORDER BY 기록 DESC
FETCH NEXT 3 ROWS ONLY;
㉢ SELECT TOP (3) 선수, 기록 FROM 랭킹
ORDER BY 기록 DESC;
㉣ SELECT 선수, 기록 FROM 랭킹
ORDER BY 2 DESC
OFFSET 1 ROW FETCH FIRST 2 ROWS ONLY;','','["㉠", "㉢", "㉡", "㉣"]',2,'③ ㉡','','SQL, Server, ORDER, DESC, OFFSET','SQL Server 에서 FETCH 는 ORDER BY 뒤의 OFFSET 절에 딸린 선택 구문이라, OFFSET 없이 FETCH 만 쓰면 구문 오류가 난다.
처음부터 n 건을 가져오려면 OFFSET 0 ROWS 를 함께 적거나 TOP 을 쓴다.
• OFFSET 0 ROWS 뒤에 FETCH NEXT 를 붙인 구문은 상위 3건을 가져온다.
• TOP (3) 과 ORDER BY 를 함께 쓴 구문은 정상 실행된다.
• FIRST·NEXT 와 ROW·ROWS 는 같은 뜻이라 열 번호 정렬과 함께 써도 정상이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(211,8,41,2,5,1,'다음 SQL 의 실행 결과로 옳은 것은?','다음 SQL 의 실행 결과로 옳은 것은?
[실적]
사번지점매출
1강남500
2강남700
3강남500
4강남300
5판교400
6판교900
7판교650
SELECT 지점, 사번, 매출
FROM (SELECT 지점, 사번, 매출,
ROW_NUMBER() OVER (PARTITION BY 지점
ORDER BY 매출 DESC, 사번) AS RN
FROM 실적) T
WHERE RN <= 2
ORDER BY 지점, RN;','','["지점사번매출\n강남2700\n판교6900", "지점사번매출\n강남2700\n강남1500\n강남3500\n판교6900\n판교7650", "지점사번매출\n강남4300\n강남1500\n판교5400\n판교7650", "지점사번매출\n강남2700\n강남1500\n판교6900\n판교7650"]',3,'④ 지점사번매출
강남2700
강남1500
판교6900
판교7650','','SQL, ROW_NUMBER, OVER, PARTITION, ORDER','ROW_NUMBER는 동점이어도 1, 2, 3처럼 고유 순번을 주므로 지점별로 정확히 2행씩, 강남 사번 2·1과 판교 사번 6·7이 나온다.
강남의 500 동점 두 명은 ORDER BY의 두 번째 기준인 사번 순으로 사번 1이 2위, 사번 3이 3위가 되어 사번 3은 빠진다.
• 강남 사번 3까지 나온 표는 동점을 같은 순위로 주는 RANK를 쓴 경우다.
• 매출이 낮은 사원이 나온 표는 오름차순으로 정렬한 경우다.
• 2행뿐인 표는 PARTITION BY 없이 전체 상위 2명을 뽑은 경우다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(212,8,42,2,3,1,'Oracle 계층형 질의(Hierarchical Query)에서 루트부터 현재 행까지의 경로를 구분자로 이어 문자열로 돌려…','Oracle 계층형 질의(Hierarchical Query)에서 루트부터 현재 행까지의 경로를 구분자로 이어 문자열로 돌려주는 것은?','','["SYS_CONNECT_BY_PATH", "CONNECT_BY_ISCYCLE", "CONNECT_BY_ROOT", "LISTAGG WITHIN GROUP"]',0,'① SYS_CONNECT_BY_PATH','','Oracle, Hierarchical, Query','SYS_CONNECT_BY_PATH(열, 구분자)는 루트에서 현재 행까지 거쳐 온 값을 구분자로 이어 붙인 경로 문자열을 돌려준다.
예를 들어 /본사/개발본부/데이터 처럼 계층 위치를 한 열로 보여 줄 때 쓰며 CONNECT BY 절과 함께만 쓸 수 있다.
• CONNECT_BY_ROOT는 현재 행이 속한 루트 행의 값을 돌려준다.
• CONNECT_BY_ISCYCLE은 NOCYCLE 사용 시 순환 여부를 1과 0으로 표시한다.
• LISTAGG는 그룹 안의 값을 이어 붙이는 집계 함수로 계층 경로와 무관하다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(213,8,43,2,5,1,'Oracle 에서 다음 SQL 을 실행한 결과로 옳은 것은?','Oracle 에서 다음 SQL 을 실행한 결과로 옳은 것은?
[부서]
부서코드부서명상위부서
D1본사(null)
D2영업본부D1
D3개발본부D1
D4국내영업D2
D5해외영업D2
D6백엔드D3
D7데이터D3
SELECT LEVEL, 부서명
FROM 부서
START WITH 상위부서 IS NULL
CONNECT BY PRIOR 부서코드 = 상위부서
ORDER SIBLINGS BY 부서명;','','["LEVEL부서명\n2개발본부\n3국내영업\n3데이터\n3백엔드\n1본사\n2영업본부\n3해외영업", "LEVEL부서명\n1본사\n2영업본부\n3국내영업\n3해외영업\n2개발본부\n3백엔드\n3데이터", "LEVEL부서명\n1본사\n2개발본부\n2영업본부\n3국내영업\n3데이터\n3백엔드\n3해외영업", "LEVEL부서명\n1본사\n2개발본부\n3데이터\n3백엔드\n2영업본부\n3국내영업\n3해외영업"]',3,'④ LEVEL부서명
1본사
2개발본부
3데이터
3백엔드
2영업본부
3국내영업
3해외영업','','Oracle, SQL, LEVEL, START, CONNECT','ORDER SIBLINGS BY는 부모 아래 자식이 바로 이어지는 계층 순서를 지키면서 같은 부모를 둔 형제끼리만 부서명 순으로 정렬한다.
본사 아래 개발본부가 영업본부보다 앞서고, 개발본부의 자식은 데이터·백엔드, 영업본부의 자식은 국내영업·해외영업 순으로 따라온다.
• 부서명만으로 전부 섞인 표는 일반 ORDER BY 부서명의 결과다.
• LEVEL별로 모은 표는 너비 우선 순서로 계층 전개를 오해한 것이다.
• 영업본부가 먼저인 표는 형제 정렬을 무시하고 부서코드 순으로 본 것이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(214,8,44,2,6,1,'Oracle 에서 다음 SQL 을 실행한 결과 행 수는?','Oracle 에서 다음 SQL 을 실행한 결과 행 수는?
[분기실적]
지점Q1Q2Q3
강남1020(null)
판교(null)(null)(null)
분당5(null)15
일산789
SELECT 지점, 분기, 실적
FROM 분기실적
UNPIVOT (실적 FOR 분기 IN (Q1, Q2, Q3))
ORDER BY 지점, 분기;','','["7", "12", "4", "9"]',0,'① 7','','Oracle, SQL, UNPIVOT, ORDER','UNPIVOT은 열 Q1~Q3을 행으로 펼치되 기본값이 EXCLUDE NULLS라서 실적이 NULL인 칸은 행으로 만들지 않아 2+0+2+3=7행이다.
세 분기가 모두 NULL인 판교는 결과에서 아예 사라진다.
• 4행은 원본 행 수로, 열을 행으로 펼친다는 점을 놓친 값이다.
• 9행은 판교만 빼고 나머지 NULL 칸은 남긴다고 본 값이다.
• 12행은 INCLUDE NULLS를 지정했을 때의 행 수다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(215,8,45,2,6,1,'Oracle 에서 다음 SQL 을 실행한 결과로 옳은 것은?','Oracle 에서 다음 SQL 을 실행한 결과로 옳은 것은?
[회원]
회원ID연락처
m01010-1234-5678
m0202-987-6543
m03031-55-0909
SELECT 회원ID,
REGEXP_SUBSTR(연락처, ''[0-9]+'', 1, 2) AS 중간,
REGEXP_INSTR(연락처, ''-'', 1, 2) AS 위치
FROM 회원
ORDER BY 회원ID;','','["회원ID중간위치\nm0112349\nm029877\nm03557", "회원ID중간위치\nm0112348\nm029876\nm03556", "회원ID중간위치\nm0112344\nm029873\nm03554", "회원ID중간위치\nm01109\nm0227\nm03317"]',0,'① 회원ID중간위치
m0112349
m029877
m03557','','Oracle, SQL, m01010-1234-5678, m0202-987-6543, m03031-55-0909','세 번째 인수 1은 시작 위치, 네 번째 인수 2는 두 번째 일치를 뜻하므로 숫자 묶음은 1234·987·55, 두 번째 하이픈 위치는 9·7·7이다.
REGEXP_INSTR는 문자열 첫 글자를 1로 세며, 010-1234-5678에서 두 번째 하이픈은 9번째 글자다.
• 10·2·31이 나온 표는 2를 시작 위치로 오해해 둘째 글자부터 첫 묶음을 자른 것이다.
• 8·6·6은 위치를 0부터 센 값이다.
• 4·3·4는 첫 번째 하이픈의 위치다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(216,8,46,2,3,1,'DELETE, TRUNCATE, DROP 에 대한 설명으로 옳은 것은? (Oracle 기준)','DELETE, TRUNCATE, DROP 에 대한 설명으로 옳은 것은? (Oracle 기준)','','["DROP은 WHERE로 일부 행만 지운다", "TRUNCATE 후에도 테이블 구조는 남는다", "TRUNCATE는 ROLLBACK으로 되돌린다", "DELETE는 테이블 구조까지 제거한다"]',1,'② TRUNCATE 후에도 테이블 구조는 남는다','','DELETE, TRUNCATE, DROP, Oracle','TRUNCATE는 테이블의 모든 행을 지우고 저장 공간을 정리하지만 테이블 정의(구조)는 남겨 바로 다시 입력할 수 있다.
Oracle 에서 TRUNCATE·DROP은 DDL이라 자동 커밋되어 ROLLBACK으로 되돌릴 수 없고, DELETE는 DML이라 커밋 전 되돌릴 수 있다.
• DELETE는 행만 지우고 구조는 그대로 둔다.
• DROP은 테이블 자체를 없애며 WHERE 절을 쓸 수 없다.
• TRUNCATE는 실행과 동시에 커밋돼 롤백 대상이 아니다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(217,8,47,2,3,1,'Oracle 의 한 세션에서 다음 문장을 차례로 실행했을 때 마지막 SELECT 의 결과는?','Oracle 의 한 세션에서 다음 문장을 차례로 실행했을 때 마지막 SELECT 의 결과는?
-- 대출 테이블에는 COMMIT 된 행이 2개 있다
INSERT INTO 대출 VALUES (3, ''B2'', SYSDATE);
CREATE TABLE 대출백업 (대출번호 NUMBER);
INSERT INTO 대출 VALUES (4, ''B3'', SYSDATE);
ROLLBACK;
SELECT COUNT(*) FROM 대출;','','["4", "3", "2", "0"]',1,'② 3','','Oracle, COMMIT, INSERT, VALUES, SYSDATE','Oracle 은 DDL을 실행하면 그 앞의 트랜잭션을 암시적으로 COMMIT하므로 대출번호 3 INSERT는 CREATE TABLE 시점에 확정된다.
그 뒤 대출번호 4 INSERT만 새 트랜잭션에 남아 ROLLBACK으로 취소되어 행 수는 3이다.
• 2는 DDL의 자동 커밋을 모르고 두 INSERT가 모두 취소된다고 본 값이다.
• 4는 ROLLBACK이 아무것도 되돌리지 못한다고 본 값이다.
• 0은 ROLLBACK이 이미 커밋된 행까지 지운다고 오해한 값이다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(218,8,48,2,3,1,'Oracle 에서 행 3개가 들어 있는 다음 [도서] 테이블에 실행했을 때 오류가 발생하는 문장은?','Oracle 에서 행 3개가 들어 있는 다음 [도서] 테이블에 실행했을 때 오류가 발생하는 문장은?
[도서] 제목 VARCHAR2(50)
도서번호제목저자쪽수
B1데이터베이스 입문오세린320
B2SQL 활용문태오280
B3모델링 기초오세린(null)','','["ALTER TABLE 도서 MODIFY (제목 VARCHAR2(80))", "ALTER TABLE 도서 DROP COLUMN 쪽수", "ALTER TABLE 도서 ADD (분류 CHAR(2) NOT NULL)", "ALTER TABLE 도서 RENAME COLUMN 저자 TO 지은이"]',2,'③ ALTER TABLE 도서 ADD (분류 CHAR(2) NOT NULL)','','Oracle, VARCHAR2, B2SQL','이미 행이 있는 테이블에 DEFAULT 없이 NOT NULL 열을 추가하면 기존 행의 새 열이 NULL이 되어 제약을 어기므로 오류가 난다.
이때는 DEFAULT 값을 함께 주거나 NULL 허용으로 추가한 뒤 값을 채우고 제약을 건다.
• 열 길이를 늘리는 MODIFY는 기존 데이터와 충돌하지 않는다.
• RENAME COLUMN은 열 이름만 바꾸는 정상 구문이다.
• DROP COLUMN은 NULL이 섞인 열도 문제없이 삭제한다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(219,8,49,2,3,1,'다음 문장을 실행한 뒤 [진료] 테이블의 (전체 행 수, 환자번호가 NULL 인 행 수)로 옳은 것은?','다음 문장을 실행한 뒤 [진료] 테이블의 (전체 행 수, 환자번호가 NULL 인 행 수)로 옳은 것은?
CREATE TABLE 환자 (환자번호 INT PRIMARY KEY, 이름 VARCHAR(10));
CREATE TABLE 진료 (
진료번호 INT PRIMARY KEY,
환자번호 INT REFERENCES 환자(환자번호)
ON DELETE SET NULL,
진료과 VARCHAR(10));
-- 환자: 1, 2, 3 / 진료(진료번호, 환자번호): (1,1) (2,2) (3,2) (4,3) (5,NULL)
DELETE FROM 환자 WHERE 환자번호 = 2;','','["5, 1", "3, 1", "5, 2", "5, 3"]',3,'④ 5, 3','','CREATE, TABLE, INT, PRIMARY, KEY','ON DELETE SET NULL은 부모 행이 지워질 때 참조하던 자식 행을 지우지 않고 외래키 값만 NULL로 바꾸므로 진료는 5행 그대로다.
환자 2를 참조하던 진료번호 2·3이 NULL이 되고 원래 NULL이던 진료번호 5까지 더해 NULL 3행이다.
• NULL 2행은 원래 NULL이던 진료번호 5를 빠뜨린 값이다.
• 3행·NULL 1행은 자식까지 지우는 ON DELETE CASCADE의 결과다.
• 5행·NULL 1행은 아무 변화가 없는 경우로, RESTRICT라면 DELETE 자체가 오류다.','모두CBT SQLD 기출유형 (exam=111927)','');
INSERT INTO "questions" VALUES(220,8,50,2,3,1,'DCL 에서 사용하는 롤(ROLE)에 대한 설명으로 옳은 것은?','DCL 에서 사용하는 롤(ROLE)에 대한 설명으로 옳은 것은?','','["롤은 다른 롤에게 부여할 수 없다", "롤을 회수해도 그 권한은 남는다", "시스템 권한은 롤에 담을 수 없다", "여러 권한을 묶어 한 번에 부여한다"]',3,'④ 여러 권한을 묶어 한 번에 부여한다','','DCL, ROLE','롤(ROLE)은 여러 권한을 하나로 묶은 이름으로, GRANT 롤 TO 사용자 한 번으로 묶인 권한을 모두 줄 수 있어 권한 관리가 쉬워진다.
롤에는 CREATE SESSION 같은 시스템 권한과 객체 권한을 모두 담을 수 있다.
• CONNECT·RESOURCE 롤처럼 시스템 권한을 담는 것이 일반적이다.
• 롤은 다른 롤에 부여해 계층적으로 묶을 수 있다.
• 롤을 REVOKE하면 그 롤로 받은 권한도 함께 사라진다.','모두CBT SQLD 기출유형 (exam=111927)','');
DELETE FROM "sqlite_sequence";
INSERT INTO "sqlite_sequence" VALUES('questions',220);
COMMIT;
