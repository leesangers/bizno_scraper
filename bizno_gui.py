import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import os
import sys
import time

# Import existing logic
# Ensure bizno_checker.py is in the same directory or path
try:
    import bizno_checker
except ImportError:
    messagebox.showerror("Error", "bizno_checker.py not found!")
    sys.exit(1)

class BiznoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Bizno Company Checker")
        self.root.geometry("600x700")

        # Top Frame: Input
        input_frame = tk.LabelFrame(root, text="사업자등록번호 입력 (한 줄에 하나씩)", padx=10, pady=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        self.input_text = scrolledtext.ScrolledText(input_frame, height=5)
        self.input_text.pack(fill="x")

        # Middle Frame: Buttons
        btn_frame = tk.Frame(root, pady=5)
        btn_frame.pack(fill="x", padx=10)

        self.run_btn = tk.Button(btn_frame, text="조회 시작 (Start Search)", command=self.start_search, 
                                 bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), height=2)
        self.run_btn.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.open_excel_btn = tk.Button(btn_frame, text="결과 엑셀 열기 (Open Excel)", command=self.open_excel,
                                        bg="#2196F3", fg="white", font=("Arial", 10, "bold"), height=2)
        self.open_excel_btn.pack(side="right", fill="x", expand=True, padx=(5, 0))

        # Bottom Frame: Output Log
        output_frame = tk.LabelFrame(root, text="진행 상황 및 결과", padx=10, pady=10)
        output_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.log_text = scrolledtext.ScrolledText(output_frame, state='disabled')
        self.log_text.pack(fill="both", expand=True)

    def log(self, message):
        self.log_text.config(state='normal')
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')

    def start_search(self):
        input_data = self.input_text.get("1.0", tk.END).strip()
        if not input_data:
            messagebox.showwarning("입력 확인", "사업자등록번호를 입력해주세요.")
            return

        biz_numbers = [line.strip() for line in input_data.split('\n') if line.strip()]
        
        if not biz_numbers:
             messagebox.showwarning("입력 확인", "유효한 사업자등록번호가 없습니다.")
             return

        self.run_btn.config(state='disabled', text="조회 중...")
        self.input_text.config(state='disabled')
        
        # Start separate thread
        thread = threading.Thread(target=self.run_logic, args=(biz_numbers,))
        thread.daemon = True
        thread.start()

    def run_logic(self, biz_numbers):
        self.log(f"=" * 50)
        self.log(f"총 {len(biz_numbers)} 건의 조회를 시작합니다.")
        self.log(f"=" * 50)

        for i, num in enumerate(biz_numbers):
            self.log(f"[{i+1}/{len(biz_numbers)}] 조회 중: {num}")
            
            try:
                info = bizno_checker.get_biz_info(num)
                
                if not info.get('사업자등록번호'):
                     info['사업자등록번호'] = num

                # Format output for log
                company_name = info.get('기업명', '없음')
                self.log(f"  ➜ 기업명: {company_name}")
                
                # Save to Excel
                bizno_checker.save_to_excel(info)
                
                # Full details output to log window
                details_list = [
                    f"    - 회사명(영문): {info.get('회사명(영문)', '')}",
                    f"    - 국세청산업분류: {info.get('국세청산업분류', '')}",
                    f"    - 업태: {info.get('업태', '')}",
                    f"    - 종목: {info.get('종목', '')}",
                    f"    - 주요제품: {info.get('주요제품', '')}",
                    f"    - 전화번호: {info.get('전화번호', '')}",
                    f"    - 팩스번호: {info.get('팩스번호', '')}",
                    f"    - 기업규모: {info.get('기업규모', '')}",
                    f"    - 법인구분: {info.get('법인구분', '')}",
                    f"    - 과세유형: {info.get('과세유형', '')}",
                    f"    - 법인형태: {info.get('법인형태', '')}",
                    f"    - 등록일: {info.get('등록일', '')}",
                    f"    - 홈페이지: {info.get('홈페이지', '')}",
                    f"    - IR홈페이지: {info.get('IR홈페이지', '')}",
                    f"    - 회사이메일: {info.get('회사이메일', '')}",
                    f"    - 대표자명: {info.get('대표자명', '')}",
                    f"    - 사업자 현재 상태: {info.get('사업자 현재 상태', '')}",
                    f"    - 사업자등록번호: {info.get('사업자등록번호', '')}",
                    f"    - 법인등록번호: {info.get('법인등록번호', '')}",
                    f"    - 종업원수: {info.get('종업원수', '')}",
                    f"    - 우편번호: {info.get('우편번호', '')}",
                    f"    - 영문주소: {info.get('영문주소', '')}",
                    f"    - 회사주소: {info.get('회사주소', '')}",
                    f"    - 관할세무서: {info.get('관할세무서', '')}",
                    f"    - 결산월: {info.get('결산월', '')}"
                ]
                self.log("\n".join(details_list))
                self.log("-" * 30)
                
            except Exception as e:
                self.log(f"❌ 오류 발생: {str(e)}")

            time.sleep(3) # Prevent blocking/rate limiting

        self.log("\n✅ 모든 조회가 완료되었습니다.")
        self.log(f"결과는 'searchresult.xlsx'에 저장되었습니다.")
        
        # Re-enable UI (use after to be thread safe usually, but basic property config works on most tk versions from threads)
        self.root.after(0, self.reset_ui)

    def reset_ui(self):
        self.run_btn.config(state='normal', text="조회 시작 (Start Search)")
        self.input_text.config(state='normal')
        messagebox.showinfo("완료", "조회가 완료되었습니다!")

    def open_excel(self):
        filename = "searchresult.xlsx"
        if os.path.exists(filename):
            try:
                os.startfile(filename)
            except Exception as e:
                messagebox.showerror("오류", f"파일을 열 수 없습니다: {e}")
        else:
            messagebox.showwarning("알림", "결과 파일이 아직 없습니다.")

if __name__ == "__main__":
    root = tk.Tk()
    app = BiznoApp(root)
    root.mainloop()
