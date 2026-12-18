import unittest

from engine.combat import advance_projectiles, apply_damage, apply_slow, update_enemy_status
from engine.models import Enemy, EnemyType, Projectile, TowerType, Vec2


def _make_enemy_type(max_hp: float = 50.0, reward: int = 10) -> EnemyType:
    return EnemyType(
        id="scout",
        name="Scout",
        max_hp=max_hp,
        speed_tiles_per_sec=1.0,
        reward=reward,
        life_cost=1,
        radius=10,
        color="#ff0000",
    )


def _make_tower_type(
    damage: float = 20.0,
    splash_radius: float = 0.0,
    slow_factor: float = 1.0,
    slow_duration: float = 0.0,
) -> TowerType:
    return TowerType(
        id="test_tower",
        name="Test",
        cost=50,
        range_tiles=3.0,
        damage=damage,
        fire_rate=1.0,
        projectile_speed=500.0,
        splash_radius=splash_radius,
        slow_factor=slow_factor,
        slow_duration=slow_duration,
        targeting="first",
        color="#00ff00",
    )


class TestCombat(unittest.TestCase):
    def test_apply_damage_and_kill(self) -> None:
        e_type = _make_enemy_type(max_hp=30.0)
        enemy = Enemy(id=1, enemy_type=e_type, position=Vec2(0, 0), hp=30.0, max_hp=30.0)
        self.assertFalse(apply_damage(enemy, 10.0))
        self.assertEqual(enemy.hp, 20.0)
        self.assertTrue(apply_damage(enemy, 25.0))
        self.assertFalse(enemy.alive)
        self.assertEqual(enemy.hp, 0.0)

    def test_slow_applies_and_expires(self) -> None:
        e_type = _make_enemy_type()
        enemy = Enemy(id=1, enemy_type=e_type, position=Vec2(0, 0), hp=50.0, max_hp=50.0)
        apply_slow(enemy, factor=0.5, duration=2.0)
        self.assertEqual(enemy.slow_factor, 0.5)
        update_enemy_status(enemy, 1.0)
        self.assertEqual(enemy.slow_factor, 0.5)
        update_enemy_status(enemy, 1.5)
        self.assertEqual(enemy.slow_factor, 1.0)
        self.assertEqual(enemy.slow_timer, 0.0)

    def test_splash_projectile_hits_nearby_enemies(self) -> None:
        e_type = _make_enemy_type(max_hp=40.0, reward=15)
        e1 = Enemy(id=1, enemy_type=e_type, position=Vec2(100, 0), hp=40.0, max_hp=40.0)
        e2 = Enemy(id=2, enemy_type=e_type, position=Vec2(130, 0), hp=40.0, max_hp=40.0)
        e3 = Enemy(id=3, enemy_type=e_type, position=Vec2(300, 0), hp=40.0, max_hp=40.0)

        t_type = _make_tower_type(damage=40.0, splash_radius=50.0)
        proj = Projectile(
            id=1,
            source_tower_type=t_type,
            position=Vec2(90, 0),
            target_enemy_id=1,
            last_target_position=e1.position,
            speed=500.0,
            damage=40.0,
            splash_radius=50.0,
            slow_factor=1.0,
            slow_duration=0.0,
        )

        gold, kills = advance_projectiles([proj], [e1, e2, e3], dt=0.1)
        self.assertEqual(kills, 2)
        self.assertEqual(gold, 30)
        self.assertFalse(e1.alive)
        self.assertFalse(e2.alive)
        self.assertTrue(e3.alive)
        self.assertFalse(proj.active)


if __name__ == "__main__":
    unittest.main()
