from odoo import api, models


class ProductProduct(models.Model):
    _inherit = 'product.product'

    def _gb_notify_sku_created(self):
        recipient = self.env['gb.notification.recipient']
        for product in self.filtered(lambda p: bool((p.default_code or '').strip())):
            company = product.company_id or self.env.company
            extra_users = product.create_uid
            if not self.env.su:
                extra_users |= self.env.user
            recipient._queue_event(product, 'sku_created', company, extra_users=extra_users)

    @api.model_create_multi
    def create(self, vals_list):
        # Product template creation may create variants through this model.
        # A SKU exists only once a variant has a non-empty internal reference.
        products = super(ProductProduct, self.with_context(gb_sku_creating=True)).create(vals_list)
        products = products.with_env(self.env)
        if not self.env.context.get('gb_sku_creating'):
            products._gb_notify_sku_created()
        return products

    def write(self, vals):
        pending = self.browse()
        if 'default_code' in vals and not self.env.context.get('gb_sku_creating'):
            pending = self.filtered(lambda p: not (p.default_code or '').strip())
        result = super().write(vals)
        pending._gb_notify_sku_created()
        return result
