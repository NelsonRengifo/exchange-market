from src.config.environment_loader import load_environment

load_environment()

from src.persistence.connection import get_db
from src.engine.exchange_manager import ExchangeManager
from src.persistence.persistence_manager import PersistenceManager
from src.cli.exchange_menu import Menu
from src.cli.login_menu import LoginMenu
from src.cli.commands import Commands
from src.cli.enums import MenuOption, LoginMenuOption
from src.models.user import User
from src.persistence.exchange_loader import ExchangeLoader


class Application:

    def __init__(self):

        self.db = get_db()
        self.persistence_manager = PersistenceManager(self.db)
        self.exchange = ExchangeManager(self.persistence_manager)
        self.exchange_menu = Menu()
        self.login_menu = LoginMenu()
        self.commands = Commands(self.exchange)
        self.users_by_username: dict[str, User] = {}
        self.user: User | None = None
        self.load_market: ExchangeLoader = ExchangeLoader()

    def run(self):

        users = self.load_market.load_market(self.db, self.exchange)

        for user in users:

            self.users_by_username[user.name] = user

        while True:

            if self.user is not None:

                self.exchange_menu.display_menu()
                option = self.exchange_menu.get_selection()

                match option:

                    case MenuOption.BUY_STOCK:
                        self.commands.buy_stock(self.user)

                    case MenuOption.SELL_STOCK:
                        self.commands.sell_stock(self.user)

                    case MenuOption.VIEW_OPEN_ORDERS:
                        self.commands.view_open_orders(self.user)

                    case MenuOption.VIEW_COMPLETED_ORDERS:
                        self.commands.view_completed_orders(self.user)

                    case MenuOption.VIEW_TRADE_HISTORY:
                        self.commands.view_trades(self.user)

                    case MenuOption.VIEW_ORDER_BOOK:
                        self.commands.view_order_book()

                    case MenuOption.CANCEL_ORDER:
                        self.commands.cancel_order(self.user)

                    case MenuOption.LOGOUT:
                        self.user = None

            else:

                self.login_menu.display_menu()
                option = self.login_menu.get_selection()

                match option:

                    case LoginMenuOption.LOGIN:
                        user_input = self.commands.get_user_name()
                        self.user = self.users_by_username.get(user_input)
    
                        if self.user is None:
                            print("\nUser not found. \n")

                    case LoginMenuOption.REGISTER:
                        user = self.commands.create_user()
                        self.persistence_manager.persist_new_user(user)
                        self.user = user
                        self.users_by_username[user.name] = user
                        print("\nAccount created.\n")
                    
                    case LoginMenuOption.EXIT:
                        break

        self.db.close()

if __name__ == "__main__":

    app = Application()
    app.run()
