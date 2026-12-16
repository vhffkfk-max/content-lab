---
title: "말희아빠 블로그 바레이션 채널 자동 게시"
author: Qkreo
date: 2026-12-16
branch: main
touches:
  - malhee_watch.py
---

## Decided
- 12/16 대표: 블로그(kis6574) 새 글 바레이션은 팝업 없이 텔레그램 채널 '차트보는 말희아빠'(-1003746144429)에 대표 계정(telethon)으로 바로 올림. 인스타는 안 함.
- malhee_watch.py: INSTA, POPUP = False, post_channel(). 로그인 파일은 솔개\insta-research\data\tg_malhee_channel.session (telegram.session 복사본, 다른 프로그램과 세션 파일 나눔).
- 채널 게시 실패 시 봇으로 대표에게 보내고 재시도 안 함(중복 게시 방지).

## Tried and ruled out
- 바탕화면 content-lab-* 사본의 malhee_watch.py 수정: 실행되는 건 ~/content-lab-ai 라 반영 안 됨.

## Watch out
- ~/content-lab-ai 는 5분마다 origin/main 으로 hard reset → 고치면 바로 push.
- 이 PC엔 git 사용자 설정이 없어 pull --rebase 도중 멈춤. commit 과 rebase 모두 -c user.name=content-lab-bot -c user.email=... 를 붙이고 GIT_EDITOR=true.
