#환경설정

TEST_MODE = True   #실제로 쓸 때는 False

if TEST_MODE:
    PEEK_AFTER = 30       #미사용 30초 뒤 맥이 기웃
    SAVER_AFTER = 30      #그 뒤 30초 후 화면보호기
    CONFIRM_AFTER = 30    #그 뒤 30초 후 절전 확인
    WARNING_LIMIT = 20    #20초 무응답이면 절전
else:
    PEEK_AFTER = 60 * 60    #미사용 한시간 뒤 맥이 기웃
    SAVER_AFTER = 30 * 60   #그 뒤 30분 후 화면보호기
    CONFIRM_AFTER = 30 * 60 #그 뒤 30분 후 절전 확인
    WARNING_LIMIT = 60      #1분 무응답이면 절전

#이 값을 넘는 상태가 15초쯤 이어지면 '무거운 작업'으로 판단
CPU_PERCENT = 30
NET_KB_PER_SEC = 300
DISK_MB_PER_SEC = 5

CHEERS = [
    "돌아왔네요! 쉬었으니 이제 한 걸음만 가봐요.",
    "오늘의 당신, 생각보다 잘하고 있어요.",
    "천천히 해도 괜찮아요. 멈추지만 않으면 돼요.",
    "물 한 잔 마시고 시작할까요?",
    "어제보다 조금이면 충분해요.",
    "네 컴퓨터는 이 티맥이가 잘 재워뒀다구!",
]
