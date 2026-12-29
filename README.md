<img width="340" height="303" alt="mac" src="https://github.com/user-attachments/assets/7884ca24-7e92-48c0-a14b-d44777c84f63" />


# TIMAC (티맥이)

사용자의 PC 미사용 시간을 감지해 절전을 유도하는 Windows 데스크톱 애플리케이션.

## Test Version

현재 `TEST_MODE = True` 상태입니다.

- 미사용 30초 후 캐릭터 등장
- 캐릭터 등장 30초 후 화면보호기 실행
- 화면보호기 실행 30초 후 절전 여부 확인
- 20초간 응답이 없으면 절전 모드 전환

절전 상태에서 복귀 시 응원 메시지를 제공합니다.

실제 사용 시 `config.py`의 `TEST_MODE`를 `False`로 변경하세요.

## 실행 방법
```
pip install -r requirements.txt
python main.py
```
실행 파일을 생성하려면 build.bat을 실행합니다.

## 주요 기능

- 기웃거리기 — 일정 시간 동안 입력이 없으면 화면 구석에 등장합니다.
- 화면보호기 — 화면을 돌아다니며 가끔 윙크합니다.
- 절전 관리 — 사용자에게 절전 여부를 확인하고, 응답이 없으면 절전 모드로 전환합니다.
- 작업 감지 — 미디어 재생, 전체화면 및 시스템 사용량을 확인하여 절전 전환을 보류합니다.
- 오늘의 응원 — 절전 복귀 후 응원 메시지를 전달합니다.
- 시스템 트레이 — 백그라운드 실행 및 Windows 시작 시 자동 실행을 지원합니다.

## 개발 환경
- Windows
- Python
- Tkinter
- Pillow
- psutil
- Pycaw
- Pystray
- PyInstaller
  



