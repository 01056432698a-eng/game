with open("Lete.ini", 'r', encoding= 'utf-8') as f:
    damage = f.readlines()
    damage = [int(i) for i in damage]
print(damage)