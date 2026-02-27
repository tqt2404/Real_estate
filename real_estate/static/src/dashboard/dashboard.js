/** @odoo-module **/
import { Component, onWillStart, useState } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { Layout } from "@web/search/layout";
import { registry } from "@web/core/registry";
import { dashboardItemsRegistry } from "./dashboard_registry";
import { DashboardConfigDialog } from "./dashboard_config_dialog";
import { session } from "@web/session";

export class RealEstateDashboard extends Component {
    static components = { Layout };
    static template = "real_estate.Dashboard";

    setup() {
        this.orm = useService("orm"); // Thêm ORM Service
        this.actionService = useService("action");
        this.dialogService = useService("dialog");
        this.display = { controlPanel: {} };
        
        // Quản lý trạng thái nội bộ để kích hoạt render tự động
        this.state = useState({
            items: [],
            globalFilter: 'all', // Giá trị mặc định của bộ lọc
        });

        this.disabledItems = [];

        onWillStart(async () => {
            // Lấy cấu hình User từ Server-side Database
            const userData = await this.orm.read("res.users", [session.uid], ["dashboard_hidden_items"]);
            this.disabledItems = JSON.parse(userData[0].dashboard_hidden_items || "[]");
            await this.loadData();
        });
    }

    async loadData() {
        // Gửi tham số time_filter xuống Backend
        const result = await this.orm.call("estate.property", "get_dashboard_statistics", [], {
            time_filter: this.state.globalFilter
        });
        this.statistics = result;
        this.updateVisibleItems();
    }

    updateVisibleItems() {
        this.state.items = dashboardItemsRegistry.getEntries()
            .filter((entry) => !this.disabledItems.includes(entry[0]))
            .map((entry) => entry[1]);
    }

    onFilterChange(ev) {
        this.state.globalFilter = ev.target.value;
        this.loadData(); // Gọi lại server khi đổi bộ lọc
    }

    openProperties() {
        this.actionService.doAction("real_estate.estate_property_action");
    }

    openConfig() {
        this.dialogService.add(DashboardConfigDialog, {
            items: dashboardItemsRegistry.getEntries(),
            disabledItems: this.disabledItems,
            onSave: async (newDisabledItems) => {
                // Lưu thẳng cấu hình lên Server-side (Database)
                await this.orm.write("res.users", [session.uid], {
                    dashboard_hidden_items: JSON.stringify(newDisabledItems)
                });
                this.disabledItems = newDisabledItems;
                this.updateVisibleItems(); // Giao diện tự động cập nhật không cần reload trang
            },
        });
    }
}
registry.category("lazy_components").add("RealEstateDashboard", RealEstateDashboard);