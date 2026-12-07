from otree.api import Currency as c, currency_range, Page, WaitPage
from .models import Constants


def history_for(player):
    rows = []
    for p in player.in_previous_rounds():
        g = p.group
        row = dict(
            round=p.round_number,
            demand=g.realized_demand,
            payoff=p.payoff,
        )
        if p.id_in_group == 1:
            row['signal'] = g.xi + g.disruption_size
            row['report'] = p.report
            row['capacity'] = p.group.get_player_by_id(2).capacity
        else:
            row['report'] = p.group.get_player_by_id(1).report
            row['capacity'] = p.capacity
        rows.append(row)
    return rows


class Introduction(Page):
    def is_displayed(self):
        return self.round_number == 1

    def vars_for_template(self):
        return dict(
            my_role=self.player.role(),
            ai_enabled=self.group.ai_enabled,
        )


class RetailerForecast(Page):
    form_model = 'player'
    form_fields = ['report']

    def is_displayed(self):
        return self.player.id_in_group == 1

    def vars_for_template(self):
        g = self.group
        effective_signal = g.xi + g.disruption_size
        return dict(
            signal=effective_signal,
            forecast_total=Constants.MU + effective_signal,
            is_disruption=g.is_disruption,
            history=history_for(self.player),
        )


class WaitForRetailer(WaitPage):
    pass


class SupplierCapacity(Page):
    form_model = 'player'
    form_fields = ['capacity']

    def is_displayed(self):
        return self.player.id_in_group == 2

    def vars_for_template(self):
        g = self.group
        retailer = g.get_player_by_id(1)
        return dict(
            retailer_report=retailer.report,
            report_total=Constants.MU + retailer.report,
            ai_enabled=g.ai_enabled,
            ai_suggestion=g.ai_suggestion,
            history=history_for(self.player),
        )

    def before_next_page(self):
        self.group.set_payoffs()


class WaitForSupplier(WaitPage):
    pass


class Results(Page):
    def vars_for_template(self):
        g = self.group
        retailer = g.get_player_by_id(1)
        supplier = g.get_player_by_id(2)
        return dict(
            my_role=self.player.role(),
            realized_demand=g.realized_demand,
            retailer_report=retailer.report,
            report_total=Constants.MU + retailer.report,
            supplier_capacity=supplier.capacity,
            my_payoff=self.player.payoff,
            my_signal=(g.xi + g.disruption_size) if self.player.id_in_group == 1 else None,
        )


class RiskSharingDecision(Page):
    form_model = 'player'
    form_fields = ['opt_in_risk_sharing']

    def is_displayed(self):
        return self.round_number == Constants.num_rounds

    def vars_for_template(self):
        return dict(my_role=self.player.role())


class WaitForRiskSharing(WaitPage):
    def is_displayed(self):
        return self.round_number == Constants.num_rounds


class SessionEnd(Page):
    def is_displayed(self):
        return self.round_number == Constants.num_rounds

    def vars_for_template(self):
        partner = self.player.get_others_in_group()[0]
        return dict(
            my_opt_in=self.player.opt_in_risk_sharing,
            partner_opt_in=partner.opt_in_risk_sharing,
            both_opt_in=self.player.opt_in_risk_sharing and partner.opt_in_risk_sharing,
        )


page_sequence = [
    Introduction,
    RetailerForecast,
    WaitForRetailer,
    SupplierCapacity,
    WaitForSupplier,
    Results,
    RiskSharingDecision,
    WaitForRiskSharing,
    SessionEnd,
]