# Copyright 2026 Camptocamp SA
# @author Simone Orsi <simahawk@gmail.com>
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl)

from odoo import api, models
from odoo.osv import expression


class StockQuant(models.Model):
    _inherit = "stock.quant"

    @api.model
    def _read_group(self, domain, *args, **kwargs):
        # OVERRIDE: while the forecasted report computes its lines, leave out
        # the quants of the excluded locations and their sub-locations.
        if self.env.context.get("forecast_report_exclude_location"):
            excluded = self.env["stock.location"].search(
                [("exclude_from_forecast_report", "=", True)]
            )
            if excluded:
                excluded = self.env["stock.location"].search(
                    [("id", "child_of", excluded.ids)]
                )
                domain = expression.AND(
                    [domain, [("location_id", "not in", excluded.ids)]]
                )
        return super()._read_group(domain, *args, **kwargs)
