from deltacards.dsl.api import *


@card(263)
class Kris(Monster):
    last_refresh_turn: StateVar[int | None] = StateVar(default=None)
    drawn_monster: Var[Card] = Var(Card)

    @on_event(AttackDeclaredResult)
    def on_attack_declared(self, res: AttackDeclaredResult, game, **kwargs):
        if res.attacker_id != self.id:
            return None

        defender = game.entity(res.defender_id)
        if not isinstance(defender, Monster):
            return None

        return (
            SELF.buff(attack=+1, hp=+1)
            >> defender.actions.silence()
            >> SetVar(var=Kris.drawn_monster, value=(DECK & IS_MONSTER).first())
            >> YOU.draw(Kris.drawn_monster).to(
                # Only buffs: a higher cost, or less ATK or HP, isn't passed on
                Kris.drawn_monster.buff(
                    cost=LEAST(SELF.buffs.cost, 0),
                    attack=GREATEST(SELF.buffs.attack, 0),
                    hp=GREATEST(SELF.buffs.max_hp, 0)
                )
            )
        )

    # This can attack twice per turn.
    @on_event(AttackResolvedResult)
    def on_attack_resolved(self, res: AttackResolvedResult, game, **kwargs):
        if res.attacker_id != self.id or res.attacker_dead:
            return None

        # On the turn it's played it only had Haste (lost when attacking), so it keeps that limit.
        refresh = SELF.refresh_attacks()
        if self.age == 0:
            refresh = refresh >> SELF.add_keyword(HASTE)

        return OncePerTurn(Kris.last_refresh_turn, refresh)


@card(505)
class SoullessKris(Monster):
    magic = YOU.add_artifact(
        ARTIFACT_BY_NAME("Dark Fountain")
    ).to(
        YOU.artifact("Dark Fountain").update_artifact_counter(
            COUNT_DISTINCT(
                CARDS_PLAYED(player=YOU) & NON_TOKEN,
                TEMPLATE_ID
            )
        )
    )


@card(518)
class TheVessel(Monster):
    copied_card: Var[Card] = Var(Card)

    _last_card_played = (
        (
            CARDS_PLAYED(player=YOU)
            & NON_TOKEN
            & (TEMPLATE_ID != SELF.template_id)
        ).last()
        >> AS_CARDS()
    )

    magic = (
        SELF.turn_into(GENERATE_CARD("True Vessel"))
        >> (LOOP_COPY & HAND).to_deck()
        >> SetVar(var=copied_card, value=_last_card_played >> COPY())
        >> copied_card.to_hand()
    )


@card(717)
class SpamtonNEO(Monster):
    magic = OPPONENT.add_artifact(ARTIFACT_BY_NAME("FREE KROMER"))


@card(794)
class GIGAQueen(Monster):
    magic = (
        YOU.choose(
            (
                CARD_LIBRARY
                & HAS_TRIBE(Tribe.GIGA_ATTACK)
                & ~HAS_TRIBE(Tribe.ALL)
                & ~IN_HISTORY(SPELLS_CAST(player=YOU))
            ) >> GENERATE_CARD()
        ).to(
            CHOICE_SELECTED.to_hand()
        )
        >> YOU.add_artifact(ARTIFACT_BY_NAME("Imminent Showdown"))
    )


@card(901)
class Titan(Monster):
    magic = YOU.add_artifact(ARTIFACT_BY_NAME("Constricting Darkness"))


@card(935)
class RoaringKnight(Monster):
    damage_not_dealt: Var[int] = Var(int, default=0)
    hit_result: Var[StepResult] = Var(StepResult)
    monster: Var[TargetSelector] = Var(TargetSelector)

    magic = (
        OPPONENT.hit(12)
        >> ForEach(
            ENEMY_MONSTERS,
            var=monster,
            effect=(
                monster.hit(12).store_result(hit_result).to(
                    SetVar(
                        var=damage_not_dealt,
                        value=damage_not_dealt + hit_result.excess_damage
                    ),
                    else_=SetVar(
                        var=damage_not_dealt,
                        value=damage_not_dealt + 12
                    )
                )
            )
        )
        >> Check((damage_not_dealt // 10) > 0).to(
            GENERATE_CARD("Black Knife", controller=OPPONENT).to_deck(
                controller=OPPONENT,
                pos=RANGE(1, COUNT(OPPONENT_DECK) + 1) >> RANDOM(1)
            ) * (damage_not_dealt // 10)
        )
    )


@card(955)
class HammerOfJustice(Monster):
    targets = ALLY_MONSTERS

    magic = (
        TARGET.buff(attack=+3, hp=+3)
        >> TARGET.add_keyword(HASTE)
        >> SLOT_OF(TARGET).enchant(
            ENCHANTMENT_BY_NAME("Gerson's Hammer")
        )
    )


@card(977)
class Pink(Monster):
    game_start = YOU.add_artifact(
        ARTIFACT_BY_NAME("Doki-Meter!")
    )


@card(986)
class Flowery(Monster):
    game_start = YOU.add_artifact(
        ARTIFACT_BY_NAME("Power of Friendship")
    )

    magic = GENERATE_CARD("Our OMEGA").to_hand()

    @on_event(AttackResolvedResult)
    def on_attack_resolved(self, res: AttackResolvedResult, game, **kwargs):
        if res.attacker_id != self.id:
            return None

        if not res.defender_dead:
            return None

        defender = game.entity(res.defender_id)
        if not isinstance(defender, Monster):
            return None

        return GENERATE_CARD("Our OMEGA").to_hand()


@card(993)
class LostNoelle(Monster):
    other_ally_monsters: Var[TargetSelector] = Var(TargetSelector)
    generated_cards: Var[TargetSelector] = Var(TargetSelector)

    game_start = YOU.add_artifact(
        ARTIFACT_BY_NAME("The Forbidden Path")
    )

    magic = (
        SetVar(
            var=other_ally_monsters,
            value=ALLY_MONSTERS & ~SELF
        )
        >> other_ally_monsters.kill()
        >> SetVar(
            var=generated_cards,
            value=GENERATE_CARD(
                "Ice Crystal",
                count=COUNT(other_ally_monsters)
            )
        )
        >> generated_cards.set_stats(cost=2)
        >> generated_cards.to_hand()
    )


@card(688)
class Ultimathrash(Monster):
    game_start = YOU.add_artifact(
        ARTIFACT_BY_NAME("Ultimate Fusion")
    )
