#charic.py에서 DemonAvenger, Lete를 가져옴
from charic.charic import Ark, DemonAvenger, Len, Lete
from log import log_record
import join  # join.py 연결
#000


dp = {"fromis9" : "1234"}
#키 아이디 값은 비번

dp = join.load()   # 저장된 회원 불러오기


def login():
    while True:
        menu = input("1.로그인  2.회원가입 : ")
        log_record(menu)

        if menu == "2":
            join.main(dp)
            continue
        if menu != "1":
            continue

        id = input("아이디 입력: ")
        log_record(id)
        pw = input("비밀번호 입력: ")

        # 입력한 비밀번호도 해시로 바꿔서 비교
        if id in dp and dp[id]["pw"] == join.hash_pw(id, pw):
            print("로그인 성공!")
            return True
        else:
            print("아이디 또는 비밀번호가 틀렸습니다.")


def choice():

    while True: #006
        i = input("캐릭터를 선택해주세요")
        log_record(i)
        if i == '데몬어벤져':
            return DemonAvenger()

        elif i == '레테':
            return Lete()

        elif i == '렌':
            return Len()

        elif i == '아크':
            return Ark()
        else:
            print("다시 입력해주세요")


def main(charic):

    print("입력을 해주세요") #001
    i = input()
    log_record(i)

    if i == '1':
        print("전진")

    elif i == '2':
        print("후진")

    elif i == '3':
        print("점프")

    elif i == '4':
        print("하단점프")

    elif i == '5':
        print("공격")

    elif i == 'q':
        charic._1st_skill()

    elif i == 'w':
        charic._2nd_skill()

    elif i == 'e':
        charic._3rd_skill()

    elif i == 'r':
        charic._4th_skill()

    elif i == '0':
        return 0


if __name__ == '__main__': #002 실행구문

    login() #004
    charic = choice()

    flag = True #003
    while flag :
        main_ = main(charic) #실행구문에 함수를 돌려서 처음 보는 코드를 함수를 추적하며 파악한다
        #다른 입력이면 main_ = None
        if main_ == 0:
            flag = False
    print("게임을 종료합니다")