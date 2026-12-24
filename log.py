from datetime import datetime
#시간 관련 파이썬 기본 라이브러리
now = datetime.now()

def log_record(i): #함수 만들고 입력값이 로그로 찍혀서 파라미터 잡아둠
    with open('log.txt', 'a', encoding= 'utf-8') as f:
        f.write(f"{now} : {i}\n")

def log_record_error(i): #함수 만들고 입력값이 로그로 찍혀서 파라미터 잡아둠
    with open('log.txt', 'a', encoding= 'utf-8') as f:
        f.write(f"{now} : {i}\n")

