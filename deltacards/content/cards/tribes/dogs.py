from deltacards.dsl.api import *


DOG = HAS_TRIBE(Tribe.DOG)


@card(40)
class AnnoyingDog(Monster):
    magic = (
        GENERATE_CARD("Dog Residue").to_hand()
        >> SELF.schedule_delay_effect()
    )

    delay = Check(SELF.buffs.attack > 0).to(
        GENERATE_CARD("Dog Residue").to_hand()
    )


@card(43)
class LesserDog(Monster):
    dust = HAND.buff(cost=-1)


@card(45)
class Doggo(Monster):
    magic = SELF.schedule_delay_effect()

    delay = Check(SELF.buffs.attack > 0).to(
        FRONT(SELF).paralyze()
    )


@card(46)
class Dogamy(Monster):
    magic = Check(ALLY_MONSTERS & (TEMPLATE_NAME == "Dogaressa")).to(
        (HAND & DOG).buff(attack=+2, hp=+2)
    )


@card(47)
class Dogaressa(Monster):
    magic = Check(ALLY_MONSTERS & (TEMPLATE_NAME == "Dogamy")).to(
        SELF.buff(attack=+2, hp=+3)
        >> SELF.add_keyword(TAUNT)
        >> SELF.set_status(DODGE, value=SELF.status(DODGE) + 1)
    )


@card(48)
class GreaterDog(Monster):
    magic = Check(HAND & DOG).to(
        SELF.buff(hp=+3)
    )


@card(349)
class DogResidue(Monster):
    turn_end = Check(SELF.buffs.attack > 0).to(
        SELF.add_keyword(TAUNT)
    )


@card(442)
class SandDog(Monster):
    magic = (SELF >> EXACT_COPY()).summon()


@card(525)
class TooManyDogs(Monster):
    magic = Check(~EXISTS(HAND & (TEMPLATE_ID == SELF.template_id))).to(
        FillHand(YOU, CARD_BY_NAME("Dog Residue"))
    )


@card(528)
class RopeDog(Monster):
    last_refresh_turn: StateVar[int | None] = StateVar(default=None)

    synergy = SELF.buff(attack=+2) >> SELF.add_keyword(HASTE)

    @on_event(AttackResolvedResult)
    def on_attack_resolved(self, res: AttackResolvedResult, game, **kwargs):
        if res.attacker_id != self.id:
            return None

        if res.attacker_dead:
            return None

        defender = game.entity(res.defender_id)
        if not isinstance(defender, Monster):
            return None

        return OncePerTurn(
            RopeDog.last_refresh_turn,
            SELF.refresh_attacks()
            >> SELF.add_keyword(HASTE),
        )


@card(1036)
class Doge(Monster):
    drawn_id: StateVar[int] = StateVar(default=0)
    draw_result: Var[StepResult] = Var(StepResult)

    _drawn = RESOLVE_ENTITY(drawn_id)

    magic = YOU.draw(
        ((DECK & HAS_TRIBE(Tribe.DOG)) >> MAX(COST)).first()
    ).store_result(draw_result).to(
        SetEntityState(state_var=drawn_id, value=draw_result.card_id)
    )

    # Only buffs and positive effects, never a higher cost or less ATK or HP
    dust = Check(drawn_id != 0).to(
        _drawn.buff(
            cost=LEAST(SELF.buffs.cost, 0),
            attack=GREATEST(SELF.buffs.attack, 0),
            hp=GREATEST(SELF.buffs.max_hp, 0)
        )
        >> Check(SELF & HAS_KEYWORD(TAUNT)).to(_drawn.add_keyword(TAUNT))
        >> Check(SELF & HAS_KEYWORD(CANDY)).to(_drawn.add_keyword(CANDY))
        >> Check(SELF & HAS_KEYWORD(CHARGE)).to(_drawn.add_keyword(CHARGE))
        >> Check(SELF & HAS_KEYWORD(HASTE)).to(_drawn.add_keyword(HASTE))
        >> Check(SELF & HAS_KEYWORD(DARKSPAWN)).to(_drawn.add_keyword(DARKSPAWN))
        >> Check(SELF & HAS_KEYWORD(TRANSPARENCY)).to(_drawn.add_keyword(TRANSPARENCY))
        >> Check(SELF & HAS_KEYWORD(ARMOR)).to(_drawn.add_keyword(ARMOR))
        >> Check(SELF & HAS_KEYWORD(INVULNERABLE)).to(_drawn.add_keyword(INVULNERABLE))
        >> Check(SELF & HAS_KEYWORD(FLOWERY_POWER)).to(_drawn.add_keyword(FLOWERY_POWER))
        >> Check(SELF.status(DODGE) > 0).to(
            _drawn.set_status(DODGE, value=_drawn.status(DODGE) + SELF.status(DODGE))
        )
    )
