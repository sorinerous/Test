import time
import weakref

class Component:
    def __init__(self, name):
        self.name = name

class PositionComponent(Component):
    def __init__(self, x, y):
        super().__init__("Position")
        self.x = x
        self.y = y

class HealthComponent(Component):
    def __init__(self, hp):
        super().__init__("Health")
        self.hp = hp

class Entity:
    def __init__(self, entity_id, manager):
        self.id = entity_id
        self.components = {}
        # FIX BUG-04: Use weakref to prevent circular reference with EntityManager
        self.manager = weakref.proxy(manager) 

    def add_component(self, component):
        self.components[type(component)] = component

    def get_component(self, component_type):
        return self.components.get(component_type)

class EntityManager:
    def __init__(self):
        self.entities = []
        # FIX BUG-03: Monotonically increasing counter for unique IDs
        self._next_id = 0

    def create_entity(self):
        entity_id = self._next_id
        self._next_id += 1
        entity = Entity(entity_id, self)
        self.entities.append(entity)
        return entity

    def update(self):
        print(f"Updating {len(self.entities)} entities...")
        
        # FIX BUG-01: Avoid removing from list while iterating
        dead_entities = [e for e in self.entities if e.get_component(HealthComponent) and e.get_component(HealthComponent).hp <= 0]
        for entity in dead_entities:
            print(f"Entity {entity.id} died. Removing...")
        
        self.entities = [e for e in self.entities if e not in dead_entities]

        self._sync_positions()

    def _sync_positions(self):
        for entity in self.entities:
            pos = entity.get_component(PositionComponent)
            # FIX BUG-02: Check if component exists before accessing attributes
            if pos:
                print(f"Entity {entity.id} is at {pos.x}, {pos.y}")

if __name__ == "__main__":
    em = EntityManager()

    e0 = em.create_entity()
    e0.add_component(PositionComponent(0, 0))
    e0.add_component(HealthComponent(100))

    e1 = em.create_entity()
    e1.add_component(PositionComponent(10, 10))
    e1.add_component(HealthComponent(0))

    e2 = em.create_entity()
    e2.add_component(PositionComponent(20, 20))
    e2.add_component(HealthComponent(0))

    e3 = em.create_entity()
    e3.add_component(PositionComponent(30, 30))
    e3.add_component(HealthComponent(100))

    e4 = em.create_entity()
    e4.add_component(HealthComponent(100))

    try:
        em.update()
    except Exception as e:
        print(f"CRASH DETECTED: {e}")
