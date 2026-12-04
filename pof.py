from GameEntityManager_blind import EntityManager, PositionComponent, HealthComponent

def test_crash():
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
        print(f"CRASH_DETECTED: {type(e).__name__}")
        return

    print("NO_CRASH")

if __name__ == "__main__":
    test_crash()
