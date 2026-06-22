from abc import ABC, abstractmethod


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name):
        self.account_number = account_number
        self.owner_name = owner_name
        self.__balance = 0

    @property
    def balance(self):
        return self.__balance

    def _set_balance(self, amount):
        self.__balance = amount

    @property
    def owner_name(self):
        return self.__owner_name

    @owner_name.setter
    def owner_name(self, name):
        self.__owner_name = " ".join(name.strip().upper().split())

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        cls.bank_name = new_name

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, owner_name, interest_rate):
        super().__init__(account_number, owner_name)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        fee = amount * 0.02
        total = amount + fee

        if total > self.balance:
            print("Số dư không đủ!")
            return

        self._set_balance(self.balance - total)

        print("Rút tiền thành công!")
        print(f"Số tiền rút: {amount:,.0f} VND")
        print(f"Phí phạt rút trước hạn (2%): {fee:,.0f} VND")
        print(f"Số dư còn lại: {self.balance:,.0f} VND")

    def apply_interest(self):
        interest = self.balance * self.interest_rate

        print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
        print(f"Số dư trước tính lãi: {self.balance:,.0f} VND")
        print(f"Lãi suất năm: {self.interest_rate * 100:.1f}%")
        print(f"Tiền lãi nhận được: +{interest:,.0f} VND")

        self._set_balance(self.balance + interest)

        print(f"Số dư mới sau khi cộng lãi: {self.balance:,.0f} VND")


class CreditAccount(BaseAccount):
    def __init__(self, account_number, owner_name, credit_limit):
        super().__init__(account_number, owner_name)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        self._set_balance(self.balance + amount)

    def withdraw(self, amount):
        if self.balance - amount < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép")

        self._set_balance(self.balance - amount)

        print("Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
        print(f"Số tiền rút: {amount:,.0f} VND")
        print(f"Số dư hiện tại: {self.balance:,.0f} VND")


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5_000_000:
            cashback = amount * 0.01
            self.deposit(cashback)

            print(
                f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!"
            )


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    pass


class VNPayGateway:
    def execute_pay(self, account, amount):
        print(
            f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}..."
        )


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(
            f"[Hệ thống Viettel Money]: Đang kết nối tới tài khoản {account.account_number}..."
        )


def process_payment(payment_gateway, account, amount):
    try:
        payment_gateway.execute_pay(account, amount)
        account.withdraw(amount)

        print("Xác thực thanh toán bằng Duck Typing thành công!")
        print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
        print(f"Số dư mới: {account.balance:,.0f} VND.")

    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")
    except Exception as e:
        print(e)


def create_account(accounts):
    print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
    print("1. Savings Account (Tài khoản Tiết kiệm)")
    print("2. Credit Account (Tài khoản Tín dụng)")
    print("3. Hybrid Account (Tài khoản Đa năng)")

    choice = input("Chọn loại tài khoản (1-3): ")

    account_number = input("Nhập số tài khoản 10 chữ số: ")

    if not BaseAccount.validate_account_number(account_number):
        print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
        return None

    owner_name = input("Nhập tên chủ tài khoản: ")

    match choice:
        case "1":
            rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
            account = SavingsAccount(account_number, owner_name, rate)
            print("\nMở tài khoản Tiết kiệm thành công!")

        case "2":
            limit = float(input("Nhập hạn mức tín dụng: "))
            account = CreditAccount(account_number, owner_name, limit)
            print("\nMở tài khoản Tín dụng thành công!")

        case "3":
            rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))
            account = HybridAccount(account_number, owner_name, rate)
            print("\nMở tài khoản Đa năng thành công!")

        case _:
            print("Lựa chọn không hợp lệ!")
            return None

    accounts.append(account)

    print(f"Chủ tài khoản: {account.owner_name}")

    return account


def show_info(account):
    if account is None:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản trước.")
        return

    print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
    print(f"Loại tài khoản: {type(account).__name__}")
    print(f"Ngân hàng: {account.bank_name}")
    print(f"Số tài khoản: {account.account_number}")
    print(f"Chủ tài khoản: {account.owner_name}")
    print(f"Số dư: {account.balance:,.0f} VND")

    if isinstance(account, SavingsAccount):
        print(f"Lãi suất: {account.interest_rate * 100:.1f}% / năm")

    if isinstance(account, CreditAccount):
        print(f"Hạn mức tín dụng: {account.credit_limit:,.0f} VND")

    print("\nMRO:")
    for cls in type(account).mro():
        print(cls.__name__)


def transaction(account):
    if account is None:
        print("Vui lòng mở tài khoản trước.")
        return

    print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
    print("1. Nạp tiền")
    print("2. Rút tiền")

    choice = input("Chọn giao dịch (1-2): ")

    amount = float(
        input("Nhập số tiền: ").replace(",", "")
    )

    match choice:
        case "1":
            account.deposit(amount)
            print("Nạp tiền thành công!")

            if isinstance(account, HybridAccount):
                account.cashback_reward(amount)

            print(f"Số dư mới: {account.balance:,.0f} VND")

        case "2":
            try:
                account.withdraw(amount)
            except Exception as e:
                print(e)

        case _:
            print("Lựa chọn không hợp lệ!")


def interest_feature(account):
    if account is None:
        print("Vui lòng mở tài khoản trước.")
        return

    if isinstance(account, (SavingsAccount, HybridAccount)):
        account.apply_interest()
    else:
        print("Tài khoản này không hỗ trợ tính lãi.")


def overloading_feature(accounts, current_account):
    if current_account is None:
        print("Vui lòng mở tài khoản trước.")
        return

    if len(accounts) < 2:
        print("Cần ít nhất 2 tài khoản trong hệ thống.")
        return

    print("\n--- DANH SÁCH TÀI KHOẢN ---")

    others = [acc for acc in accounts if acc != current_account]

    for i, acc in enumerate(others, start=1):
        print(
            f"{i}. {acc.account_number} - {acc.owner_name} ({acc.balance:,.0f} VND)"
        )

    index = int(input("Chọn tài khoản đối ứng: ")) - 1

    try:
        other = others[index]

        if current_account < other:
            print(
                "\n[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B."
            )
        else:
            print(
                "\n[Kết quả So sánh (__lt__)]: Số dư tài khoản A KHÔNG NHỎ HƠN tài khoản B."
            )

        print(
            f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {(current_account + other):,.0f} VND."
        )

    except Exception as e:
        print(e)


def payment_feature(account):
    if account is None:
        print("Vui lòng mở tài khoản trước.")
        return

    print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
    print("1. Thanh toán qua VNPay")
    print("2. Thanh toán qua Viettel Money")

    choice = input("Chọn cổng thanh toán (1-2): ")

    amount = float(
        input("Nhập số tiền hóa đơn: ").replace(",", "")
    )

    match choice:
        case "1":
            gateway = VNPayGateway()

        case "2":
            gateway = ViettelMoneyGateway()

        case _:
            print("Lựa chọn không hợp lệ!")
            return

    process_payment(gateway, account, amount)


def main():
    accounts = []
    current_account = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh")
        print("6. Thanh toán hóa đơn qua Cổng trung gian")
        print("7. Thoát chương trình")
        print("==============================================")

        choice = input("Chọn chức năng (1-7): ")

        match choice:
            case "1":
                account = create_account(accounts)
                if account:
                    current_account = account

            case "2":
                show_info(current_account)

            case "3":
                transaction(current_account)

            case "4":
                interest_feature(current_account)

            case "5":
                overloading_feature(accounts, current_account)

            case "6":
                payment_feature(current_account)

            case "7":
                print(
                    "Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!"
                )
                break

            case _:
                print("Lựa chọn không hợp lệ!")


if __name__ == "__main__":
    main()