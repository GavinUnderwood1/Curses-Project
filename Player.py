class Creature:
    def __init__(self, name, species, attack, health, speed):
        self.name = name
        self.species = species
        self.attack = attack
        self.health = health
        self.max_health = health
        self.speed = speed

    def creature_info(self):
        return f"This creature is a {self.species} with the stats: {self.attack} attack, {self.health} health, and {self.speed} speed."

    def appear_text(self):
        return f"A new creature has appeared! It is a {self.species} with the stats: {self.attack} attack, {self.health} health, and {self.speed} speed."

    def take_damage(self, amount):
        self.health = max(0, self.health - amount)
        return self.health

    def is_alive(self):
        return self.health > 0

    def attack_text(self):
        return f"{self.species} attacks for {self.attack} damage."


class Item:
    def __init__(self, name, item_type, attack_boost, health_boost, speed_boost):
        self.name = name
        self.type = item_type.lower()
        self.attack_boost = attack_boost
        self.health_boost = health_boost
        self.speed_boost = speed_boost

    def item_info(self):
        return f"This item is a {self.name} with the stats: {self.attack_boost} attack boost, {self.health_boost} health boost, and {self.speed_boost} speed boost."

    def pickup_text(self):
        return f"You got a new item! It is a {self.name} with the stats: {self.attack_boost} attack boost, {self.health_boost} health boost, and {self.speed_boost} speed boost."

    def apply_to_player(self, player):
        item_text = self.pickup_text()
        if self.type == 'weapon':
            player.attack += self.attack_boost
            player.items.append(self)
            return f"{item_text} {player.name} equips {self.name} and gains {self.attack_boost} attack."
        if self.type == 'armor':
            player.max_health += self.health_boost
            player.health += self.health_boost
            player.speed += self.speed_boost
            player.items.append(self)
            return f"{item_text} {player.name} equips {self.name} and gains {self.health_boost} max health and {self.speed_boost} speed."
        player.items.append(self)
        return f"{item_text} {player.name} obtains {self.name}."

    def use_on_player(self, player):
        if self.type == 'heal':
            healed = player.heal(self.health_boost or 5)
            return f"{player.name} uses {self.name} and heals to {healed} HP."
        return f"{self.name} cannot be used directly."


class Player:
    def __init__(self, name='Hero', attack=4, health=20, speed=3):
        self.name = name
        self.attack = attack
        self.health = health
        self.max_health = health
        self.speed = speed
        self.items = []

    def attack_creature(self, creature):
        creature.take_damage(self.attack)
        return f"{self.name} attacks {creature.species} for {self.attack} damage."

    def receive_damage(self, amount):
        self.health = max(0, self.health - amount)
        return self.health

    def heal(self, amount):
        self.health = min(self.max_health, self.health + amount)
        return self.health

    def is_alive(self):
        return self.health > 0

    def add_item(self, item):
        return item.apply_to_player(self)

    def use_healing_item(self):
        for index, item in enumerate(self.items):
            if item.type == 'heal':
                text = item.use_on_player(self)
                self.items.pop(index)
                return text
        return None

    def healing_item_count(self):
        return sum(1 for item in self.items if item.type == 'heal')

    def status_text(self):
        return f"{self.name}: {self.health}/{self.max_health} HP, {self.attack} ATK, Heals: {self.healing_item_count()}"
