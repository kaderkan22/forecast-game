from otree.api import (
    models,
    widgets,
    BaseConstants,
    BaseSubsession,
    BaseGroup,
    BasePlayer,
    Currency as c,
    currency_range,
)
import random


doc = """
Forecast Sharing Game - Ozer, Zheng & Chen (2011) CLUL replication
* optional AI channel + optional demand disruption (session config).
"""


class Constants(BaseConstants):
    name_in_url = 'forecast_game'
    players_per_group = 2
    num_rounds = 10

    RETAIL_PRICE = 100
    WHOLESALE_PRICE = 75
    PRODUCTION_COST = 0
    CAPACITY_COST = 15
    MU = 250
    XI_MIN = -150
    XI_MAX = 150
    REPORT_MAX = 300
    EPS_MIN = -25
    EPS_MAX = 25

    CAPACITY_MIN = 0
    CAPACITY_MAX = 600

    AI_NOISE_MIN = -5
    AI_NOISE_MAX = 5


class Subsession(BaseSubsession):
    def creating_session(self):
        cfg = self.session.config
        ai_enabled = cfg.get('ai_enabled', False)
        disr_size = cfg.get('disruption_size', 0)
        disr_rounds = cfg.get('disruption_rounds', '')
        disr_list = []
        if disr_rounds:
            disr_list = [int(x) for x in str(disr_rounds).split(',') if str(x).strip()]

        seed = cfg.get('demand_seed', None)
        rng = random.Random(seed * 1000 + self.round_number) if seed is not None \
            else random.Random()

        for g in self.get_groups():
            g.xi = rng.randint(Constants.XI_MIN, Constants.XI_MAX)
            g.epsilon = rng.randint(Constants.EPS_MIN, Constants.EPS_MAX)
            g.is_disruption = self.round_number in disr_list
            g.disruption_size = disr_size if g.is_disruption else 0
            g.ai_enabled = ai_enabled
            if ai_enabled:
                noise = rng.randint(Constants.AI_NOISE_MIN, Constants.AI_NOISE_MAX)
                g.ai_suggestion = Constants.MU + g.xi + noise
            else:
                g.ai_suggestion = 0


class Group(BaseGroup):
    xi = models.IntegerField()
    epsilon = models.IntegerField()
    is_disruption = models.BooleanField(initial=False)
    disruption_size = models.IntegerField(initial=0)
    ai_enabled = models.BooleanField(initial=False)
    ai_suggestion = models.IntegerField(initial=0)
    realized_demand = models.IntegerField(initial=0)

    def set_payoffs(self):
        retailer = self.get_player_by_id(1)
        supplier = self.get_player_by_id(2)

        D = Constants.MU + self.xi + self.epsilon + self.disruption_size
        D = max(0, D)
        self.realized_demand = D

        K = supplier.capacity
        sales = min(K, D)

        supplier.payoff = c(
            Constants.WHOLESALE_PRICE * sales - Constants.CAPACITY_COST * K
        )
        retailer.payoff = c(
            (Constants.RETAIL_PRICE - Constants.WHOLESALE_PRICE) * sales
        )


class Player(BasePlayer):
    report = models.IntegerField(
        min=Constants.XI_MIN,
        max=Constants.REPORT_MAX,
        label="Your report to the Supplier"
    )
    capacity = models.IntegerField(
        min=Constants.CAPACITY_MIN,
        max=Constants.CAPACITY_MAX,
        label="Your production capacity"
    )
    opt_in_risk_sharing = models.BooleanField(
        choices=[
            [True, 'Yes, I want to negotiate a risk-sharing agreement'],
            [False, 'No, I do not want to negotiate'],
        ],
        widget=widgets.RadioSelect,
        label="Would you like to enter a negotiation with your current partner to establish a risk-sharing agreement (sharing losses from unused capacity and unmet demand)?"
    )

    def role(self):
        return 'Retailer' if self.id_in_group == 1 else 'Supplier'