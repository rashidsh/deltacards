from deltacards.dsl.api import *


def _lose_counter_and_expire_at_zero():
    return (
        SELF.update_enchantment_counter(-1)
        >> Check(SELF.counter == 0).to(
            SELF.expire_enchantment()
        )
    )


@enchantment('blue-bones')
class BlueBones(Enchantment):
    name = "Blue Bones"

    @on_event(AttackResolvedResult)
    def on_attack_resolved(self, res: AttackResolvedResult, game, **kwargs):
        if res.attacker.slot_id != self.slot_id:
            return None

        attacker = game.entity(res.attacker_id)
        if not isinstance(attacker, Monster):
            return None

        return (
            attacker.actions.hit(5)
            >> SELF.expire_enchantment()
        )


@enchantment('x')
class XEnchantment(Enchantment):
    name = "X"

    turn_end = YOU.hit(1)

    @on_event(MonsterSummonedResult)
    def on_monster_summoned(self, res: MonsterSummonedResult, game, **kwargs):
        if res.monster.slot_id != self.slot_id:
            return None

        return SELF.transform_enchantment(
            ENCHANTMENT_BY_NAME("O")
        )


@enchantment('a')
class AEnchantment(Enchantment):
    name = "A"

    turn_end = YOU.hit(1)

    @on_event(MonsterSummonedResult)
    def on_monster_summoned(self, res: MonsterSummonedResult, game, **kwargs):
        if res.monster.slot_id != self.slot_id:
            return None

        return SELF.transform_enchantment(
            ENCHANTMENT_BY_NAME("X")
        )


@enchantment('o')
class OEnchantment(Enchantment):
    name = "O"

    turn_end = Check(
        COUNT(
            ALLY_SLOTS
            & SLOT_HAS_ENCHANTMENT("O")
        ) == 4
    ).to(
        ALLY_ENCHANTMENTS.expire_enchantment()
    )

    @on_event(MonsterSummonedResult)
    def on_monster_summoned(self, res: MonsterSummonedResult, game, **kwargs):
        if res.monster.slot_id != self.slot_id:
            return None

        return SELF.transform_enchantment(
            ENCHANTMENT_BY_NAME("A")
        )


@enchantment('green-tile')
class GreenTile(Enchantment):
    name = "Green Tile"

    @on_event(MonsterSummonedResult)
    def on_monster_summoned(self, res: MonsterSummonedResult, game, **kwargs):
        if not res.is_played:
            return None

        if res.monster.slot_id != self.slot_id:
            return None

        return (
            GENERATE_CARD("Papyrus Statue", controller=OPPONENT).summon(controller=OPPONENT)
            >> SELF.expire_enchantment()
        )


@enchantment('yellow-tile')
class YellowTile(Enchantment):
    name = "Yellow Tile"

    @on_event(MonsterSummonedResult)
    def on_monster_summoned(self, res: MonsterSummonedResult, game, **kwargs):
        if not res.is_played:
            return None

        if res.monster.slot_id != self.slot_id:
            return None

        return (
            (
                ALLY_MONSTERS
                & (ID != res.monster_id)
            ).hit(3)
            >> SELF.expire_enchantment()
        )


@enchantment('purple-tile')
class PurpleTile(Enchantment):
    name = "Purple Tile"

    @on_event(MonsterSummonedResult)
    def on_monster_summoned(self, res: MonsterSummonedResult, game, **kwargs):
        if not res.is_played:
            return None

        if res.monster.slot_id != self.slot_id:
            return None

        return (
            RESOLVE_ENTITY(res.monster_id).summon(controller=OPPONENT)
            >> SELF.expire_enchantment()
        )


@enchantment('orange-tile')
class OrangeTile(Enchantment):
    name = "Orange Tile"

    @on_event(MonsterSummonedResult)
    def on_monster_summoned(self, res: MonsterSummonedResult, game, **kwargs):
        if not res.is_played:
            return None

        if res.monster.slot_id != self.slot_id:
            return None

        return (
            (OPPONENT.draw_next() * 3)
            >> SELF.expire_enchantment()
        )


@enchantment('the-flame')
class TheFlame(Enchantment):
    name = "The Flame"

    turn_end = YOU.hit(2)

    @on_event(MonsterSummonedResult)
    def on_monster_summoned(self, res: MonsterSummonedResult, game, **kwargs):
        if not res.is_played:
            return None

        if res.monster.slot_id != self.slot_id:
            return None

        return (
            RESOLVE_ENTITY(res.monster_id).hit(2)
            >> SELF.expire_enchantment()
        )


@enchantment('scattering-dust')
class ScatteringDust(Enchantment):
    name = "Scattering Dust"
    initial_counter = 2

    @on_event(MonsterKilledResult)
    def on_monster_killed(self, res: MonsterKilledResult, game, **kwargs):
        if res.monster.slot_id != self.slot_id:
            return None

        if res.monster.template.name == "Pile of Dust":
            return None

        if game.turn_player.id == self.controller_id:
            return None

        return (
            GENERATE_CARD("Pile of Dust").summon(pos=res.monster.pos)
            >> _lose_counter_and_expire_at_zero()
        )


@enchantment('incinerator')
class Incinerator(Enchantment):
    name = "Incinerator"
    initial_counter = 5

    @on_event(MonsterSummonedResult)
    def on_monster_summoned(self, res: MonsterSummonedResult, game, **kwargs):
        if not res.is_played:
            return None

        if res.monster.slot_id != self.slot_id:
            return None

        other_ally_monsters = (
            ALLY_MONSTERS
            & (ID != res.monster_id)
        )

        return Check(
            EXISTS(other_ally_monsters)
        ).to(
            RESOLVE_ENTITY(res.monster_id).kill().to(
                (
                    other_ally_monsters
                    >> RANDOM(1)
                ).buff(attack=+1, hp=+1)
                >> _lose_counter_and_expire_at_zero()
            )
        )


@enchantment('the-cure')
class TheCure(Enchantment):
    name = "The Cure"

    turn_end = Check(
        EXISTS(THIS_SLOT_MONSTER)
    ).to(
        THIS_SLOT_MONSTER.remove_negative_effects()
        >> THIS_SLOT_MONSTER.add_keyword(KR)
    )


@enchantment('gersons-hammer')
class GersonsHammer(Enchantment):
    name = "Gerson's Hammer"

    last_refresh_turn: StateVar[int | None] = StateVar(default=None)

    def iter_modifiers(self, game):
        slot = game.entity(self.slot_id)

        def applies(q: DamageQuery) -> bool:
            return (
                isinstance(q.source, Monster)
                and q.source.id == slot.monster_id
                and isinstance(q.target, Monster)
            )

        yield IntModifier(
            kind=ModKind.DAMAGE,
            layer=DamageLayer.ADD,
            source=self,
            description="The monster here deals 1 more DMG to monsters",
            applies=applies,
            apply=lambda damage, q: damage + 1,
        )

    @on_event(AttackResolvedResult)
    def on_attack_resolved(self, res: AttackResolvedResult, game, **kwargs):
        if res.attacker.slot_id != self.slot_id or res.attacker_dead:
            return None

        attacker = RESOLVE_ENTITY(res.attacker_id)
        return OncePerTurn(
            GersonsHammer.last_refresh_turn,
            attacker.add_keyword(HASTE) >> attacker.refresh_attacks(),
        )

    @on_event(MonsterKilledResult)
    def on_monster_killed(self, res: MonsterKilledResult, game, **kwargs):
        if res.monster.slot_id != self.slot_id:
            return None

        slot = game.entity(self.slot_id)
        return (
            (RESOLVE_ENTITY(res.monster_id) >> EXACT_COPY()).summon(
                controller=YOU,
                pos=slot.pos,
                hp=res.monster.max_hp,
            )
            >> SELF.expire_enchantment()
        )


@enchantment('soil')
class Soil(Enchantment):
    name = "Soil"

    turn_end = Check(
        ~EXISTS(THIS_SLOT_MONSTER)
    ).to(
        GENERATE_CARD("Green Clover").summon(pos=SLOT_OF(SELF).pos)
    )


@enchantment('gathering-steam')
class GatheringSteam(Enchantment):
    name = "Gathering Steam"

    turn_end = SELF.update_enchantment_counter(+1)

    @on_event(MonsterSummonedResult)
    def on_monster_summoned(self, res: MonsterSummonedResult, game, **kwargs):
        if not res.is_played:
            return None

        if res.monster.slot_id != self.slot_id:
            return None

        return (
            RESOLVE_ENTITY(res.monster_id).add_keyword(HASTE)
            >> RESOLVE_ENTITY(res.monster_id).buff(attack=SELF.counter // 2)
            >> SELF.expire_enchantment()
        )


@enchantment('photo-shoot')
class PhotoShoot(Enchantment):
    name = "Photo Shoot"

    copied_card: Var[Card] = Var(Card)

    def turn_end(self, ctx, **kwargs):
        game = ctx.game
        player = game.player(self.controller_id)
        photo_shoots = [
            enchantment
            for pos in range(player.board.MAX_CARDS)
            if (enchantment := game.enchantment_on_slot(game.board_slot(player, pos))) is not None
            and enchantment.name == self.name
        ]

        def monster_on(enchantment):
            monster_id = game.entity(enchantment.slot_id).monster_id
            return game.entity(monster_id) if monster_id is not None else None

        monsters = [monster_on(e) for e in photo_shoots]
        if not all(m is not None and m.template.rarity is not CardRarity.DETERMINATION for m in monsters):
            return

        here = monster_on(self)
        if here.template_name != "Shuttah":
            yield (
                SetVar(var=PhotoShoot.copied_card, value=THIS_SLOT_MONSTER >> COPY())
                >> PhotoShoot.copied_card.buff(cost=-1)
                >> PhotoShoot.copied_card.to_hand()
            )

        yield SELF.expire_enchantment()
