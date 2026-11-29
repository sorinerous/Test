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
    def __init__(self, entity_id):
        self.id = entity_id
        self.components = {}
        # FIX 1: Use weakref to avoid circular reference preventing GC
        self.manager = None 

    def add_component(self, component):
        self.components[type(component)] = component

    def get_component(self, component_type):
        return self.components.get(component_type)

class EntityManager:
    def __init__(self):
        self.entities = []

    def create_entity(self):
        entity_id = len(self.entities)
        entity = Entity(entity_id)
        # FIX 1: Establish a weak reference to the manager
        entity.manager = weakref.ref(self)
        self.entities.append(entity)
        return entity

    def update(self):
        """
        Updates all entities and removes those that are 'dead'.
        """
        print(f"Updating {len(self.entities)} entities...")
        
        # FIX 2: Avoid iterator invalidation by iterating over a copy or using a filter
        # We use a list comprehension to keep only alive entities
        self.entities = [e for e in self.entities if self._is_alive(e)]

    def _is_alive(self, entity):
        """Helper to determine if an entity should stay in the manager."""
        health = entity.get_component(HealthComponent)
        if health and health.hp <= 0:
            print(f"Entity {entity.id} died. Removing...")
            return False
        return True

    def _sync_positions(self):
        for entity in self.entities:
            pos = entity.get_component(PositionComponent)
            # FIX 3: Check if pos is not None before accessing attributes
            if pos:
                print(f"Entity {entity.id} is at {pos.x}, {pos.y}")
            else:
                print(f"Entity {entity.id} has no position.")

    def process_frame(self):
        """Main entry point for a game frame."""
        self.update()
        self._sync_positions()

# --- Test Execution ---
if __name__ == "__main__":
    em = EntityManager()

    # Setup: Create 5 entities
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
        em.process_frame()
    except Exception as e:
        print(f"CRASH DETECTED: {e}")
