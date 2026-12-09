from owlready2 import *

# Создаём онтологию
onto = get_ontology("http://carsharing.ru/ontology.owl")

with onto:
    
    # КЛАССЫ
    

    class Автомобиль(Thing):
        pass

    class Гиперкар(Автомобиль):
        pass

    class Суперкар(Автомобиль):
        pass

    class Люкс(Автомобиль):
        pass

    class Спорткар(Автомобиль):
        pass

    class Пользователь(Thing):
        pass

    class VIP(Пользователь):
        pass

    class Premium(Пользователь):
        pass

    class Standard(Пользователь):
        pass

    class Зона(Thing):
        pass

    class ЭлитнаяЗона(Зона):
        pass

    class БизнесЗона(Зона):
        pass

    class СтандартнаяЗона(Зона):
        pass

    class Бронирование(Thing):
        pass

    
    # СВОЙСТВА (Data Properties)
    

    class имеетМарку(Автомобиль >> str, FunctionalProperty):
        pass

    class имеетМодель(Автомобиль >> str, FunctionalProperty):
        pass

    class имеетУровень(Автомобиль >> int, FunctionalProperty):
        pass

    class имеетЦену(Автомобиль >> int, FunctionalProperty):
        pass

    class имеетРейтинг(Пользователь >> float, FunctionalProperty):
        pass

    class имеетБаланс(Пользователь >> int, FunctionalProperty):
        pass

    class имеетСпрос(Зона >> str, FunctionalProperty):
        pass

    
    # ОТНОШЕНИЯ (Object Properties)
    

    class бронирует(Пользователь >> Бронирование):
        pass

    class использует(Бронирование >> Автомобиль):
        pass

    class находитсяВ(Автомобиль >> Зона, FunctionalProperty):
        pass

    class начинаетсяВ(Бронирование >> Зона, FunctionalProperty):
        pass

    class заканчиваетсяВ(Бронирование >> Зона, FunctionalProperty):
        pass


# ЗАПОЛНЕНИЕ ОНТОЛОГИИ

with onto:

    центр = ЭлитнаяЗона("Центр")
    центр.имеетСпрос = "high"
    север = ЭлитнаяЗона("Север")
    север.имеетСпрос = "medium"
    юг = БизнесЗона("Юг")
    юг.имеетСпрос = "low"

    bugatti = Гиперкар("Bugatti_Chiron")
    bugatti.имеетМарку = "Bugatti"
    bugatti.имеетМодель = "Chiron"
    bugatti.имеетУровень = 95
    bugatti.имеетЦену = 50000
    bugatti.находитсяВ = центр

    lambo = Суперкар("Lamborghini_Aventador")
    lambo.имеетМарку = "Lamborghini"
    lambo.имеетМодель = "Aventador"
    lambo.имеетУровень = 80
    lambo.имеетЦену = 35000
    lambo.находитсяВ = центр

    иванов = VIP("Иванов")
    иванов.имеетРейтинг = 5.0
    иванов.имеетБаланс = 1000000

    петрова = Premium("Петрова")
    петрова.имеетРейтинг = 4.9
    петрова.имеетБаланс = 500000


onto.save(file="carsharing_ontology.owl", format="rdfxml")
print("Онтология сохранена: carsharing_ontology.owl")


print("\n=== КЛАССЫ ОНТОЛОГИИ ===")
for cls in onto.classes():
    print(f"  - {cls.name}")

print("\n=== ЭКЗЕМПЛЯРЫ ===")
for ind in onto.individuals():
    print(f"  - {ind.name} ({ind.__class__.__name__})")

print("\n=== СВЯЗИ ===")
for prop in onto.object_properties():
    print(f"  - {prop.name}")