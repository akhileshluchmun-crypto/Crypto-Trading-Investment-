assets = {
    "Bitcoin": 5000,
    "Ethereum": 3000,
    "Gold": 1800,
    "Silver": 25
}
class Asset:
    def __init__(self, name, quantity):
        self.name = name
        self.price = assets.get(name, 0)
        self.quantity = quantity

    def get_value(self):
      return self.quantity * self.price