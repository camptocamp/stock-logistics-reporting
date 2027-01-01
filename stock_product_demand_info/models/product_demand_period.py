# Copyright 2026 Camptocamp SA (https://www.camptocamp.com).
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from datetime import datetime

from odoo import api, fields, models
from odoo.exceptions import UserError
from odoo.tools.date_utils import parse_date


class ProductDemandPeriod(models.Model):
    _name = "product.demand.period"
    _description = "Product demand period"
    _order = "sequence, id"
    _rec_name = "name"

    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    name = fields.Char(required=True, translate=True)
    start_expression = fields.Char(
        required=True,
        help="Start of the time window used to search for outgoing stock moves. "
        "Use 'today' or 'now' followed by optional offsets: ±Nd (days), ±Nw (weeks), "
        "±Nm (months), ±Ny (years). Use =1d for first day of month, =6m for a given "
        "month.",
    )
    end_expression = fields.Char(
        default="now",
        required=True,
        help="End of the time window used to search for outgoing stock moves (demand). "
        "Same syntax as Start: 'today'/'now' with ±Nd, ±Nw, ±Nm, ±Ny, or =1d, =6m.",
    )

    @api.constrains("start_expression", "end_expression")
    def _check_expressions(self):
        for period in self:
            try:
                start = period._expression_to_local_datetime(period.start_expression)
                end = period._expression_to_local_datetime(period.end_expression)
            except ValueError as e:
                raise UserError(
                    period.env._(
                        "Invalid date expression: %(error)s",
                        error=str(e),
                    )
                ) from e
            if start > end:
                raise UserError(
                    period.env._(
                        "Start expression must be before or equal to end expression "
                        'for period "%(name)s".',
                        name=period.name,
                    )
                )

    def _expression_to_local_datetime(self, expression):
        """Return the naive datetime of a date expression in the user's timezone.

        'today' gives a date in the user's timezone and 'now' a UTC datetime:
        compare them both in the user's timezone.
        """
        value = parse_date(expression, self.env)
        if isinstance(value, datetime):
            return fields.Datetime.context_timestamp(self, value).replace(tzinfo=None)
        return fields.Datetime.to_datetime(value)

    @api.model
    def _get_demand_period_info_fnames(self) -> list[str]:
        """Fields that will be included in the demand_period_info dict."""
        return ["sequence", "name"]
