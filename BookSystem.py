import json
import pathlib
from typing import List,Dict,Any

class Book:
    def __init__(self,id:int,book_name:str,author:str,press:str,condition:bool):
        self.id = id
        self.book_name = book_name
        self.author = author
        self.press = press
        self.condition = condition

    def to_dict(self):
        return {
            'id': self.id,
            'book_name': self.book_name,
            'author': self.author,
            'press': self.press,
            'condition': self.condition
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        return cls(
            id=data['id'],
            book_name=data['book_name'],
            author=data['author'],
            press=data['press'],
            condition=data['condition']
        )

    def __repr__(self):
        status = "In the library" if self.condition else "Rented out"
        return f"ID:{self.id} 《{self.book_name}》 Author:{self.author} Press:{self.press} Status:{status}"

class Library:
    def __init__(self,data_file:str = 'data.json'):
        self.data_file = pathlib.Path(data_file)
        self.books:List[Book] = []
        self.rent_record:Dict[int,str] = {}
        self._load_data()

    def _load_data(self):
        try:
            if self.data_file.exists():
                with  open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.books = [Book.from_dict(book_data) for book_data in data.get('books', [])]
                    self.rent_record = data.get('rent_record', {})
            else:
                self.books = []
                self.rent_record = {}
        except (json.JSONDecodeError,KeyError) as e:
            print(f"Error loading data: {e}, initializing empty library")
            self.books = []
            self.rent_record = {}

    def save(self):
        try:
            data = {
                'books':[book.to_dict() for book in self.books],
                'rent_record':self.rent_record
            }
            self.data_file.parent.mkdir(parents=True,exist_ok=True)
            with open(self.data_file,'w',encoding='utf-8') as f:
                json.dump(data,f,indent=4,ensure_ascii=False)
        except Exception as e:
            print(f"Error saving data: {e}")

    def add_book(self,id:int,book_name:str,author:str,press:str,condition:bool):
        if any(book.id ==id for book in self.books):
            print("The book already exists.")
            return False
        book = Book(id,book_name,author,press,condition)
        self.books.append(book)
        self.save()
        print(f"Book: {book_name} is added successfully.")
        return True

    def search(self,type:str,value:str):
        result = []
        if type =='book_name':
            result = [book for book in self.books
                       if value.lower() in book.book_name.lower()]
        elif type == 'author_name':
            result = [book for book in self.books
                       if value.lower() in book.author.lower()]
        else:
            print('Type error. Use book_name or author_name to search the book.')
        return result

    def change_info(self,id:int,type:str,data:str):
        found = False
        for book in self.books:
            if book.id == id:
                found =True
                if type == 'book_name':
                    book.book_name = data
                elif type == 'author':
                    book.author = data
                elif type == 'press':
                    book.press = data
                elif type == 'condition':
                    if data.lower() == 'true':
                        book.condition = True
                    else:
                        book.condition = False
                else:
                    print('Type error.')
                break
        if not found:
            print('The book does not exist.')

        self.save()

    def remove_book(self,id:int):
        found = False
        for book in self.books:
            if book.id == id:
                found = True
                if book.condition:
                    self.books.remove(book)
                else:
                    print('The book is rented.')
                break
        if not found:
            print('The book does not exist.')

        self.save()

    def borrow_book(self,id:int,name:str):
        for book in self.books:
            if book.id == id:
                if book.condition:
                    book.condition = False
                    self.rent_record[book.id] = name
                    self.save()
                    print(f"Book '{book.book_name}' is borrowed successfully by {name}.")
                else:
                    print('The book is already rented.')
                return

        print('The book does not exist.')

    def return_book(self,id:int):
        for book in self.books:
            if book.id == id:
                if not book.condition:
                    book.condition = True
                    if id in self.rent_record:
                        del self.rent_record[id]
                    self.save()
                    print(f"Book '{book.book_name}' is returned successfully.")
                else:
                    print('The book is already in the library.')
                return

        print('The book does not exist.')


def menu():
    print("\nWelcome to the library!")
    print("1. AddBook\n"
          "2. SearchBook\n"
          "3. ChangeInfo\n"
          "4. RemoveBook\n"
          "5. BorrowBook\n"
          "6. ReturnBook\n"
          "0. Quit\n")
    choice = input("Please input your choice: ").strip()
    return choice

def main():
    ciallo = Library()
    while True:
        choice = menu()
        if choice == '1':
            print("please input the new book's information.")
            try:
                id = input("Book's id: ")
                id = int(id)
                name = input("Book's name: ")
                author = input("Book's author: ")
                press = input("Book's press: ")
                condition = True
                ciallo.add_book(id, name, author, press, condition)
            except ValueError:
                print("Invalid input.")

        elif choice == '2':
            type = input("Please input the type you want to search through ('book_name'/'author_name'): ")
            value = input("input its value: ")
            result = ciallo.search(type,value)
            if result:
                for book in result:
                    print(book)
            else:
                print("Can't find the book.")

        elif choice == '3':
            try:
                id = int(input("Please input the id of the book: "))
                type = input("Please input the type you want to change ('book_name'/'author'/'press'/'condition')")
                data = input("The new info: ")
                ciallo.change_info(id, type, data)
            except ValueError:
                print("Invalid input.")

        elif choice == '4':
            try:
                id = input("Please input the id of the book you want to remove: ")
                id = int(id)
                ciallo.remove_book(id)
            except ValueError:
                print("Invalid input.")

        elif choice == '5':
            try:
                id = input("Please input the id of the book you want to borrow: ")
                id = int(id)
                name = input("Please input your name: ")
                ciallo.borrow_book(id, name)
            except ValueError:
                print("Invalid input.")

        elif choice == '6':
            try:
                id = input("Please input the id of the book you want to return: ")
                id = int(id)
                ciallo.return_book(id)
            except ValueError:
                print("Invalid input.")

        elif choice == '0':
            print("Thank you for using ciallo library system, see you next time.")
            break
        else:
            print("Input error!!! Please input a valid number(0/6). ")
            continue

if __name__ == "__main__":
    main()