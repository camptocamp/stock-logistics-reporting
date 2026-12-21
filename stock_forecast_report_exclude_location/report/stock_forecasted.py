# Copyright 2026 Camptocamp SA
# @author Iván Todorovich <ivan.todorovich@camptocamp.com>
# @author Simone Orsi <simahawk@gmail.com>
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl)

from odoo import models


class StockForecastedProductProduct(models.AbstractModel):
    _inherit = "stock.forecasted_product_product"

    def _get_report_lines(self, *args, **kwargs):
        # OVERRIDE: leave out the excluded locations and their sub-locations.
        # The report counts the goods of every location under the warehouse
        # view location: those outside the stock location count as stock in
        # transit, which covers the waiting deliveries.
        # On 18.0 the core report has no hook for the quant domain: the
        # quants are filtered by `stock.quant._read_group` (see stock_quant.py)
        # while the lines are computed.
        this = self.with_context(forecast_report_exclude_location=True)
        return super(StockForecastedProductProduct, this)._get_report_lines(
            *args, **kwargs
        )
