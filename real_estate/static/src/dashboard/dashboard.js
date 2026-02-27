/** @odoo-module **/
import { Component, onWillStart } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { Layout } from "@web/search/layout";
import { registry } from "@web/core/registry";
import { dashboardItemsRegistry } from "./dashboard_registry";

export class RealEstateDashboard extends Component {
    static components = { Layout };
    static template = "real_estate.Dashboard";

    setup() {
        this.dashboardService = useService("real_estate_dashboard");
        this.actionService = useService("action");
        this.display = { controlPanel: { "top-right": false, "bottom-right": false } };
        
        this.items = dashboardItemsRegistry.getAll();

        onWillStart(async () => {
            await this.dashboardService.loadStatistics();
        });
    }

    openProperties() {
        this.actionService.doAction("real_estate.estate_property_action");
    }
}
// Đăng ký vào lazy_components thay vì actions
registry.category("lazy_components").add("RealEstateDashboard", RealEstateDashboard);