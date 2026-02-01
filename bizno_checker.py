import requests
from bs4 import BeautifulSoup
import sys
import re
import pandas as pd
import time
import os

# -*- coding: utf-8 -*-

def parse_og_description(content):
    """
    og:description 메타 태그의 내용을 딕셔너리로 파싱합니다.
    """
    fields = {
        "회사명(영문)": r"회사명\(영문\)\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "기업규모": r"기업규모\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "법인구분": r"법인구분\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "과세유형": r"과세유형\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "법인형태": r"법인형태\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "홈페이지": r"홈페이지\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "업종분류": r"업종분류\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "상태": r"사업자 현재 상태.*?\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "설립일": r"설립일.*?\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "대표자명": r"대표자명\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "전화번호": r"전화번호\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "팩스번호": r"팩스번호\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "회사주소": r"회사주소\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "종업원수": r"종업원수\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "사업자등록번호": r"사업자등록번호\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)",
        "법인등록번호": r"법인등록번호\s*:\s*(.*?)(?=\s*[가-힣]+\s*:|$)"
    }
    
    result = {}
    for key, pattern in fields.items():
        match = re.search(pattern, content)
        if match:
            result[key] = match.group(1).strip()
        else:
            result[key] = ""
            
    return result

def get_biz_info(biz_number):
    """
    사업자등록번호로 기업 정보를 조회하여 상세 정보를 반환합니다.
    """
    clean_number = re.sub(r'[^0-9]', '', biz_number)
    
    if not clean_number:
        return {"error": "사업자등록번호 오류"}

    url = f"https://bizno.net/article/{clean_number}"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }

    try:
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code != 200:
            return {"error": f"접속 실패 ({response.status_code})"}
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 기업명 추출
        title_tag = soup.find('title')
        company_name = ""
        if title_tag:
             company_name = title_tag.text.strip().split('(')[0].strip()
        
        if "검색결과가 없습니다" in response.text or company_name == "bizno.net":
            # 검색 결과 없음
            return {}

        # 상세 정보 추출 (og:description)
        og_desc = soup.find('meta', attrs={'property': 'og:description'})
        info = {"기업명": company_name}
        
        if og_desc:
            parsed_info = parse_og_description(og_desc.get('content', ''))
            info.update(parsed_info)
        else:
            info["상태"] = "정보 검색 실패"

        return info
        
    except Exception as e:
        return {"error": str(e)}

def main():
    # 인자가 있으면 기존 로직(파일/단일 처리) 수행 (하위 호환성)
    if len(sys.argv) >= 2:
        target = sys.argv[1]
        process_target(target)
        return

    # 인자가 없으면 인터랙티브 모드 실행
    print("=" * 50)
    print("   사업자등록번호 기업규모 조회기")
    print("   종료하려면 'q' 또는 'quit'를 입력하세요.")
    print("=" * 50)

    while True:
        target = input("\n사업자등록번호를 입력하세요 (예: 000-00-00000): ").strip()
        
        if target.lower() in ['q', 'quit']:
            print("프로그램을 종료합니다.")
            break
            
        if not target:
            continue
            
        process_target(target)

def print_company_info(info):
    """
    기업 정보를 터미널에 상세하게 출력합니다.
    """
    print("=" * 60)
    print(f"  🏢 {info.get('기업명', '기업명 없음')}")
    print("=" * 60)
    
    fields = [
        ('회사명(영문)', info.get('회사명(영문)', '')),
        ('대표자명', info.get('대표자명', '')),
        ('사업자등록번호', info.get('사업자등록번호', '')),
        ('법인등록번호', info.get('법인등록번호', '')),
        ('법인구분', info.get('법인구분', '')),
        ('법인형태', info.get('법인형태', '')),
        ('과세유형', info.get('과세유형', '')),
        ('설립일', info.get('설립일', '')),
        ('업종분류', info.get('업종분류', '')),
        ('상태', info.get('상태', '')),
        ('전화번호', info.get('전화번호', '')),
        ('팩스번호', info.get('팩스번호', '')),
        ('홈페이지', info.get('홈페이지', '')),
        ('회사주소', info.get('회사주소', '')),
        ('종업원수', info.get('종업원수', ''))
    ]
    
    # 2단 컬럼 출력 (가독성 향상)
    for i in range(0, len(fields), 2):
        key1, val1 = fields[i]
        line = f"{key1.ljust(10)}: {val1}"
        
        if i + 1 < len(fields):
            key2, val2 = fields[i+1]
            # 공백 채우기로 정렬 맞춤 (한글 폭 고려하여 탭 활용하거나 여유 있게)
            padding = " " * max(0, 40 - len(line.encode('cp949', errors='ignore'))) 
            line += f"{padding} | {key2.ljust(10)}: {val2}"
            
        print(line)
        
    print("-" * 60)

def process_target(target):
    # 파일인지 확인
    if os.path.isfile(target):
        if target.endswith('.csv'):
            try:
                df_input = pd.read_csv(target)
                # 첫 번째 컬럼이 사업자번호라고 가정
                biz_numbers = df_input.iloc[:, 0].astype(str).tolist()
            except Exception as e:
                print(f"CSV 파일 읽기 오류: {e}")
                return
        else:
            try:
                with open(target, 'r', encoding='utf-8') as f:
                    biz_numbers = [line.strip() for line in f if line.strip()]
            except Exception as e:
                print(f"파일 읽기 오류: {e}")
                return
        
        print(f"{len(biz_numbers)} 건의 조회를 시작합니다...")
        
        for i, num in enumerate(biz_numbers):
            print(f"[{i+1}/{len(biz_numbers)}] 조회 중: {num}")
            info = get_biz_info(num)
            
            # 검색 기준 번호가 사업자번호로 식별되도록 함 (결과에 없으면 입력값 사용)
            if not info.get('사업자등록번호'):
                 info['사업자등록번호'] = num

            # 터미널 출력
            print_company_info(info)

            save_to_excel(info)
            time.sleep(1) # 차단 방지를 위한 지연
            
        print(f"\n조회 완료! 결과가 searchresult.xlsx에 저장되었습니다.")
        
    else:
        # 단일 번호 조회
        print("잠시만 기다려주세요...")
        info = get_biz_info(target)
        if "error" in info and info["error"]:
             print(f"❌ 오류: {info['error']}")
        else:
            if not info.get('사업자등록번호'):
                 info['사업자등록번호'] = target
            
            # 결과 출력
            print_company_info(info)
            
            # 결과 저장
            save_to_excel(info)
            print("결과를 searchresult.xlsx에 저장했습니다.")

def save_to_excel(data):
    """
    딕셔너리 데이터를 엑셀 파일에 추가합니다.
    """
    filename = "searchresult.xlsx"
    columns = [
        '기업명', '회사명(영문)', '법인구분', '과세유형', '법인형태', 
        '홈페이지', '업종분류', '상태', '설립일', '대표자명', 
        '전화번호', '팩스번호', '회사주소', '종업원수', '사업자등록번호', '법인등록번호'
    ]
    
    # 데이터 정제 (컬럼에 없는 키는 무시, 없는 컬럼은 빈 문자열)
    row_data = {col: data.get(col, "") for col in columns}
    new_df = pd.DataFrame([row_data])
    
    try:
        if os.path.exists(filename):
            # 기존 파일이 있으면 불러와서 병합
            existing_df = pd.read_excel(filename)
            # concat 사용 (append는 deprecated 될 수 있음)
            updated_df = pd.concat([existing_df, new_df], ignore_index=True)
            updated_df.to_excel(filename, index=False)
        else:
            # 새 파일 생성
            new_df.to_excel(filename, index=False)
    except Exception as e:
        print(f"엑셀 저장 중 오류 발생: {e}")

if __name__ == "__main__":
    main()
