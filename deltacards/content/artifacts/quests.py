from deltacards.dsl.api import *


@artifact(76)
class DokiMeter(QuestArtifact):
    name = "Doki-Meter!"
    rarity = ArtifactRarity.TOKEN

    quest_goal = 15

    _complete_doki = Check(
        SELF.counter >= SELF.quest_goal
    ).to(
        GENERATE_CARD("Pink's Ghost").summon()
        >> GENERATE_CARD("Pink").to_deck()
        >> SELF.update_artifact_counter(-SELF.quest_goal)
    )

    turn_start = (
        SELF.update_artifact_counter(+1)
        >> _complete_doki
        >> Check(
            COUNT(HAND & (TEMPLATE_NAME == "Mew Mew Magic")) == 0
        ).to(
            GENERATE_CARD("Mew Mew Magic").to_hand()
        )
    )


@artifact(77)
class PowerOfFriendship(QuestArtifact):
    name = "Power of Friendship"
    rarity = ArtifactRarity.TOKEN

    quest_goal = 6

    reward_cards: Var[TargetSelector] = Var(TargetSelector)

    @on_event(CardPlayedResult)
    def on_card_played(self, res: CardPlayedResult, game, **kwargs):
        if res.player_id != self.controller_id:
            return None

        played_card = game.entity(res.card_id)
        if not isinstance(played_card, Monster):
            return None

        if not res.has_need_condition:
            return None

        if not res.need_fulfilled:
            return None

        return (
            SELF.update_artifact_counter(+1)
            >> Check(SELF.counter >= self.quest_goal).to(
                SetVar(
                    var=PowerOfFriendship.reward_cards,
                    value=(
                        (
                            CARDS_PLAYED(player=YOU)
                            & IS_MONSTER
                            & HAS_NEED_CONDITION
                            & NEED_FULFILLED
                        )
                        >> AS_TEMPLATES()
                        >> GENERATE_CARD()
                    )
                )
                >> PowerOfFriendship.reward_cards.add_keyword(FLOWERY_POWER)
                >> PowerOfFriendship.reward_cards.buff(cost=-1, attack=+1, hp=+1)
                >> AddToHandOrDeck(PowerOfFriendship.reward_cards)
                >> SELF.toggle_artifact(False)
            )
        )


@artifact(80)
class TheForbiddenPath(QuestArtifact):
    name = "The Forbidden Path"
    rarity = ArtifactRarity.TOKEN

    quest_goal = 9

    generated_card: Var[Card] = Var(Card)

    def _gain_progress(self, amount: int):
        return (
            SELF.update_artifact_counter(
                LEAST(
                    amount,
                    SELF.quest_goal - SELF.counter
                )
            )
            >> Check(
                SELF.counter >= SELF.quest_goal
            ).to(
                YOU.add_artifact(
                    ARTIFACT_BY_NAME("Shattered Rose")
                )
                >> SetVar(
                    var=self.generated_card,
                    value=GENERATE_CARD("Proceed")
                )
                >> self.generated_card.set_status(LOOP, value=2)
                >> self.generated_card.to_hand()
                >> SELF.toggle_artifact(False)
            )
        )

    @on_event(MonsterKilledResult)
    def on_monster_killed(self, res: MonsterKilledResult, game, **kwargs):
        if res.monster.controller_id != self.controller_id:
            return None

        killer = game.entity(res.killer_id)
        if not isinstance(killer, Monster):
            return None

        if res.killer.controller_id != self.controller_id:
            return None

        return self._gain_progress(1)

    @on_event(SpellCastResult)
    def on_spell_cast(self, res: SpellCastResult, game, **kwargs):
        if res.player_id != self.controller_id:
            return None

        if not res.is_played:
            return None

        if res.card.template.name != "Snowgrave":
            return None

        return self._gain_progress(9)


@artifact(91)
class BladeProphecy(QuestArtifact):
    name = "Blade Prophecy"
    rarity = ArtifactRarity.TOKEN

    quest_goal = 7

    reward_cards: Var[TargetSelector] = Var(TargetSelector)

    @on_event(AttackResolvedResult)
    def on_attack_resolved(self, res: AttackResolvedResult, game, **kwargs):
        attacker = game.entity(res.attacker_id)
        if not isinstance(attacker, Monster) or attacker.controller_id != self.controller_id:
            return None

        if res.defender_id != game.player(self.controller_id).opponent.id:
            return None

        if attacker.template.has_keyword(CHARGE):
            return None

        return (
            SELF.update_artifact_counter(+1)
            >> Check(SELF.counter >= SELF.quest_goal).to(
                SetVar(
                    var=BladeProphecy.reward_cards,
                    value=(CARD_LIBRARY & IS_SPELL & NON_TOKEN) >> RANDOM(3) >> GENERATE_CARD(),
                )
                >> BladeProphecy.reward_cards.buff(cost=-2)
                >> BladeProphecy.reward_cards.to_hand()
                >> SELF.toggle_artifact(False)
            )
        )


@artifact(92)
class RootsProphecy(QuestArtifact):
    name = "Roots Prophecy"
    rarity = ArtifactRarity.TOKEN

    quest_goal = 110

    @on_event(EntityDamagedResult)
    def on_entity_damaged(self, res: EntityDamagedResult, game, **kwargs):
        source = game.entity(res.source_id)
        if not isinstance(source, Monster) or source.controller_id != self.controller_id:
            return None

        dealt = res.amount - res.excess_damage
        if dealt <= 0:
            return None

        if isinstance(res.target_id, PlayerId):
            dealt *= 2

        return (
            SELF.update_artifact_counter(LEAST(dealt, SELF.quest_goal - SELF.counter))
            >> Check(SELF.counter >= SELF.quest_goal).to(
                (HAND & IS_MONSTER).add_keyword(HASTE)
                >> SELF.toggle_artifact(False)
            )
        )


@artifact(93)
class LancerProphecy(QuestArtifact):
    name = "Lancer Prophecy"
    rarity = ArtifactRarity.TOKEN

    quest_goal = 6

    @on_event(SpellCastResult)
    def on_spell_cast(self, res: SpellCastResult, game, **kwargs):
        if res.player_id != self.controller_id:
            return None

        if res.card.template.cost < 1:
            return None

        # Unique: the first time you cast this spell this game.
        earlier = [
            r for r in game.log
            if isinstance(r, SpellCastResult)
            and r is not res
            and r.player_id == self.controller_id
            and r.card.template.id == res.card.template.id
        ]
        if earlier:
            return None

        return (
            SELF.update_artifact_counter(+1)
            >> Check(SELF.counter >= SELF.quest_goal).to(
                ((HAND & (COST == MAXVAL(HAND, COST))) >> RANDOM(1)).buff(cost=-6)
                >> SELF.toggle_artifact(False)
            )
        )


@artifact(94)
class HeroesProphecy(QuestArtifact):
    name = "Heroes Prophecy"
    rarity = ArtifactRarity.TOKEN

    quest_goal = 5

    @on_event(CardPlayedResult)
    def on_card_played(self, res: CardPlayedResult, game, **kwargs):
        if res.player_id != self.controller_id:
            return None

        played_card = game.entity(res.card_id)
        if not isinstance(played_card, Monster) or played_card.template.cost < 9:
            return None

        if played_card.is_generated:
            return None

        return (
            SELF.update_artifact_counter(+1)
            >> Check(SELF.counter >= SELF.quest_goal).to(
                ((ENEMY_MONSTERS & (HP == MAXVAL(ENEMY_MONSTERS, HP))) >> RANDOM(1)).hit(10)
                >> SELF.toggle_artifact(False)
            )
        )


@artifact(95)
class TheDragon(QuestArtifact):
    name = "The Dragon"
    rarity = ArtifactRarity.TOKEN

    quest_goal = 6

    def turn_end(self, ctx, **kwargs):
        player = ctx.game.player(self.controller_id)
        cards_drawn = 0

        while len(player.hand) < 2 and len(player.deck) > 0:
            result = yield YOU.draw_next()

            if not result.success:
                break

            cards_drawn += 1

        if cards_drawn == 0:
            return

        yield (
            SELF.update_artifact_counter(LEAST(cards_drawn, SELF.quest_goal - SELF.counter))
            >> Check(SELF.counter >= SELF.quest_goal).to(
                GENERATE_CARD("Rude Buster").to_hand()
                >> SELF.toggle_artifact(False)
            )
        )
