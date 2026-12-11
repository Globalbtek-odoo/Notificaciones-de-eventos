from odoo import api, models


# Compare persisted business fields, rather than notifying on arbitrary
# technical writes, invoice generation, tracking or notes/section changes.
ORDER_FIELDS = {
    'partner_id', 'partner_invoice_id', 'partner_shipping_id', 'user_id',
    'team_id', 'pricelist_id', 'payment_term_id', 'fiscal_position_id',
    'client_order_ref', 'commitment_date', 'order_line', 'warehouse_id',
}
LINE_FIELDS = {
    'product_id', 'product_uom_qty', 'product_uom_id', 'product_uom',
    'price_unit', 'discount', 'tax_ids', 'tax_id', 'name', 'display_type',
    'order_id',
}
SKIP_CONTEXT = 'gb_notification_skip_order_events'


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    def _gb_actor(self):
        return self.env['res.users'] if self.env.su else self.env.user

    def _gb_notify_event(self, event):
        """Queue individual emails per order, never in the confirm transaction's SMTP."""
        recipient = self.env['gb.notification.recipient']
        for order in self:
            recipient._queue_event(
                order, event, order.company_id,
                extra_users=order._gb_actor() if event == 'sale_confirmed' else None,
            )

    def _gb_notify_confirmed(self):
        confirmed = self.filtered(lambda o: o.state == 'sale')
        confirmed._gb_notify_event('sale_confirmed')
        # sale_project creates/links its project(s) during the standard
        # confirmation. Evaluate after super, not during the state write.
        recipient = self.env['gb.notification.recipient']
        for order in confirmed:
            projects = order._gb_related_projects()
            if projects:
                recipient._queue_event(
                    order, 'project_confirmed', order.company_id,
                    template_context={'gb_project_names': projects.mapped('display_name')},
                )

    def _gb_related_projects(self):
        self.ensure_one()
        order = self.sudo()
        projects = order.env['project.project']
        # Accommodate standard project links exposed by sale_project.
        for field in ('project_ids', 'project_id'):
            if field in order._fields:
                projects |= order[field]
        for field in ('project_id', 'project_ids'):
            if field in order.order_line._fields:
                projects |= order.order_line.mapped(field)
        return projects

    def action_confirm(self):
        if self.env.context.get(SKIP_CONTEXT):
            return super().action_confirm()
        pending = self.filtered(lambda o: o.state in ('draft', 'sent'))
        result = super(SaleOrder, self.with_context(**{SKIP_CONTEXT: True})).action_confirm()
        pending._gb_notify_confirmed()
        return result

    def _gb_editable_confirmed(self):
        # Any existing linked invoice excludes the modification notification,
        # including a draft or cancelled invoice that remains linked.
        return self.filtered(lambda o: o.state == 'sale' and not o.sudo().invoice_ids)

    @staticmethod
    def _gb_value(record, name):
        value = record[name]
        if record._fields[name].type in ('many2one', 'many2many', 'one2many'):
            return tuple(sorted(value.ids))
        return value

    def _gb_snapshot(self):
        self.ensure_one()
        order_data = tuple(
            (name, self._gb_value(self, name))
            for name in sorted(ORDER_FIELDS - {'order_line'})
            if name in self._fields
        )
        lines = self.order_line.filtered(lambda l: not l.display_type).sorted('id')
        line_data = tuple(
            (line.id, tuple(
                (name, self._gb_value(line, name))
                for name in sorted(LINE_FIELDS - {'order_id', 'display_type'})
                if name in line._fields
            ))
            for line in lines
        )
        return order_data, line_data

    def _gb_snapshots(self):
        return {o.id: o._gb_snapshot() for o in self._gb_editable_confirmed()}

    def _gb_notify_edits(self, before):
        changed = self.exists()._gb_editable_confirmed().filtered(
            lambda o: o.id in before and before[o.id] != o._gb_snapshot()
        )
        changed._gb_notify_event('sale_order_modified')

    def write(self, vals):
        if self.env.context.get(SKIP_CONTEXT):
            return super().write(vals)
        entering = self.filtered(
            lambda o: vals.get('state') == 'sale' and o.state in ('draft', 'sent')
        )
        before = self._gb_snapshots() if ORDER_FIELDS.intersection(vals) else {}
        result = super(SaleOrder, self.with_context(**{SKIP_CONTEXT: True})).write(vals)
        if entering:
            entering._gb_notify_confirmed()
        if before:
            self._gb_notify_edits(before)
        return result


class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    @api.model_create_multi
    def create(self, vals_list):
        if self.env.context.get(SKIP_CONTEXT):
            return super().create(vals_list)
        orders = self.env['sale.order'].browse([
            vals['order_id'] for vals in vals_list if vals.get('order_id')
        ]).exists()
        before = orders._gb_snapshots()
        lines = super(SaleOrderLine, self.with_context(**{SKIP_CONTEXT: True})).create(vals_list)
        orders._gb_notify_edits(before)
        # Return with the caller's environment, not our suppression context.
        return lines.with_env(self.env)

    def write(self, vals):
        if self.env.context.get(SKIP_CONTEXT) or not LINE_FIELDS.intersection(vals):
            return super().write(vals)
        orders = self.order_id
        if vals.get('order_id'):
            orders |= self.env['sale.order'].browse(vals['order_id'])
        before = orders._gb_snapshots()
        result = super(SaleOrderLine, self.with_context(**{SKIP_CONTEXT: True})).write(vals)
        orders._gb_notify_edits(before)
        return result

    def unlink(self):
        if self.env.context.get(SKIP_CONTEXT):
            return super().unlink()
        orders = self.order_id
        before = orders._gb_snapshots()
        result = super(SaleOrderLine, self.with_context(**{SKIP_CONTEXT: True})).unlink()
        orders._gb_notify_edits(before)
        return result
