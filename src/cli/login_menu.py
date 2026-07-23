from src.cli.enums import LoginMenuOption

class LoginMenu:

    def display_menu(self):

        print("\n====== Login =======\n")
        print("1. Login")
        print("2. Register")
        print("3. Server Metrics")
        print("4. Exit\n")


    def get_selection(self) -> LoginMenuOption:

        user_input = input("Choice: ")

        user_input = int(user_input)   # Raises ValueError if not valid num

        return LoginMenuOption(user_input)  # Raises ValueError if not found