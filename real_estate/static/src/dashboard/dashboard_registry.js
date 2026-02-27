/** @odoo-module **/
import { registry } from "@web/core/registry";
import { StatCard } from "./cards/stat_card";

export const dashboardItemsRegistry = registry.category("real_estate_dashboard_items");

dashboardItemsRegistry.add("total_properties", {
    Component: StatCard,
    size: 1,
    props: (data) => ({ title: "Tổng số Bất Động Sản", value: data.total_properties || 0 }),
});

dashboardItemsRegistry.add("total_sold", {
    Component: StatCard,
    size: 1,
    props: (data) => ({ title: "Đã bán thành công", value: data.total_sold || 0 }),
});