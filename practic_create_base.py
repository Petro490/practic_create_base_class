class Account:
    def __init__(self, account_holder, initial_balance=0):
        self.account_holder = account_holder
        # Защита от создания счета с отрицательным начальным балансом
        if initial_balance >= 0:
            self.__balance = initial_balance
        else:
            print("Ошибка: начальный баланс не может быть отрицательным. Установлено значение 0.")
            self.__balance = 0

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount
            print(f"Счет пополнен на {amount}. Текущий баланс: {self.__balance}.")
        else:
            print("Ошибка: сумма пополнения должна быть больше нуля.")

    def withdraw(self, amount):
        if amount <= 0:
            print("Ошибка: сумма снятия должна быть больше нуля.")
        elif amount > self.__balance:
            print(f"Ошибка: недостаточно средств для снятия {amount}. Доступно: {self.__balance}.")
        else:
            self.__balance -= amount
            print(f"Со счета снято {amount}. Текущий баланс: {self.__balance}.")

    def get_balance(self):
        return self.__balance

    def __str__(self):
        return f"Владелец счета: {self.account_holder} | Текущий баланс: {self.__balance}"


# --- Тестовый код ---
if __name__ == "__main__":
    # Создаем объект класса Account
    my_account = Account("Иван Иванов")
    print(my_account)
    print("-" * 40)

    # 1. Пополняем счет на сумму 500
    my_account.deposit(500)

    # 2. Снимаем сумму 200
    my_account.withdraw(200)

    # 3. Пробуем снять сумму больше текущего баланса (400)
    my_account.withdraw(400)

    # Дополнительная проверка некорректного ввода
    my_account.deposit(-50)
    print("-" * 40)

    # Выводим итоговую информацию о счете через __str__()
    print(my_account)

class Account:
    def __init__(self, account_holder, initial_balance=0):
        self.account_holder = account_holder
        if initial_balance >= 0:
            self.__balance = initial_balance
        else:
            print("Ошибка: начальный баланс не может быть отрицательным. Установлено значение 0.")
            self.__balance = 0

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount
            print(f"Счет пополнен на {amount}. Текущий баланс: {self.__balance}.")
        else:
            print("Ошибка: сумма пополнения должна быть больше нуля.")

    def withdraw(self, amount):
        if amount <= 0:
            print("Ошибка: сумма снятия должна быть больше нуля.")
        elif amount > self.__balance:
            print(f"Ошибка: недостаточно средств для снятия {amount}. Доступно: {self.__balance}.")
        else:
            self.__balance -= amount
            print(f"Со счета снято {amount}. Текущий баланс: {self.__balance}.")

    def get_balance(self):
        return self.__balance

    def __str__(self):
        return f"Владелец счета: {self.account_holder} | Текущий баланс: {self.__balance}"


class SavingsAccount(Account):
    def __init__(self, account_holder, interest_rate, initial_balance=0):
        # Вызываем конструктор родительского класса Account
        super().__init__(account_holder, initial_balance)
        self.interest_rate = interest_rate

    def add_interest(self):
        # Получаем текущий баланс через публичный геттер родительского класса
        current_balance = self.get_balance()
        interest = current_balance * self.interest_rate / 100

        if interest > 0:
            # Увеличиваем баланс через метод deposit() родительского класса
            self.deposit(interest)
            print(f"Interest added: {interest}")
        else:
            print("Проценты не начислены: баланс равен нулю или ставка некорректна.")

    def __str__(self):
        # Дополняем строковое представление родителя информацией о ставке
        return f"{super().__str__()} | Процентная ставка: {self.interest_rate}%"


# --- Тестовый код ---
if __name__ == "__main__":
    # Создаем сберегательный счет со ставкой 5%
    savings = SavingsAccount("Анна Смирнова", interest_rate=5)
    print(savings)
    print("-" * 55)

    # 1. Пополняем счет на сумму 1000
    savings.deposit(1000)

    # 2. Начисляем проценты (5% от 1000 = 50.0)
    savings.add_interest()
    print("-" * 55)

    # 3. Выводим итоговую информацию о счете
    print(savings)

class Account:
    def __init__(self, account_holder, initial_balance=0):
        self.account_holder = account_holder
        if initial_balance >= 0:
            self.__balance = initial_balance
        else:
            print("Ошибка: начальный баланс не может быть отрицательным. Установлено значение 0.")
            self.__balance = 0

    def deposit(self, amount):
        if amount > 0:
            self.__balance += amount
            print(f"Счет пополнен на {amount}. Текущий баланс: {self.__balance}.")
        else:
            print("Ошибка: сумма пополнения должна быть больше нуля.")

    def withdraw(self, amount):
        if amount <= 0:
            print("Ошибка: сумма снятия должна быть больше нуля.")
        elif amount > self.__balance:
            print(f"Ошибка: недостаточно средств для снятия {amount}. Доступно: {self.__balance}.")
        else:
            self.__balance -= amount
            print(f"Со счета снято {amount}. Текущий баланс: {self.__balance}.")

    def _change_balance(self, delta):
        # Защищенный метод для внутреннего изменения баланса классами-наследниками
        self.__balance += delta

    def get_balance(self):
        return self.__balance

    def __str__(self):
        return f"Владелец счета: {self.account_holder} | Текущий баланс: {self.__balance}"


class BusinessAccount(Account):
    def __init__(self, account_holder, overdraft_limit, initial_balance=0):
        super().__init__(account_holder, initial_balance)
        self.overdraft_limit = overdraft_limit

    def withdraw(self, amount):
        if amount <= 0:
            print("Ошибка: сумма снятия должна быть больше нуля.")
            return

        current_balance = self.get_balance()

        # Если собственных средств хватает, используем стандартный метод родителя
        if amount <= current_balance:
            super().withdraw(amount)
        # Если собственных средств не хватает, но укладываемся в лимит овердрафта
        elif amount <= current_balance + self.overdraft_limit:
            self._change_balance(-amount)
            print(f"Withdrawn using overdraft: {amount}")
        # Если сумма превышает баланс + овердрафт
        else:
            print("Exceeds overdraft limit")

    def __str__(self):
        return f"{super().__str__()} | Лимит овердрафта: {self.overdraft_limit}"


# --- Тестовый код ---
if __name__ == "__main__":
    # Создаем бизнес-счет с лимитом овердрафта 1000
    business = BusinessAccount("ООО Ромашка", overdraft_limit=1000)
    print(business)
    print("-" * 60)

    # 1. Пополняем счет на 500
    business.deposit(500)

    # 2. Снимаем 200 (в пределах собственного баланса)
    business.withdraw(200)
    print(f"Баланс после обычного снятия: {business.get_balance()}")

    # 3. Снимаем 1000 (используем овердрафт: 300 своих + 700 заемных = -700 на балансе)
    business.withdraw(1000)
    print(f"Баланс после снятия с овердрафтом: {business.get_balance()}")

    # 4. Пробуем снять 500 (доступно только 300 до лимита -1000 -> превышение)
    business.withdraw(500)
    print("-" * 60)

    # Выводим итоговую информацию о счете
    print(business)