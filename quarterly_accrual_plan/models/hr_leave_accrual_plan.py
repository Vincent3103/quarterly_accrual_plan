from odoo import fields, models, api

class HrLeaveAccrualPlanLevel(models.Model):
    _inherit = "hr.leave.accrual.level"

    frequency = fields.Selection(
        selection_add=[('quarterly', 'Every 3 Months')],
        ondelete={'quarterly': 'set default'}
    )

    quarter_start_month = fields.Selection(
        selection=[
            ('1', 'January'), ('2', 'February'), ('3', 'March'),
            ('4', 'April'), ('5', 'May'), ('6', 'June'),
            ('7', 'July'), ('8', 'August'), ('9', 'September'),
            ('10', 'October'), ('11', 'November'), ('12', 'December')
        ],
        string="Quarter Start Month"
    )
    quarter_second_month = fields.Char(string="Quarter 2", readonly=True)
    quarter_third_month = fields.Char(string="Quarter 3", readonly=True)
    quarter_fourth_month = fields.Char(string="Quarter 4", readonly=True)

    @api.onchange('quarter_start_month')
    def _onchange_quarter_start_month(self):
        month_names = {
            '1':'January','2':'February','3':'March','4':'April',
            '5':'May','6':'June','7':'July','8':'August',
            '9':'September','10':'October','11':'November','12':'December'
        }
        for rec in self:
            if rec.quarter_start_month:
                sm = int(rec.quarter_start_month)
                rec.quarter_second_month = month_names[str((sm+3-1)%12+1)]
                rec.quarter_third_month = month_names[str((sm+6-1)%12+1)]
                rec.quarter_fourth_month = month_names[str((sm+9-1)%12+1)]
            else:
                rec.quarter_second_month = False
                rec.quarter_third_month = False
                rec.quarter_fourth_month = False

    _sql_constraints = [
        (
            'check_dates',
            """
            CHECK (
                (frequency = 'yearly' AND yearly_month IS NOT NULL AND yearly_day IS NOT NULL)
                OR (frequency = 'monthly' AND start_type IS NOT NULL)
                OR (frequency = 'quarterly' AND quarter_start_month IS NOT NULL)
                OR (frequency = 'semiannual' AND first_month IS NOT NULL AND first_month_day IS NOT NULL
                                     AND second_month IS NOT NULL AND second_month_day IS NOT NULL)
                OR (frequency = 'weekly' AND week_day IS NOT NULL)
            )
            """,
            'The operation cannot be completed: The dates you have set up are not correct. Please check them.'
        ),
    ]

class HrLeaveAllocation(models.Model):
    _inherit = 'hr.leave.allocation'

    def _get_carryover_date(self, date_from):
        self.ensure_one()

        if not self.date_from:
            return False

        if self.accrual_plan_id and any(
            level.frequency == 'quarterly'
            for level in self.accrual_plan_id.level_ids
        ):
            return False

        return super()._get_carryover_date(date_from)

    def _process_accrual_plans(self, date_to, log=False):
        for allocation in self:
            plan = allocation.accrual_plan_id
            if plan and any(level.frequency == 'quarterly' for level in plan.level_ids):
                return
        return super()._process_accrual_plans(date_to, log=log)