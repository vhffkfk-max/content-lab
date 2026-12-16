---
title: "말희 바레이션 텔레그램 요약형으로 변경"
author: Qkreo
date: 2026-11-12
branch: main
touches:
  - malhee_watch.py
  - malhee_popup.py
  - config/malhee_var_examples.txt
---

## Decided
- 말희아빠 바레이션(팝업·봇)은 짧은 텔레그램 요약형: 이모지+종목+숫자+결론 첫 줄, ▪️ 소제목 2~3개, · 한 줄 1~2개, 지키면/깨면 두 갈래, 💡 요약, "※ 정보 제공용, 투자 권유 아님". 12줄·최대 350자 (2026-11-12 대표 결정)
- 형식은 malhee_watch.py 의 SYSTEM 지침에서 정함. malhee_popup.py 는 pending.json 글을 보여주기만 함

## Tried and ruled out
- 팝업 코드 수정은 필요 없음 (표시만 담당)

## Watch out
- 실제 실행본은 C:\Users\qkreo\content-lab-ai (pythonw 프로세스 확인). 바탕화면 솔개의 content-lab-accounts·content-lab-chartui·insta-research 에 같은 파일 사본 3개가 있어 함께 고쳐야 어긋나지 않음
- config/malhee_var_examples.txt 예시는 여전히 긴 글이라 지침에서 "말투만 참고"로 막아 둠
- 시험: python malhee_watch.py --test <블로그 주소> (봇 전송 없음)
