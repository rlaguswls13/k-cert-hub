#!/usr/bin/env python3
"""
Builds data/national_certs.json representing the 4-level National Certification taxonomy:
  Lv.0: 국가 자격증 (Q-Net + 위탁 국가기술자격)
  Lv.1: 국가자격증 구분 (기술사, 기능장, 기사, 산업기사, 기능사)
  Lv.2: 국가자격증 구분 종목 (26개 직무분야 기반 실존 국가기술자격 대표 목록)
  Lv.3: 시험 종목 구분 (필기 / 실기 / 면접 + 기존 K-Cert Hub Live RDB 연동)
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_PATH = ROOT / "data" / "national_certs.json"
MANIFEST_PATH = ROOT / "data" / "national_banks" / "manifest.json"
QNET_SEARCH_URL = "https://www.q-net.or.kr/crf005.do?id=crf00501&gSite=Q&gId="

def qnet_item_url(jmcd: str) -> str:
    if jmcd:
        return f"https://www.q-net.or.kr/crf005.do?id=crf00503&jmCd={jmcd}&gSite=Q&gId="
    return QNET_SEARCH_URL

OCCUPATIONAL_FIELDS = [
    {"code": "01", "name": "사업관리", "note": "품질경영·포장 분야 기술사·기사·산업기사 시행"},
    {"code": "02", "name": "경영·회계·사무", "note": "사무자동화산업기사 및 서비스분야(사회조사분석사·전산회계운용사·컨벤션기획사 등) 운영"},
    {"code": "03", "name": "금융·보험", "note": "주로 국가전문·민간자격 중심 분야 (5대 기술등급은 타 직무 연계)"},
    {"code": "04", "name": "교육·자연과학·사회과학", "note": "생물공학·기상 분야 기술사·기사 시행 (직업상담사·임상심리사는 서비스분야)"},
    {"code": "05", "name": "법률·경찰·소방·교도·국방", "note": "소방 기술사·기사·산업기사 시행 (법무·경비·행정 등은 국가전문자격 연계)"},
    {"code": "06", "name": "보건·의료", "note": "의공기사·의공산업기사 시행 (간호·의료기사는 보건복지부 면허 체계)"},
    {"code": "07", "name": "사회복지·종교", "note": "사회복지사 등 국가자격(보건복지부) 중심 직무분야"},
    {"code": "08", "name": "문화·예술·디자인·방송", "note": "시각·제품디자인·컬러리스트·컴퓨터그래픽·웹디자인·멀티미디어 등 시행"},
    {"code": "09", "name": "운전·운송", "note": "철도차량·항공·건설기계(지게차·굴착기·기중기) 등 시행"},
    {"code": "10", "name": "영업·판매", "note": "유통·전자상거래·텔레마케팅 등 서비스분야 중심 직무분야"},
    {"code": "11", "name": "경비·청소", "note": "경비지도사 등 국가전문자격 및 위생·방역 분야 연계"},
    {"code": "12", "name": "이용·숙박·여행·오락·스포츠", "note": "미용장·화훼장식·조주·이용·미용 기능사 등 시행"},
    {"code": "13", "name": "음식서비스", "note": "조리기능장·제과기능장 및 한식·양식·중식·일식·제과·제빵기능사 시행"},
    {"code": "14", "name": "건설", "note": "건축·토목·실내건축·건축설비·조경·측량 전 등급 시행"},
    {"code": "15", "name": "광업자원", "note": "자원관리·화약류관리·광해방지·시추 등 시행"},
    {"code": "16", "name": "기계", "note": "일반기계·공조냉동·메카트로닉스·건설기계·자동차·용접·CNC 선반/밀링 시행"},
    {"code": "17", "name": "재료", "note": "금속재료·표면처리·주조·비파괴검사(초음파·방사선·자기·침투) 시행"},
    {"code": "18", "name": "화학", "note": "화공·위험물·화학분석·정밀화학·바이오화학제품제조 등 시행"},
    {"code": "19", "name": "섬유·의복", "note": "섬유·의류·패션디자인·패션머천다이징·양장·한복 등 시행"},
    {"code": "20", "name": "전기·전자", "note": "발송배전·건축전기·전기·전기공사·전자·반도체설계·승강기 전 등급 시행"},
    {"code": "21", "name": "정보통신", "note": "정보관리기술사·정보처리기사·정보보안기사·빅데이터분석기사·프로그래밍기능사 등 IT 핵심 분야"},
    {"code": "22", "name": "식품가공", "note": "식품·수산제조·식품가공·떡제조 등 시행"},
    {"code": "23", "name": "인쇄·목재·가구·공예", "note": "인쇄·가구제작·목공예·보석감정·귀금속가공 등 시행"},
    {"code": "24", "name": "농림어업", "note": "종자·산림·식물보호·축산·유기농업·수산양식 전 등급 시행"},
    {"code": "25", "name": "안전관리", "note": "산업안전·건설안전·화공/전기/기계안전·인간공학·가스·산업위생관리 시행"},
    {"code": "26", "name": "환경·에너지", "note": "대기·수질·폐기물·소음진동·토양환경·에너지관리·신재생에너지발전설비 시행"},
]

FIELD_MAP = {f["code"]: f["name"] for f in OCCUPATIONAL_FIELDS}

def make_stages(grade_id: str, practical_fmt: str = "", written_fmt: str = "", live_map: dict | None = None):
    live_map = live_map or {}
    if grade_id == "pe":
        w_default = "논술형 1~4교시 (교시당 100분)"
        i_default = "구술 면접평가 (15~30분 · 3인 면접위원)"
        w_live = live_map.get("written", {})
        i_live = live_map.get("interview", {})
        return [
            {
                "type": "written",
                "label": "필기",
                "format": written_fmt or w_live.get("format", w_default),
                "url": w_live.get("url", ""),
                "question_count": w_live.get("question_count", 0),
                "rdb_status": w_live.get("rdb_status", "catalog"),
            },
            {
                "type": "interview",
                "label": "면접",
                "format": practical_fmt or i_live.get("format", i_default),
                "url": i_live.get("url", ""),
                "question_count": i_live.get("question_count", 0),
                "rdb_status": i_live.get("rdb_status", "catalog"),
            },
        ]

    default_written = {
        "mc": "객관식 4지선다 60문항 (60분 · CBT)",
        "eng": "객관식 4지선다 80~100문항 (과목당 30분 · CBT)",
        "ind": "객관식 4지선다 60~80문항 (과목당 30분 · CBT)",
        "tech": "객관식 4지선다 60문항 (60분 · CBT)",
    }[grade_id]
    default_practical = {
        "mc": "필답형 · 작업형 · 복합형 실기시험",
        "eng": "필답형 · 작업형 · 복합형 실기시험",
        "ind": "필답형 · 작업형 · 복합형 실기시험",
        "tech": "작업형 · 필답형 · 복합형 실기시험",
    }[grade_id]

    w_live = live_map.get("written", {})
    p_live = live_map.get("practical", {})
    return [
        {
            "type": "written",
            "label": "필기",
            "format": written_fmt or w_live.get("format", default_written),
            "url": w_live.get("url", ""),
            "question_count": w_live.get("question_count", 0),
            "rdb_status": w_live.get("rdb_status", "catalog"),
        },
        {
            "type": "practical",
            "label": "실기",
            "format": practical_fmt or p_live.get("format", default_practical),
            "url": p_live.get("url", ""),
            "question_count": p_live.get("question_count", 0),
            "rdb_status": p_live.get("rdb_status", "catalog"),
        },
    ]

def cert(
    cid: str,
    grade_id: str,
    name: str,
    field_code: str,
    *,
    jmcd: str = "",
    alias: str = "",
    agency: str = "한국산업인력공단 (Q-Net)",
    schedule_group: str | None = None,
    written_fmt: str = "",
    practical_fmt: str = "",
    note: str = "",
    live_map: dict | None = None,
) -> dict:
    sg = schedule_group or {
        "pe": "qnet_pe",
        "mc": "qnet_mc",
        "eng": "qnet_eng",
        "ind": "qnet_ind",
        "tech": "qnet_tech",
    }[grade_id]
    stages = make_stages(grade_id, practical_fmt=practical_fmt, written_fmt=written_fmt, live_map=live_map)
    has_live = any(s["rdb_status"] == "live" for s in stages)
    return {
        "id": cid,
        "jmcd": jmcd,
        "name": name,
        "alias": alias,
        "field_code": field_code,
        "field_name": FIELD_MAP[field_code],
        "agency": agency,
        "schedule_group": sg,
        "rdb_status": "live" if has_live else "catalog",
        "qnet_url": qnet_item_url(jmcd),
        "note": note,
        "stages": stages,
    }

def build_catalog() -> dict:
    # 1. 기술사 (Professional Engineer) — 연 3회 (필기 + 면접)
    pe_items = [
        cert("itpe", "pe", "정보관리기술사", "21", jmcd="0601",
             note="2027~2030 개정기준 반영 · IT위키·Q-Net 120~140회 670+30토픽 RDB Live",
             live_map={
                 "written": {"format": "논술형 1~4교시 (교시당 100분 · 2027~2030 AI윤리/안전 강화)", "url": "./certs/itpe/index.html", "question_count": 700, "rdb_status": "live"},
                 "interview": {"format": "구술 면접평가 (15~30분 · 핵심 미니팩 3문항)", "url": "./index.html#study", "question_count": 3, "rdb_status": "mini"},
             }),
        cert("csa-pe", "pe", "컴퓨터시스템응용기술사", "21", note="정보관리기술사 2~4교시와 다수 IT 아키텍처 토픽 연계"),
        cert("ic-pe", "pe", "정보통신기술사", "21", note="네트워크·유무선 통신·전파·차세대망 기술"),
        cert("qm-pe", "pe", "품질경영기술사", "01"),
        cert("pack-pe", "pe", "포장기술사", "01"),
        cert("met-pe", "pe", "기상예보기술사", "04"),
        cert("fire-pe", "pe", "소방기술사", "05", note="화재공학·소화설비·방재 설계 최상위 자격"),
        cert("pd-pe", "pe", "제품디자인기술사", "08"),
        cert("rail-pe", "pe", "철도차량기술사", "09"),
        cert("aero-pe", "pe", "항공기관기술사", "09"),
        cert("arch-str-pe", "pe", "건축구조기술사", "14"),
        cert("arch-con-pe", "pe", "건축시공기술사", "14"),
        cert("civil-con-pe", "pe", "토목시공기술사", "14"),
        cert("survey-pe", "pe", "측량및지형공간정보기술사", "14"),
        cert("res-pe", "pe", "자원관리기술사", "15"),
        cert("exp-pe", "pe", "화약류관리기술사", "15"),
        cert("mech-pe", "pe", "기계제작기술사", "16"),
        cert("hvac-pe", "pe", "공조냉동기계기술사", "16"),
        cert("veh-pe", "pe", "차량기술사", "16"),
        cert("metal-pe", "pe", "금속재료기술사", "17"),
        cert("surface-pe", "pe", "표면처리기술사", "17"),
        cert("ndt-pe", "pe", "비파괴검사기술사", "17"),
        cert("chem-pe", "pe", "화공기술사", "18"),
        cert("tex-pe", "pe", "섬유기술사", "19"),
        cert("pwr-pe", "pe", "발송배전기술사", "20"),
        cert("elec-arch-pe", "pe", "건축전기설비기술사", "20"),
        cert("elx-pe", "pe", "전자응용기술사", "20"),
        cert("food-pe", "pe", "식품기술사", "22"),
        cert("seed-pe", "pe", "종자기술사", "24"),
        cert("forest-pe", "pe", "산림기술사", "24"),
        cert("live-pe", "pe", "축산기술사", "24"),
        cert("aqua-pe", "pe", "수산양식기술사", "24"),
        cert("safe-mech-pe", "pe", "기계안전기술사", "25"),
        cert("safe-elec-pe", "pe", "전기안전기술사", "25"),
        cert("safe-chem-pe", "pe", "화공안전기술사", "25"),
        cert("safe-con-pe", "pe", "건설안전기술사", "25"),
        cert("ergo-pe", "pe", "인간공학기술사", "25"),
        cert("gas-pe", "pe", "가스기술사", "25"),
        cert("hyg-pe", "pe", "산업위생관리기술사", "25"),
        cert("air-pe", "pe", "대기관리기술사", "26"),
        cert("water-pe", "pe", "수질관리기술사", "26"),
        cert("waste-pe", "pe", "폐기물처리기술사", "26"),
        cert("noise-pe", "pe", "소음진동기술사", "26"),
    ]

    # 2. 기능장 (Master Craftsman) — 연 2회 (필기 + 실기)
    mc_items = [
        cert("comm-mc", "mc", "통신설비기능장", "21", practical_fmt="필답형 · 작업형(통신선로·광케이블/장비 실무)"),
        cert("elec-mc", "mc", "전기기능장", "20", practical_fmt="복합형(필답형 + PLC·시퀀스 배선 작업형)"),
        cert("elx-mc", "mc", "전자기기기능장", "20", practical_fmt="복합형(필답형 + 전자회로 설계·측정 작업형)"),
        cert("beauty-mc", "mc", "미용장", "12", practical_fmt="복합형(필답형 + 헤어/미용 실기 작업형)"),
        cert("cook-mc", "mc", "조리기능장", "13", practical_fmt="복합형(필답형 + 조리 실기 작업형)"),
        cert("bakery-mc", "mc", "제과기능장", "13", practical_fmt="복합형(필답형 + 제과제빵 실기 작업형)"),
        cert("arch-mc", "mc", "건축일반시공기능장", "14", practical_fmt="필답형 · 작업형"),
        cert("pipe-mc", "mc", "배관기능장", "14", practical_fmt="복합형(필답형 + 배관 시공 작업형)"),
        cert("mach-mc", "mc", "기계가공기능장", "16", practical_fmt="복합형(필답형 + CAD/CAM 가공 작업형)"),
        cert("auto-mc", "mc", "자동차정비기능장", "16", practical_fmt="복합형(필답형 + 자동차 진단정비 작업형)"),
        cert("weld-mc", "mc", "용접기능장", "16", practical_fmt="복합형(필답형 + 용접 작업형)"),
        cert("mold-mc", "mc", "금형제작기능장", "16", practical_fmt="복합형(필답형 + 금형 설계·제작 작업형)"),
        cert("metal-mc", "mc", "금속재료기능장", "17", practical_fmt="복합형(필답형 + 열처리·조직시험 작업형)"),
        cert("surface-mc", "mc", "표면처리기능장", "17", practical_fmt="복합형(필답형 + 도금·표면처리 작업형)"),
        cert("cast-mc", "mc", "주조기능장", "17", practical_fmt="복합형(필답형 + 주조 작업형)"),
        cert("haz-mc", "mc", "위험물기능장", "18", practical_fmt="복합형(필답형 + 위험물 취급실무)"),
        cert("jewelry-mc", "mc", "귀금속가공기능장", "23", practical_fmt="작업형(귀금속 세공 실무)"),
        cert("forest-mc", "mc", "산림기능장", "24", practical_fmt="복합형(필답형 + 산림경영 실무)", note="2026.01.01 신설 종목"),
        cert("gas-mc", "mc", "가스기능장", "25", practical_fmt="복합형(필답형 + 가스 실무 작업형)"),
        cert("energy-mc", "mc", "에너지관리기능장", "26", practical_fmt="복합형(필답형 + 열설비 취급 작업형)"),
    ]

    # 3. 기사 (Engineer) — 정기 연 3회 (위탁 별도) (필기 + 실기)
    eng_items = [
        cert("eip", "eng", "정보처리기사", "21", jmcd="1320",
             note="2027.01.01~ 필기 5→4과목 80문항·120분 개편 (SW설계 통합) · 필기 CBT 8회차(684) + 실기 22회차(460) Live",
             live_map={
                 "written": {"format": "객관식 4지선다 80문항 (2027.1.1~ 4과목·120분 / 구 5과목)", "url": "./certs/eip-written/index.html", "question_count": 684, "rdb_status": "live"},
                 "practical": {"format": "필답형 20문항 (코드·SQL·이론 · 150분)", "url": "./certs/eip/index.html", "question_count": 460, "rdb_status": "live"},
             }),
        cert("comp-sys-eng", "eng", "컴퓨터시스템기사", "21",
             alias="2026 구 전자계산기조직응용+전자계산기기사 통합",
             practical_fmt="필답형 (컴퓨터구조·OS·임베디드·네트워크)",
             note="2026.01.01 전자계산기조직응용기사+전자계산기기사 통합"),
        cert("isec", "eng", "정보보안기사", "21",
             agency="한국방송통신전파진흥원 (KCA 위탁)",
             schedule_group="kca_sec",
             note="2027년 KCA 제1·2·4회 시행 · 클라우드/SASE/REST API/PQC 개정기준 반영 · 필기 170 + 실기 180 Live",
             live_map={
                 "written": {"format": "객관식 4지선다 100문항 (5과목 · 150분 · CBT)", "url": "./certs/isec-written/index.html", "question_count": 170, "rdb_status": "live"},
                 "practical": {"format": "필답형 (단답·서술·실무형 · 180분)", "url": "./certs/isec/index.html", "question_count": 180, "rdb_status": "live"},
             }),
        cert("bda", "eng", "빅데이터분석기사", "21",
             agency="한국데이터산업진흥원 (K-Data 위탁)",
             schedule_group="kdata_bda",
             note="2027년 K-Data 제14·15회 시행 · 2027~2030 개정(PCA·데이터탐색) 반영 · 필기 74 + 실기 52 Live",
             live_map={
                 "written": {"format": "객관식 4지선다 80문항 (4과목 · 120분)", "url": "./certs/bda/index.html", "question_count": 74, "rdb_status": "live"},
                 "practical": {"format": "필답형 + 작업형 제1·2·3유형 Python/R (180분)", "url": "./certs/bda/index.html#practical", "question_count": 52, "rdb_status": "live"},
             }),
        cert("ic-eng", "eng", "정보통신기사", "21", agency="한국방송통신전파진흥원 (KCA 위탁)", practical_fmt="필답형 (정보통신 네트워크·전송공학)"),
        cert("emb-eng", "eng", "임베디드기사", "21", practical_fmt="복합형(필답형 + 임베디드 시스템 실무)"),
        cert("robosw-eng", "eng", "로봇소프트웨어개발기사", "21", practical_fmt="복합형(필답형 + 로봇 SW 제어 작업형)"),
        cert("robohw-eng", "eng", "로봇하드웨어개발기사", "21", practical_fmt="복합형(필답형 + 로봇 HW 설계 작업형)"),
        cert("wireless-eng", "eng", "무선설비기사", "21", agency="한국방송통신전파진흥원 (KCA 위탁)", practical_fmt="필답형 (무선통신·안테나·RF 실무)"),
        cert("bcast-eng", "eng", "방송통신기사", "21", agency="한국방송통신전파진흥원 (KCA 위탁)", practical_fmt="필답형 (디지털 방송·전송망 실무)"),
        cert("qm-eng", "eng", "품질경영기사", "01", practical_fmt="필답형 (통계적 품질관리·실험계획법)"),
        cert("pack-eng", "eng", "포장기사", "01", practical_fmt="필답형"),
        cert("bio-eng", "eng", "생물공학기사", "04", practical_fmt="필답형"),
        cert("met-eng", "eng", "기상기후기사", "04", alias="2027 구 기상기사", practical_fmt="복합형(필답형 + 일기도·기상분석 작업형)", note="2027.01.01 기상기사 → 기상기후기사 명칭 변경"),
        cert("fire-el-eng", "eng", "소방설비기사(전기분야)", "05", practical_fmt="필답형 (소방전기회로·시퀀스·화재안전기준)"),
        cert("fire-me-eng", "eng", "소방설비기사(기계분야)", "05", practical_fmt="필답형 (소화설비 유체역학·배관설계)"),
        cert("biomed-eng", "eng", "의공기사", "06", practical_fmt="필답형 (의용전자·생체계측·의료기기 안전)"),
        cert("visual-eng", "eng", "시각디자인기사", "08", practical_fmt="작업형 (시각디자인 실무 제작)"),
        cert("prod-eng", "eng", "제품디자인기사", "08", practical_fmt="작업형 (제품 렌더링·도면 제작)"),
        cert("color-eng", "eng", "컬러리스트기사", "08", practical_fmt="작업형 (조색·색채계획 실무)"),
        cert("rail-eng", "eng", "철도차량기사", "09", practical_fmt="필답형"),
        cert("aero-eng", "eng", "항공기사", "09", practical_fmt="필답형"),
        cert("flower-eng", "eng", "화훼장식기사", "12", practical_fmt="작업형 (화훼 조형 디자인)"),
        cert("arch-eng", "eng", "건축기사", "14", practical_fmt="필답형 (건축시공·구조·적산·공정관리)"),
        cert("civil-eng", "eng", "토목기사", "14", practical_fmt="필답형 (토목시공·물량산출·공정관리)"),
        cert("int-eng", "eng", "실내건축기사", "14", practical_fmt="복합형(필답형 + 실내건축 설계 작업형)"),
        cert("archev-eng", "eng", "건축설비기사", "14", practical_fmt="필답형"),
        cert("land-eng", "eng", "조경기사", "14", practical_fmt="복합형(필답형 + 조경설계 도면 작업형)"),
        cert("survey-eng", "eng", "측량및지형공간정보기사", "14", practical_fmt="복합형(필답형 + 측량·GIS 작업형)"),
        cert("exp-eng", "eng", "화약류관리기사", "15", practical_fmt="필답형"),
        cert("genmech-eng", "eng", "일반기계기사", "16", practical_fmt="복합형(필답형 + 기계요소 CAD 설계 작업형)"),
        cert("hvac-eng", "eng", "공조냉동기계기사", "16", practical_fmt="필답형"),
        cert("meca-eng", "eng", "메카트로닉스기사", "16", practical_fmt="복합형(필답형 + PLC·공압 제어 작업형)"),
        cert("constmech-eng", "eng", "건설기계설비기사", "16", practical_fmt="복합형(필답형 + CAD 설계 작업형)"),
        cert("auto-eng", "eng", "자동차정비기사", "16", practical_fmt="복합형(필답형 + 자동차 진단정비 작업형)"),
        cert("equip-eng", "eng", "설비보전기사", "16", practical_fmt="복합형(필답형 + 설비보전 실무 작업형)"),
        cert("weld-eng", "eng", "용접기사", "16", practical_fmt="복합형(필답형 + 용접 작업형)"),
        cert("metal-eng", "eng", "금속재료기사", "17", practical_fmt="복합형(필답형 + 재료시험 작업형)"),
        cert("ut-eng", "eng", "초음파비파괴검사기사", "17", practical_fmt="복합형(필답형 + 초음파 탐상 작업형)"),
        cert("chem-eng", "eng", "화공기사", "18", practical_fmt="복합형(필답형 + 화학공학 공정실무)"),
        cert("chem-ana-eng", "eng", "화학분석기사", "18", practical_fmt="복합형(필답형 + 기기분석·적정 작업형)"),
        cert("tex-eng", "eng", "섬유기사", "19", practical_fmt="복합형"),
        cert("apparel-eng", "eng", "의류기사", "19", practical_fmt="필답형"),
        cert("elec-eng", "eng", "전기기사", "20", practical_fmt="필답형 (전력설비 설계·시퀀스·고장계산)"),
        cert("eleccon-eng", "eng", "전기공사기사", "20", practical_fmt="필답형 (견적·시퀀스·전력설비 시공)"),
        cert("elx-eng", "eng", "전자기사", "20", practical_fmt="복합형(필답형 + 전자회로 설계·측정 작업형)"),
        cert("semi-eng", "eng", "반도체설계기사", "20", practical_fmt="복합형(필답형 + 반도체 레이아웃/회로 작업형)"),
        cert("elev-eng", "eng", "승강기기사", "20", practical_fmt="복합형(필답형 + 승강기 제어·점검 작업형)"),
        cert("food-eng", "eng", "식품기사", "22", practical_fmt="복합형(필답형 + 식품분석·위생 작업형)"),
        cert("print-eng", "eng", "인쇄기사", "23", practical_fmt="필답형"),
        cert("seed-eng", "eng", "종자기사", "24", practical_fmt="복합형(필답형 + 종자감별 작업형)"),
        cert("forest-eng", "eng", "산림기사", "24", practical_fmt="복합형(필답형 + 산림조사·임목작업형)"),
        cert("plant-eng", "eng", "식물보호기사", "24", practical_fmt="복합형(필답형 + 병해충·농약 감별 작업형)"),
        cert("org-eng", "eng", "유기농업기사", "24", practical_fmt="필답형"),
        cert("indsafe-eng", "eng", "산업안전기사", "25", practical_fmt="복합형(필답형 + 안전관리 실무 작업형)"),
        cert("consafe-eng", "eng", "건설안전기사", "25", practical_fmt="복합형(필답형 + 건설안전 실무 작업형)"),
        cert("gas-eng", "eng", "가스기사", "25", practical_fmt="복합형(필답형 + 가스설비 작업형)"),
        cert("ergo-eng", "eng", "인간공학기사", "25", practical_fmt="복합형(필답형 + 인간공학 분석 작업형)"),
        cert("hyg-eng", "eng", "산업위생관리기사", "25", practical_fmt="복합형(필답형 + 작업환경측정 작업형)"),
        cert("air-eng", "eng", "대기환경기사", "26", practical_fmt="복합형(필답형 + 대기오염물질 시료채취·분석 작업형)"),
        cert("water-eng", "eng", "수질환경기사", "26", practical_fmt="복합형(필답형 + 수질오염 공정시험 작업형)"),
        cert("waste-eng", "eng", "폐기물처리기사", "26", practical_fmt="복합형(필답형 + 폐기물 공정시험 작업형)"),
        cert("noise-eng", "eng", "소음진동기사", "26", practical_fmt="복합형(필답형 + 소음진동 측정 작업형)"),
        cert("energy-eng", "eng", "에너지관리기사", "26", practical_fmt="필답형 (열역학·연소·보일러 설비 실무)"),
        cert("solar-eng", "eng", "신재생에너지발전설비기사(태양광)", "26", practical_fmt="필답형 (태양광 발전설비 설계·시공·감리)"),
    ]

    # 4. 산업기사 (Industrial Engineer) — 정기 연 3회 (위탁 별도) (필기 + 실기)
    ind_items = [
        cert("eip-ind", "ind", "정보처리산업기사", "21", jmcd="2290", practical_fmt="필답형 (프로그래밍·DB·SW구현 · 150분)"),
        cert("isec-ind", "ind", "정보보안산업기사", "21",
             agency="한국방송통신전파진흥원 (KCA 위탁)",
             schedule_group="kca_sec",
             practical_fmt="필답형 (시스템·네트워크·웹 보안 실무 · 180분)",
             note="2027년 KCA 제1·2·4회 시행 (제3회 미실시) · 신규 출제기준 적용"),
        cert("ic-ind", "ind", "정보통신산업기사", "21", agency="한국방송통신전파진흥원 (KCA 위탁)", practical_fmt="필답형"),
        cert("wireless-ind", "ind", "무선설비산업기사", "21", agency="한국방송통신전파진흥원 (KCA 위탁)", practical_fmt="복합형"),
        cert("bcast-ind", "ind", "방송통신산업기사", "21", agency="한국방송통신전파진흥원 (KCA 위탁)", practical_fmt="복합형"),
        cert("oa-ind", "ind", "사무자동화산업기사", "02", practical_fmt="작업형 (오피스 실무: 스프레드시트·DB·프레젠테이션)"),
        cert("qm-ind", "ind", "품질경영산업기사", "01", practical_fmt="필답형"),
        cert("fire-el-ind", "ind", "소방설비산업기사(전기분야)", "05", practical_fmt="필답형"),
        cert("fire-me-ind", "ind", "소방설비산업기사(기계분야)", "05", practical_fmt="필답형"),
        cert("biomed-ind", "ind", "의공산업기사", "06", practical_fmt="필답형"),
        cert("visual-ind", "ind", "시각디자인산업기사", "08", practical_fmt="작업형"),
        cert("color-ind", "ind", "컬러리스트산업기사", "08", practical_fmt="작업형"),
        cert("rail-ind", "ind", "철도차량산업기사", "09", practical_fmt="복합형"),
        cert("aero-ind", "ind", "항공산업기사", "09", practical_fmt="복합형"),
        cert("flower-ind", "ind", "화훼장식산업기사", "12", practical_fmt="작업형"),
        cert("arch-ind", "ind", "건축산업기사", "14", practical_fmt="복합형(필답형 + 건축제도 작업형)"),
        cert("civil-ind", "ind", "토목산업기사", "14", practical_fmt="필답형"),
        cert("int-ind", "ind", "실내건축산업기사", "14", practical_fmt="복합형(필답형 + 설계 도면 작업형)"),
        cert("land-ind", "ind", "조경산업기사", "14", practical_fmt="복합형(필답형 + 조경설계 작업형)"),
        cert("survey-ind", "ind", "측량및지형공간정보산업기사", "14", practical_fmt="복합형"),
        cert("mdes-ind", "ind", "기계설계산업기사", "16", practical_fmt="작업형 (CAD 2D/3D 기계제도)"),
        cert("cnc-ind", "ind", "컴퓨터응용가공산업기사", "16", practical_fmt="복합형(필답형 + CNC·CAM 가공 작업형)"),
        cert("mech-maint-ind", "ind", "기계정비산업기사", "16", practical_fmt="복합형(필답형 + 기계정비 실무 작업형)"),
        cert("smartfac-ind", "ind", "스마트공장산업기사", "16", practical_fmt="복합형(필답형 + 스마트제조 실무)", note="2026.01.01 신설 종목"),
        cert("hvac-ind", "ind", "공조냉동기계산업기사", "16", practical_fmt="복합형(필답형 + 냉동배관·용접 작업형)"),
        cert("auto-ind", "ind", "자동차정비산업기사", "16", practical_fmt="복합형(필답형 + 정비 작업형)"),
        cert("weld-ind", "ind", "용접산업기사", "16", practical_fmt="복합형(필답형 + 용접 작업형)"),
        cert("metal-ind", "ind", "금속재료산업기사", "17", practical_fmt="복합형"),
        cert("ut-ind", "ind", "초음파비파괴검사산업기사", "17", practical_fmt="복합형"),
        cert("haz-ind", "ind", "위험물산업기사", "18", practical_fmt="필답형 (위험물 성상·저장취급·소화설비)"),
        cert("fashion-ind", "ind", "패션디자인산업기사", "19", practical_fmt="작업형 (패션도식화·패턴 제작)"),
        cert("elec-ind", "ind", "전기산업기사", "20", practical_fmt="필답형"),
        cert("eleccon-ind", "ind", "전기공사산업기사", "20", practical_fmt="필답형"),
        cert("elx-ind", "ind", "전자산업기사", "20", practical_fmt="복합형"),
        cert("elev-ind", "ind", "승강기산업기사", "20", practical_fmt="복합형"),
        cert("food-ind", "ind", "식품산업기사", "22", practical_fmt="복합형"),
        cert("print-ind", "ind", "인쇄산업기사", "23", practical_fmt="작업형"),
        cert("jewelry-ind", "ind", "귀금속가공산업기사", "23", practical_fmt="작업형"),
        cert("forest-ind", "ind", "산림산업기사", "24", practical_fmt="복합형"),
        cert("plant-ind", "ind", "식물보호산업기사", "24", practical_fmt="복합형"),
        cert("indsafe-ind", "ind", "산업안전산업기사", "25", practical_fmt="복합형(필답형 + 작업형)"),
        cert("consafe-ind", "ind", "건설안전산업기사", "25", practical_fmt="복합형(필답형 + 작업형)"),
        cert("gas-ind", "ind", "가스산업기사", "25", practical_fmt="복합형"),
        cert("air-ind", "ind", "대기환경산업기사", "26", practical_fmt="복합형"),
        cert("water-ind", "ind", "수질환경산업기사", "26", practical_fmt="복합형"),
        cert("energy-ind", "ind", "에너지관리산업기사", "26", practical_fmt="복합형"),
        cert("solar-ind", "ind", "신재생에너지발전설비산업기사(태양광)", "26", practical_fmt="필답형"),
    ]

    # 5. 기능사 (Craftsman) — 정기 연 4회 (+상시) (필기 + 실기)
    tech_items = [
        cert("prog-tech", "tech", "프로그래밍기능사", "21",
             alias="구 정보처리기능사",
             practical_fmt="필답형 (2027년 1월부터 작업형→필답형 전환) / 프로그래밍·SQL",
             note="2026년 '정보처리기능사'→'프로그래밍기능사' 명칭 개편 · 2027년 실기 필답형 재전환"),
        cert("ieo-tech", "tech", "정보기기운용기능사", "21", practical_fmt="작업형 (라우터·스위치 네트워크 구성 실무)"),
        cert("ic-tech", "tech", "정보통신기능사", "21", agency="한국방송통신전파진흥원 (KCA 위탁)", practical_fmt="작업형"),
        cert("comm-line-tech", "tech", "통신선로기능사", "21", alias="2026 정보통신기능사 통합", agency="한국방송통신전파진흥원 (KCA 위탁)", practical_fmt="작업형", note="2026년 통신기기·통신선로기능사 → 정보통신기능사 통합 이력"),
        cert("wireless-tech", "tech", "무선설비기능사", "21", agency="한국방송통신전파진흥원 (KCA 위탁)", practical_fmt="작업형"),
        cert("bcast-tech", "tech", "방송통신기능사", "21", agency="한국방송통신전파진흥원 (KCA 위탁)", practical_fmt="작업형"),
        cert("cg-tech", "tech", "컴퓨터그래픽스운용기능사", "08", practical_fmt="작업형 (일러스트·포토샵·인디자인 실무)"),
        cert("web-tech", "tech", "웹디자인개발기능사", "08", alias="구 웹디자인기능사", practical_fmt="작업형 (HTML/CSS/JS 반응형 웹 구현)"),
        cert("fork-tech", "tech", "지게차운전기능사", "09", practical_fmt="작업형 (상시검정 병행 · 코스 및 화물 적재 운전)"),
        cert("excav-tech", "tech", "굴착기운전기능사", "09", practical_fmt="작업형 (상시검정 병행 · S자 코스 및 굴착 작업)"),
        cert("crane-tech", "tech", "기중기운전기능사", "09", practical_fmt="작업형"),
        cert("aero-tech", "tech", "항공기관정비기능사", "09", practical_fmt="작업형"),
        cert("airframe-tech", "tech", "항공기체정비기능사", "09", practical_fmt="작업형"),
        cert("hair-tech", "tech", "미용사(일반)", "12", practical_fmt="작업형 (상시검정 시행)"),
        cert("skin-tech", "tech", "미용사(피부)", "12", practical_fmt="작업형 (상시검정 시행)"),
        cert("nail-tech", "tech", "미용사(네일)", "12", practical_fmt="작업형 (상시검정 시행)"),
        cert("laundry-tech", "tech", "세탁기능사", "12", practical_fmt="작업형"),
        cert("bar-tech", "tech", "조주기능사", "12", practical_fmt="작업형 (칵테일 레시피·조주 실무)"),
        cert("flower-tech", "tech", "화훼장식기능사", "12", practical_fmt="작업형"),
        cert("kcook-tech", "tech", "한식조리기능사", "13", practical_fmt="작업형 (상시검정 시행)"),
        cert("wcook-tech", "tech", "양식조리기능사", "13", practical_fmt="작업형 (상시검정 시행)"),
        cert("bakery-tech", "tech", "제과기능사", "13", practical_fmt="작업형 (상시검정 시행)"),
        cert("bread-tech", "tech", "제빵기능사", "13", practical_fmt="작업형 (상시검정 시행)"),
        cert("cadarch-tech", "tech", "전산응용건축제도기능사", "14", practical_fmt="작업형 (AutoCAD 건축 도면 작성)"),
        cert("cadcivil-tech", "tech", "전산응용토목제도기능사", "14", practical_fmt="작업형 (AutoCAD 토목 도면 작성)"),
        cert("int-tech", "tech", "실내건축기능사", "14", practical_fmt="작업형"),
        cert("land-tech", "tech", "조경기능사", "14", practical_fmt="작업형"),
        cert("form-tech", "tech", "거푸집기능사", "14", practical_fmt="작업형"),
        cert("rebar-tech", "tech", "철근기능사", "14", practical_fmt="작업형"),
        cert("drill-tech", "tech", "시추기능사", "15", practical_fmt="작업형"),
        cert("cadmech-tech", "tech", "전산응용기계제도기능사", "16", practical_fmt="작업형 (2D/3D CAD 기계부품 도면)"),
        cert("lathe-tech", "tech", "컴퓨터응용선반기능사", "16", practical_fmt="작업형 (CNC 선반 가공)"),
        cert("mill-tech", "tech", "컴퓨터응용밀링기능사", "16", practical_fmt="작업형 (머시닝센터 밀링 가공)"),
        cert("auto-tech", "tech", "자동차정비기능사", "16", practical_fmt="작업형"),
        cert("autopaint-tech", "tech", "자동차보수도장기능사", "16", practical_fmt="작업형"),
        cert("autobody-tech", "tech", "자동차차체수리기능사", "16", practical_fmt="작업형"),
        cert("moto-tech", "tech", "이륜자동차정비기능사", "16", practical_fmt="작업형", note="2026.01.01 신설 종목"),
        cert("agri-mech-tech", "tech", "농업기계정비기능사", "16", alias="구 농기계정비기능사", practical_fmt="작업형", note="2026.01.01 농기계정비기능사 → 농업기계정비기능사 명칭 변경"),
        cert("hvac-tech", "tech", "공조냉동기계기능사", "16", practical_fmt="작업형"),
        cert("weld-tech", "tech", "용접기능사", "16", practical_fmt="작업형"),
        cert("sweld-tech", "tech", "특수용접기능사", "16", practical_fmt="작업형"),
        cert("pneu-tech", "tech", "공유압기능사", "16", practical_fmt="작업형"),
        cert("equip-tech", "tech", "설비보전기능사", "16", practical_fmt="작업형"),
        cert("smartfac-tech", "tech", "스마트공장기능사", "16", practical_fmt="작업형", note="2026.01.01 신설 종목"),
        cert("metal-tech", "tech", "금속재료시험기능사", "17", practical_fmt="작업형"),
        cert("ut-tech", "tech", "초음파비파괴검사기능사", "17", practical_fmt="작업형"),
        cert("rt-tech", "tech", "방사선비파괴검사기능사", "17", practical_fmt="작업형"),
        cert("mt-tech", "tech", "자기비파괴검사기능사", "17", practical_fmt="작업형"),
        cert("pt-tech", "tech", "침투비파괴검사기능사", "17", practical_fmt="작업형"),
        cert("haz-tech", "tech", "위험물기능사", "18", practical_fmt="작업형/필답형 (위험물 취급 실무)"),
        cert("chem-ana-tech", "tech", "화학분석기능사", "18", practical_fmt="작업형"),
        cert("bioproc-tech", "tech", "바이오공정기능사", "18", practical_fmt="작업형", note="2026.01.01 신설 종목"),
        cert("tailor-tech", "tech", "양장기능사", "19", practical_fmt="작업형"),
        cert("elec-tech", "tech", "전기기능사", "20", practical_fmt="작업형 (시퀀스 제어반 및 배관·배선 작업)"),
        cert("elx-tech", "tech", "전자기기기능사", "20", practical_fmt="작업형 (전자회로 조립·측정)"),
        cert("ecad-tech", "tech", "전자캐드기능사", "20", practical_fmt="작업형 (전자회로 CAD 배선 설계)"),
        cert("embed-tech", "tech", "임베디드기능사", "20", alias="구 전자계산기기능사", practical_fmt="작업형", note="2026.01.01 전자계산기기능사 → 임베디드기능사 명칭 변경"),
        cert("elev-tech", "tech", "승강기기능사", "20", practical_fmt="작업형"),
        cert("foodproc-tech", "tech", "식품가공기능사", "22", practical_fmt="작업형"),
        cert("print-tech", "tech", "인쇄기능사", "23", practical_fmt="작업형"),
        cert("dtp-tech", "tech", "전자출판기능사", "23", practical_fmt="작업형"),
        cert("furn-tech", "tech", "가구제작기능사", "23", practical_fmt="작업형"),
        cert("jewelry-tech", "tech", "귀금속가공기능사", "23", practical_fmt="작업형"),
        cert("seed-tech", "tech", "종자기능사", "24", practical_fmt="작업형"),
        cert("forest-tech", "tech", "산림기능사", "24", practical_fmt="작업형"),
        cert("org-tech", "tech", "유기농업기능사", "24", practical_fmt="작업형"),
        cert("gas-tech", "tech", "가스기능사", "25", practical_fmt="복합형(필답형 + 가스 실무 작업형)"),
        cert("energy-tech", "tech", "에너지관리기능사", "26", practical_fmt="작업형 (배관·보일러 열설비 실무)"),
        cert("env-tech", "tech", "환경기능사", "26", practical_fmt="작업형 (수질·대기 기초 분석 실무)"),
        cert("solar-tech", "tech", "신재생에너지발전설비기능사(태양광)", "26", practical_fmt="작업형"),
    ]

    grades = [
        {
            "id": "pe",
            "name": "기술사",
            "en_name": "Professional Engineer",
            "order": 1,
            "schedule_group": "qnet_pe",
            "annual_rounds": "연 3회 (2027 제141~143회)",
            "stage_pattern": ["필기", "면접"],
            "summary": "고도의 전문지식과 실무경험 기반 최상위 국가기술자격 (1차 필기 논술 · 2차 구술 면접)",
            "items": pe_items,
        },
        {
            "id": "mc",
            "name": "기능장",
            "en_name": "Master Craftsman",
            "order": 2,
            "schedule_group": "qnet_mc",
            "annual_rounds": "연 2회 (2027 제81~82회)",
            "stage_pattern": ["필기", "실기"],
            "summary": "최상급 숙련기능과 현장 작업관리 능력을 검증하는 현장 최고 기술등급",
            "items": mc_items,
        },
        {
            "id": "eng",
            "name": "기사",
            "en_name": "Engineer",
            "order": 3,
            "schedule_group": "qnet_eng",
            "annual_rounds": "정기 연 3회 (KCA·K-Data 위탁 별도)",
            "stage_pattern": ["필기", "실기"],
            "summary": "공학적 기술이론과 실무 응용력을 검증하는 핵심 전문 기술자격",
            "items": eng_items,
        },
        {
            "id": "ind",
            "name": "산업기사",
            "en_name": "Industrial Engineer",
            "order": 4,
            "schedule_group": "qnet_ind",
            "annual_rounds": "정기 연 3회 (KCA 위탁 별도)",
            "stage_pattern": ["필기", "실기"],
            "summary": "현장 실무와 공정·시스템 운영을 담당하는 중견 기술인력 국가기술자격",
            "items": ind_items,
        },
        {
            "id": "tech",
            "name": "기능사",
            "en_name": "Craftsman",
            "order": 5,
            "schedule_group": "qnet_tech",
            "annual_rounds": "정기 연 4회 (+주요 종목 상시)",
            "stage_pattern": ["필기", "실기"],
            "summary": "응시자격 제한 없이 도전할 수 있는 기초·현장 숙련 국가기술자격",
            "items": tech_items,
        },
    ]

    # Merge newly collected national past-exam banks without overriding flagship dedicated RDBs
    FLAGSHIP_IDS = {"itpe", "eip", "isec", "bda"}
    if MANIFEST_PATH.exists():
        bank_manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")).get("certs", {})
        for g in grades:
            for item in g["items"]:
                cid = item["id"]
                if cid in FLAGSHIP_IDS:
                    item["bank_type"] = "past_exam"
                    continue
                if cid not in bank_manifest:
                    continue
                m = bank_manifest[cid]
                bank_type = m.get("bank_type", "past_exam")
                item["rdb_status"] = "live"
                item["bank_type"] = bank_type
                if not item.get("note"):
                    item["note"] = m["source_label"]
                for st in item["stages"]:
                    if st["type"] == "written":
                        st["url"] = m["url"]
                        st["question_count"] = m["question_count"]
                        st["rdb_status"] = "live"
                        st["bank_type"] = bank_type

    total_items = sum(len(g["items"]) for g in grades)
    live_items = sum(1 for g in grades for item in g["items"] if item["rdb_status"] == "live")

    return {
        "meta": {
            "top_category_id": "national",
            "top_category_name": "국가 자격증",
            "primary_agency": "한국산업인력공단 (Q-Net)",
            "version": "2.7.0",
            "updated_at": "2026-12-13",
            "qnet_portal_url": QNET_SEARCH_URL,
            "field_count": len(OCCUPATIONAL_FIELDS),
            "grade_count": len(grades),
            "total_items": total_items,
            "live_rdb_items": live_items,
        },
        "occupational_fields": OCCUPATIONAL_FIELDS,
        "grades": grades,
    }

def main() -> None:
    catalog = build_catalog()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Generated {OUT_PATH.relative_to(ROOT)}: "
        f"{catalog['meta']['grade_count']} grades, "
        f"{catalog['meta']['field_count']} occupational fields, "
        f"{catalog['meta']['total_items']} certifications ({catalog['meta']['live_rdb_items']} live RDB)"
    )

if __name__ == "__main__":
    main()
