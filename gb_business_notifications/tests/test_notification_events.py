from unittest.mock import patch

from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestNotificationEvents(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.customer = cls.env['res.partner'].create({'name': 'Test customer'})
        cls.product = cls.env['product.product'].create({'name': 'Test product', 'list_price': 100})
        cls.order = cls.env['sale.order'].create({
            'partner_id': cls.customer.id,
            'order_line': [(0, 0, {'product_id': cls.product.id, 'product_uom_qty': 1})],
        })
        cls.recipient_model = type(cls.env['gb.notification.recipient'])

    def test_settings_notification_menu(self):
        menu = self.env.ref('gb_business_notifications.menu_notification_root')
        action = self.env.ref('gb_business_notifications.action_notification_recipients')
        self.assertEqual(menu.parent_id, self.env.ref('base.menu_administration'))
        self.assertEqual(menu.action, action)
        self.assertEqual(action.res_model, 'gb.notification.recipient')
        self.assertEqual(action.view_mode, 'list,form')
        self.assertFalse(menu.web_icon)
        self.assertFalse(menu.child_id)

    def test_access_permissions_odoo20(self):
        permission = self.env.ref(
            'gb_business_notifications.access_gb_notification_recipient_system')
        restriction = self.env.ref(
            'gb_business_notifications.notification_recipient_company_rule')
        for access in (permission, restriction):
            self.assertEqual(access._name, 'ir.access')
            self.assertEqual(access.model_id.model, 'gb.notification.recipient')
            self.assertEqual(access.operation, 'crud')
        self.assertEqual(permission.group_id, self.env.ref('base.group_system'))
        self.assertFalse(restriction.group_id)
        self.assertEqual(restriction.domain, "[('company_id', 'in', company_ids)]")

    def test_confirm_once_and_modification(self):
        with patch.object(self.recipient_model, '_queue_event', autospec=True) as queue:
            self.order.action_confirm()
            self.order.order_line.write({'product_uom_qty': 2})
            self.order.order_line.write({'product_uom_qty': 2})
            events = [call.args[2] for call in queue.call_args_list]
            self.assertEqual(events.count('sale_confirmed'), 1)
            self.assertEqual(events.count('project_confirmed'), 0)
            self.assertEqual(events.count('sale_order_modified'), 1)

    def test_sku_first_assignment(self):
        with patch.object(self.recipient_model, '_queue_event', autospec=True) as queue:
            self.product.write({'default_code': 'TEST-SKU'})
            self.product.write({'default_code': 'OTHER-SKU'})
            events = [call.args[2] for call in queue.call_args_list]
            self.assertEqual(events.count('sku_created'), 1)

    def test_no_configured_recipients(self):
        result = self.env['gb.notification.recipient']._queue_event(
            self.order, 'sale_confirmed', self.order.company_id)
        self.assertFalse(result)
