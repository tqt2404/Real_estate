/** @odoo-module **/
import { registry } from "@web/core/registry";
import { Component, xml } from "@odoo/owl";
import { LazyComponent } from "@web/core/assets";

export class DashboardLoader extends Component {
    static components = { LazyComponent };
    static template = xml`
        <LazyComponent bundle="'real_estate.dashboard_assets'" Component="'RealEstateDashboard'" />
    `;
}
// Đăng ký như một action thông thường để Menu có thể gọi
registry.category("actions").add("real_estate.dashboard_action", DashboardLoader);