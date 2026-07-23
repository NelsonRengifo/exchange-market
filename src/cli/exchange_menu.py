from src.cli.enums import MenuOption


class Menu:

    def display_menu(self):

        print("\n====== Exchange =======\n")
        print("1. Buy Stock")
        print("2. Sell Stock")
        print("3. View Open Orders")
        print("4. View Completed Orders")
        print("5. View Trades")
        print("6. View Order Book")
        print("7. Cancel Order")
        print("8. Logout\n")

    def get_selection(self) -> MenuOption:

        user_input = input("Choice: ")

        user_input = int(user_input)   # Raises ValueError if not valid num

        return MenuOption(user_input)  # Raises ValueError if not found
