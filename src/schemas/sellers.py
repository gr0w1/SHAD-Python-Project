from pydantic import BaseModel, Field, EmailStr

from .books import ReturnedBook

__all__ = [
    "BaseSeller",
    "PatchSeller",
    "IncomingSeller",
    "ReturnedSeller",
    "ReturnedAllSellers",
    "ReturnedOneSeller"
]


# Базовый класс "Продавец", содержащий поля, которые есть во всех классах-наследниках.
class BaseSeller(BaseModel):
    first_name: str = Field(
        min_length=2,
        max_length=50,
        strip_whitespace=True,
        pattern=r"^[A-Za-zА-Яа-яЁё -]+$"
    )

    last_name: str = Field(
        min_length=2,
        max_length=50,
        strip_whitespace=True,
        pattern=r"^[A-Za-zА-Яа-яЁё -]+$"
    )
    
    e_mail: EmailStr


# Класс для обработки входных данных для частичного обновления данных о продавце
class PatchSeller(BaseModel):
    first_name: str | None = Field(
        min_length=2,
        max_length=50,
        strip_whitespace=True,
        pattern=r"^[A-Za-zА-Яа-яЁё -]+$",
        default=None
    )

    last_name: str | None = Field(
        min_length=2,
        max_length=50,
        strip_whitespace=True,
        pattern=r"^[A-Za-zА-Яа-яЁё -]+$",
        default=None
    )

    e_mail: EmailStr | None = None


# Класс для валидации входящих данных. Не содержит id так как его присваивает БД.
class IncomingSeller(BaseSeller):
    password: str = Field(
        min_length=6,
        max_length=50,
        pattern=r"^[A-Za-z0-9@#$%&+-]+$"
    )


# Класс, валидирующий исходящие данные. Он уже содержит id
class ReturnedSeller(BaseSeller):
    id: int

# Класс для возврата массива объектов "Продавец"
class ReturnedAllSellers(BaseModel):
    sellers: list[ReturnedSeller] = Field(default_factory=list)


class ReturnedOneSeller(ReturnedSeller):
    books: list[ReturnedBook] = Field(default_factory=list)

