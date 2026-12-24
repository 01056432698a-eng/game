#캐릭터와 관련있음

from log import log_record_error


def ini_read(name):
    try: #시도
        with open(f"charic/{name}.ini", 'r', encoding='utf-8') as f:
            damage = f.readlines()
            damage = [int(i) for i in damage]
        return damage #리스트가 들어감
    except FileNotFoundError as e: #예외 ini 파일이 없어도 안정적으로 돌아가게 예외처리를 함
        log_record_error(e) #파일 없는 에러를 로그로 기록함
        with open(f"charic/{name}.ini", 'w', encoding='utf-8') as f:
            for i in range(3):
                f.write('0\n')

        return[0, 0, 0]


class Interface(): #인터페이스 밑에 함수 명을 똑같이 써서 함수 이름을 정의해서 상속시킴
    def __init__(self): #008
        self.damagelist = None
    def _1st_skill(self):
        pass
    def _2nd_skill(self):
        pass
    def _3rd_skill(self):
        pass
    def _4th_skill(self):
            pass

class DemonAvenger():

    def __init__(self):#007
    
        self.damagelist = ini_read("DemonAvenger")

    def _1st_skill(self):
        for i in range(2):
            print(f"데미지 {self.damagelist[0]}") #007

    def _2nd_skill(self):
        for i in range(3):
            print(f"데미지 {self.damagelist[1]}")

    def _3rd_skill(self): #009
        for i in range(4):
            print(f"데미지 {self.damagelist[2]}")

    def _4th_skill(self): #009
            for i in range(5):
                print(f"데미지 {self.damagelist[3]}")

class Lete():

    def __init__(self):

        self.damagelist = ini_read("Lete")
        #print(self.damagelist)

    def _1st_skill(self):
        for i in range(2):
            print(f"데미지 {self.damagelist[0]}") 
            

    def _2nd_skill(self):
        for i in range(3):
            print(f"데미지 {self.damagelist[1]}")

    def _3rd_skill(self): #009
        for i in range(4):
            print(f"데미지 {self.damagelist[2]}")

    def _4th_skill(self): #009
                for i in range(5):
                    print(f"데미지 {self.damagelist[3]}")

class Len():

    def __init__(self):#007
    
        self.damagelist = ini_read("Len")

    def _1st_skill(self):
        for i in range(2):
            print(f"데미지 {self.damagelist[0]}") #007

    def _2nd_skill(self):
        for i in range(3):
            print(f"데미지 {self.damagelist[1]}")

    def _3rd_skill(self): #009
        for i in range(4):
            print(f"데미지 {self.damagelist[2]}")

    def _4th_skill(self): #009
                for i in range(5):
                    print(f"데미지 {self.damagelist[3]}")

class Ark():

    def __init__(self):#007
    
        self.damagelist = ini_read("Ark")

    def _1st_skill(self):
        for i in range(2):
            print(f"데미지 {self.damagelist[0]}") #007

    def _2nd_skill(self):
        for i in range(3):
            print(f"데미지 {self.damagelist[1]}")

    def _3rd_skill(self): #009
        for i in range(4):
            print(f"데미지 {self.damagelist[2]}")

    def _4th_skill(self): #009
                for i in range(5):
                    print(f"데미지 {self.damagelist[3]}")

