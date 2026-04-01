"""
掼蛋游戏引擎
"""
from typing import List, Optional, Tuple, Callable
from guandan.card import Card, Rank
from guandan.deck import Deck
from guandan.player import Player
from guandan.agent import GuandanAgent, AgentAnalyzer
from guandan.hand_type import HandType, HandCategory, identify_hand


class GameEvent:
    """游戏事件"""
    def __init__(self, event_type: str, player_id: int, data: dict):
        self.event_type = event_type
        self.player_id = player_id
        self.data = data

    def __repr__(self):
        return f"[{self.event_type}] P{self.player_id}: {self.data}"


class GuandanGame:
    """掼蛋游戏主引擎"""

    LEVEL_ORDER = [
        Rank.TWO, Rank.THREE, Rank.FOUR, Rank.FIVE, Rank.SIX,
        Rank.SEVEN, Rank.EIGHT, Rank.NINE, Rank.TEN,
        Rank.JACK, Rank.QUEEN, Rank.KING, Rank.ACE,
    ]

    def __init__(self, team_levels: Tuple[int, int] = (0, 0),
                 verbose: bool = True):
        self.team_levels = list(team_levels)
        self.verbose = verbose
        self.players: List[Player] = []
        self.agents: List[GuandanAgent] = []
        self.events: List[GameEvent] = []
        self.current_player: int = 0
        self.finish_order: List[int] = []
        self.hand_count: int = 0
        self.tricks_played: int = 0

        self._init_players()

    def _init_players(self):
        names = ["南(AI-S)", "西(AI-W)", "北(AI-N)", "东(AI-E)"]
        for i in range(4):
            team = i % 2
            self.players.append(Player(i, names[i], team))

    def get_current_level_rank(self, team: int) -> Rank:
        idx = self.team_levels[team]
        idx = min(idx, len(self.LEVEL_ORDER) - 1)
        return self.LEVEL_ORDER[idx]

    @property
    def level_rank(self) -> Rank:
        return self.get_current_level_rank(0)

    def setup_agents(self, difficulty: str = "expert"):
        self.agents = []
        for p in self.players:
            agent = GuandanAgent(
                p.player_id, p.team, self.level_rank, difficulty
            )
            self.agents.append(agent)

    def deal_cards(self):
        deck = Deck(self.level_rank)
        hands = deck.deal(4)
        for i, player in enumerate(self.players):
            player.receive_cards(hands[i])
            player.is_finished = False
            player.finish_order = 0
            self.agents[i].set_hand(list(hands[i]))

    def log(self, msg: str):
        if self.verbose:
            print(msg)

    def _emit(self, event_type: str, player_id: int, **kwargs):
        evt = GameEvent(event_type, player_id, kwargs)
        self.events.append(evt)

    def play_hand(self) -> dict:
        """
        进行一局游戏
        返回: {"finish_order": [...], "team_advance": {0: n, 1: m}}
        """
        self.hand_count += 1
        self.finish_order = []
        self.tricks_played = 0
        self.deal_cards()

        self.log(f"\n{'='*60}")
        self.log(f"  第 {self.hand_count} 局  |  "
                 f"队伍0级别: {self.LEVEL_ORDER[self.team_levels[0]].display()}  |  "
                 f"队伍1级别: {self.LEVEL_ORDER[self.team_levels[1]].display()}")
        self.log(f"  级牌: {self.level_rank.display()}")
        self.log(f"{'='*60}")

        for i, p in enumerate(self.players):
            analysis = AgentAnalyzer.analyze_hand(p.hand, self.level_rank)
            self.log(f"  {p.name}: {p.hand_size}张 | "
                     f"炸弹:{analysis['bombs']} | "
                     f"大牌:{analysis['high_cards']} | "
                     f"实力:{analysis['strength']}")
        self.log("")

        last_hand: Optional[HandType] = None
        last_player: int = self.current_player
        consecutive_passes: int = 0
        round_num = 0

        while len(self.finish_order) < 3:
            round_num += 1
            if round_num > 500:
                self.log("⚠ 回合数过多，强制结束")
                break

            cp = self.current_player
            player = self.players[cp]
            agent = self.agents[cp]

            if player.is_finished:
                self.current_player = (cp + 1) % 4
                consecutive_passes += 1
                if consecutive_passes >= 3:
                    last_hand = None
                    consecutive_passes = 0
                continue

            is_free = (last_hand is None or consecutive_passes >= 3
                       or last_player == cp)
            if is_free:
                last_hand = None
                consecutive_passes = 0

            for i, p in enumerate(self.players):
                if i != cp:
                    agent.update_game_state(
                        i, [],
                        partner_hand_size=self.players[(cp + 2) % 4].hand_size,
                        opponent_hand_sizes=[
                            self.players[(cp + 1) % 4].hand_size,
                            self.players[(cp + 3) % 4].hand_size,
                        ]
                    )

            decision = agent.decide(last_hand, last_player, is_free)

            if decision is None:
                consecutive_passes += 1
                self.log(f"  {player.name}: PASS")
                self._emit("pass", cp)

                if consecutive_passes >= 3:
                    last_hand = None
                    consecutive_passes = 0
            else:
                consecutive_passes = 0
                player.play_cards(decision.cards)
                agent.remove_played_cards(decision)

                for a in self.agents:
                    a.tracker.record(decision.cards)

                explanation = AgentAnalyzer.explain_decision(decision)
                self.log(f"  {player.name}: {explanation}  "
                         f"(剩余{player.hand_size}张)")

                self._emit("play", cp, hand=repr(decision),
                           remaining=player.hand_size)

                last_hand = decision
                last_player = cp
                self.tricks_played += 1

                if player.is_finished and cp not in self.finish_order:
                    order = len(self.finish_order) + 1
                    player.finish_order = order
                    self.finish_order.append(cp)
                    order_names = {1: "头游", 2: "二游", 3: "三游", 4: "末游"}
                    self.log(f"\n  ★ {player.name} 完成出牌! "
                             f"排名: {order_names.get(order, str(order))}\n")
                    self._emit("finish", cp, order=order)

            self.current_player = (cp + 1) % 4

        for p in self.players:
            if not p.is_finished and p.player_id not in self.finish_order:
                self.finish_order.append(p.player_id)
                p.finish_order = len(self.finish_order)

        result = self._calculate_result()
        self._print_result(result)
        return result

    def _calculate_result(self) -> dict:
        """计算本局结果和升级"""
        if len(self.finish_order) < 2:
            return {"finish_order": self.finish_order, "team_advance": {0: 0, 1: 0}}

        first = self.finish_order[0]
        second = self.finish_order[1]
        first_team = self.players[first].team

        advance = {0: 0, 1: 0}

        if self.players[second].team == first_team:
            advance[first_team] = 3
            result_type = "1-2完胜"
        elif len(self.finish_order) >= 3:
            third = self.finish_order[2]
            if self.players[third].team == first_team:
                advance[first_team] = 2
                result_type = "1-3胜利"
            else:
                advance[first_team] = 1
                result_type = "1-4险胜"
        else:
            advance[first_team] = 1
            result_type = "普通胜利"

        for team in range(2):
            old_level = self.team_levels[team]
            self.team_levels[team] = min(old_level + advance[team], 12)

        return {
            "finish_order": self.finish_order,
            "team_advance": advance,
            "result_type": result_type,
            "winning_team": first_team,
            "tricks_played": self.tricks_played,
        }

    def _print_result(self, result: dict):
        self.log(f"\n{'─'*60}")
        self.log(f"  本局结果: {result.get('result_type', '未知')}")
        order_names = {1: "头游", 2: "二游", 3: "三游", 4: "末游"}
        for i, pid in enumerate(self.finish_order):
            p = self.players[pid]
            self.log(f"    {order_names.get(i+1, '?')}: {p.name} (队伍{p.team})")
        self.log(f"  队伍0升级: +{result['team_advance'][0]}  "
                 f"→ {self.LEVEL_ORDER[self.team_levels[0]].display()}")
        self.log(f"  队伍1升级: +{result['team_advance'][1]}  "
                 f"→ {self.LEVEL_ORDER[self.team_levels[1]].display()}")
        self.log(f"  共 {result.get('tricks_played', 0)} 个回合")
        self.log(f"{'─'*60}\n")

    def play_match(self, max_hands: int = 20) -> dict:
        """进行一场完整比赛 (先到A级获胜)"""
        self.log(f"\n{'★'*30}")
        self.log(f"  掼蛋比赛开始!")
        self.log(f"  队伍0: {self.players[0].name} & {self.players[2].name}")
        self.log(f"  队伍1: {self.players[1].name} & {self.players[3].name}")
        self.log(f"{'★'*30}\n")

        results = []
        for hand_num in range(max_hands):
            self.setup_agents()
            result = self.play_hand()
            results.append(result)

            for team in range(2):
                if self.team_levels[team] >= 12:
                    self.log(f"\n{'🏆'*20}")
                    self.log(f"  队伍{team} 赢得比赛! 达到A级!")
                    self.log(f"  共进行 {hand_num + 1} 局")
                    self.log(f"{'🏆'*20}\n")
                    return {
                        "winner": team,
                        "total_hands": hand_num + 1,
                        "final_levels": list(self.team_levels),
                        "results": results,
                    }

        return {
            "winner": -1,
            "total_hands": max_hands,
            "final_levels": list(self.team_levels),
            "results": results,
        }
