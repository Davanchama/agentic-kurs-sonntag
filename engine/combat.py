from __future__ import annotations

from engine.models import Enemy, Projectile, Vec2


def apply_damage(enemy: Enemy, damage: float) -> bool:
    if not enemy.alive:
        return False
    enemy.hp -= damage
    if enemy.hp <= 0.0:
        enemy.hp = 0.0
        enemy.alive = False
        return True
    return False


def apply_slow(enemy: Enemy, factor: float, duration: float) -> None:
    if not enemy.alive or duration <= 0.0 or factor >= 1.0:
        return
    if factor < enemy.slow_factor:
        enemy.slow_factor = factor
        enemy.slow_timer = duration
    elif factor == enemy.slow_factor:
        enemy.slow_timer = max(enemy.slow_timer, duration)


def update_enemy_status(enemy: Enemy, dt: float) -> None:
    if enemy.slow_timer > 0.0:
        enemy.slow_timer = max(0.0, enemy.slow_timer - dt)
        if enemy.slow_timer == 0.0:
            enemy.slow_factor = 1.0


def resolve_projectile_hit(
    projectile: Projectile,
    impact_pos: Vec2,
    enemies: list[Enemy],
    direct_target: Enemy | None,
) -> tuple[int, int]:
    gold_earned = 0
    kills = 0

    if projectile.splash_radius > 0.0:
        for enemy in enemies:
            if not enemy.alive or enemy.reached_goal:
                continue
            if impact_pos.distance_to(enemy.position) <= projectile.splash_radius:
                killed = apply_damage(enemy, projectile.damage)
                if killed:
                    gold_earned += enemy.enemy_type.reward
                    kills += 1
                else:
                    apply_slow(enemy, projectile.slow_factor, projectile.slow_duration)
    elif direct_target is not None and direct_target.alive and not direct_target.reached_goal:
        killed = apply_damage(direct_target, projectile.damage)
        if killed:
            gold_earned += direct_target.enemy_type.reward
            kills += 1
        else:
            apply_slow(direct_target, projectile.slow_factor, projectile.slow_duration)

    projectile.active = False
    return gold_earned, kills


def advance_projectiles(
    projectiles: list[Projectile],
    enemies: list[Enemy],
    dt: float,
) -> tuple[int, int]:
    enemies_by_id = {e.id: e for e in enemies}
    total_gold = 0
    total_kills = 0

    for projectile in projectiles:
        if not projectile.active:
            continue

        target = enemies_by_id.get(projectile.target_enemy_id)
        if target is not None and target.alive and not target.reached_goal:
            projectile.last_target_position = target.position
            destination = target.position
        else:
            target = None
            destination = projectile.last_target_position

        distance = projectile.position.distance_to(destination)
        step = projectile.speed * dt

        if distance <= step or distance == 0.0:
            projectile.position = destination
            gold, kills = resolve_projectile_hit(
                projectile, destination, enemies, target
            )
            total_gold += gold
            total_kills += kills
        else:
            ratio = step / distance
            projectile.position = Vec2(
                projectile.position.x + (destination.x - projectile.position.x) * ratio,
                projectile.position.y + (destination.y - projectile.position.y) * ratio,
            )

    return total_gold, total_kills
