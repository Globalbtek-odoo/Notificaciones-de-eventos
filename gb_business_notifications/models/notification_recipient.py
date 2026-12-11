import logging

import psycopg2

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError

_logger = logging.getLogger(__name__)

EVENTS = [
    ('sale_confirmed', 'Venta confirmada'),
    ('project_confirmed', 'Proyecto confirmado'),
    ('sku_created', 'Alta de SKU'),
    ('sale_order_modified', 'Venta confirmada modificada'),
]


class NotificationRecipient(models.Model):
    _name = 'gb.notification.recipient'
    _description = 'Destinatario de notificación de negocio'
    _rec_name = 'user_id'
    _order = 'company_id, notification_type, user_id'

    user_id = fields.Many2one(
        'res.users', string='Usuario', required=True, ondelete='cascade',
        domain="[('share', '=', False), ('company_ids', 'in', [company_id])]",
    )
    company_id = fields.Many2one(
        'res.company', string='Compañía', required=True,
        default=lambda self: self.env.company, ondelete='cascade',
    )
    notification_type = fields.Selection(EVENTS, string='Evento', required=True)
    active = fields.Boolean(default=True)

    _user_event_company_unique = models.Constraint(
        'unique(user_id, notification_type, company_id)',
        'El usuario ya está registrado para este evento y compañía.',
    )

    @api.constrains('user_id', 'company_id')
    def _check_user_company(self):
        for record in self:
            if record.user_id.share or record.company_id not in record.user_id.company_ids:
                raise ValidationError(_('Selecciona un usuario interno de la compañía.'))

    @api.model
    def _queue_event(self, record, event, company, extra_users=None, template_context=None):
        """Only private model hooks call this method. Recipient config is opt-in."""
        if event not in dict(EVENTS) or not record or not company:
            return False
        record.ensure_one()
        # A configured recipient may receive the email even if not a follower.
        # Restrict the configuration and delivery to active internal users of
        # the event company. Do not include customer or portal users.
        recipients = self.sudo().search([
            ('notification_type', '=', event),
            ('company_id', '=', company.id),
            ('active', '=', True),
        ])
        if not recipients:
            return False
        users = recipients.mapped('user_id')
        if extra_users:
            users |= extra_users.sudo()
        users = users.filtered(
            lambda u: u.active and not u.share and company in u.company_ids and u.email
        )
        partners = users.mapped('partner_id')
        if not partners:
            return False
        template = self.env.ref('gb_business_notifications.mail_template_' + event)
        # Queue inside the business transaction and avoid sending emails for
        # transactions rolled back later. A rendering/config error must not
        # undo the user's operation.
        try:
            with self.env.cr.savepoint():
                template.sudo().with_company(company).with_context(**(template_context or {})).send_mail(
                    record.id,
                    force_send=False,
                    email_values={
                        'email_to': False,
                        'email_cc': False,
                        'recipient_ids': [(6, 0, partners.ids)],
                    },
                )
        except psycopg2.Error:
            raise
        except Exception:
            _logger.exception('Error encolando evento %s (%s, %s)', event, record._name, record.id)
            return False
        try:
            with self.env.cr.savepoint():
                log_record = record if hasattr(record, '_message_log') else record.product_tmpl_id
                # Native internal log, without notifying record followers.
                log_record.sudo()._message_log(
                    body=_('Notificación en cola: %s.') % dict(EVENTS)[event],
                )
        except psycopg2.Error:
            raise
        except Exception:
            _logger.exception('No fue posible guardar la nota de auditoría (%s, %s)', record._name, record.id)
        return True
