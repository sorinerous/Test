from GameEntityManager_blind import EntityManager, Entity, PositionComponent, HealthComponent

def test_removal_during_iteration():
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

    print("Before update, entities:")
    for e in em.entities:
        print(f"  Entity {e.id}")

    em.update()

    print("After update, entities:")
    for e in em.entities:
        print(f"  Entity {e.id}")

    # We expect e2 to be skipped because e1 was removed.
    # In the current code:
    # entities = [e0, e1, e2, e3, e4]
    # Iteration 0: entity=e0. health=100.
    # Iteration 1: entity=e1. health=0. remove(e1). entities=[e0, e2, e3, e4].
    # Iteration 2: The iterator was at index 1 (e1). Now index 2 is e3.
    # So e2 is skipped!
    
    found_e2 = any(e.id == 2 for e in em.entities)
    if not found_e2:
        print("PoF SUCCESS: Entity 2 was skipped during iteration!")
        return True
    else:
        print("PoF FAILED: Entity 2 was not skipped.")
        return False

if __name__ == "__main__":
    import sys
    if test_removal_during_iteration():
        sys.exit(1)
    else:
        sys.exit(0)
